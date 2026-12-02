/**
 * THE CONTENT COMPILER: campaign folder files -> one validated `Campaign`.
 *
 * Input is a map of paths relative to the campaign folder ('campaign.json', 'heroes/wren.json',
 * ...) to parsed JSON, plus the art pack's catalog. Output is the compiled campaign, or null and a
 * list of errors. Every error names its file and field. The same function runs in the browser
 * (src/campaign/load.ts), in tests (src/campaign/testing.ts) and in Node (scripts/validate-content).
 *
 * Checks, beyond the per-file schemas:
 *  - every id reference resolves (abilities, conditions, zones, items, gear, runes, heroes,
 *    monsters, drop tables, terrain, maps, spots, entities, encounters, waves, tags, dialogue,
 *    illustrations, events, AI profiles and tiers, movement types, terrain kinds, art ids);
 *  - no duplicate ids, no unknown files, ids match their one-entity file names;
 *  - map and encounter rows are rectangular and every character is in the legend;
 *  - positions are in bounds, units don't share a tile, starts are enterable;
 *  - story actions are legal where they appear (battle-only actions only in battle events).
 */
import type { z } from 'zod';
import { AnyMusicSchema, SfxFileSchema, type AudioBank } from '../audio/schema';
import { parseDice } from './dice';
import {
  COLLECTIONS,
  SINGLETONS,
  ArtCatalogSchema,
  TextSchema,
  GuideSchema,
  DevCheckpointsSchema,
  ApprovedPortraitsSchema,
  BuildingManifestSchema,
  StubManifestSchema,
  type ArtCatalog,
  type CampaignStatus,
  type CollectionName,
  type AbilitySchema,
  type ConditionSchema,
  type ConditionRiderSchema,
  type DialogueLineSchema,
  type EncounterSchema,
  type EventSchema,
  type HeroSchema,
  type ItemSchema,
  type ManifestSchema,
  type MapSchema,
  type MonsterSchema,
  type MovementSchema,
  type RulesSchema,
  type TerrainSchema,
  type ZoneSchema,
} from './schema';
import type {
  AbilityDef,
  Campaign,
  BuildingCampaign,
  Condition,
  ConditionDef,
  ConditionRider,
  DiceSpec,
  DialogueLine,
  EncounterDef,
  EncounterEnemy,
  HeroDef,
  MapDef,
  MapEntity,
  MonsterDef,
  MovementTable,
  Point,
  StoryAction,
  StoryEvent,
  TraitDef,
  Trigger,
  ZoneDef,
} from './types';
import { UNTIL_BROKEN } from './types';

export type CampaignFiles = Record<string, unknown>;

export interface CompileResult {
  /**
   * The compiled campaign, only when it is playable (status "playable" and no errors). Null for a stub, for a
   * building campaign (see `building`) and for anything that fails. Everything that boots or counts campaigns
   * reads this field, so a folder that is not playable can never be booted by accident.
   */
  campaign: Campaign | null;
  /** The folder's status as read from campaign.json (null if it could not be read). */
  status: CampaignStatus | null;
  errors: string[];
  warnings: string[];
  /** True for a stub folder (campaign.json with status "stub"): checked, not compiled. */
  stub?: boolean;
  /** A campaign with status "building", compiled without errors: validated but never playable. */
  building?: BuildingCampaign;
}

type Raw<T extends z.ZodType> = z.output<T>;
type RawEntity = { id: string } & Record<string, unknown>;

/** Battle-scoped triggers run inside the battle scene; everything else runs on the field. */
const BATTLE_TRIGGERS = new Set<Trigger['on']>(['battleStart', 'round', 'unitDown', 'victoryScene']);
/** Terrain ids of a building's roof, wall and door cells (the floating-wall rule in the map checks). */
const BUILDING_ROOFS = ['roof', 'thatch', 'slate', 'shingle', 'roofHoly'];
const BUILDING_WALLS = ['wall', 'timber', 'plank', 'marble'];
const BUILDING_DOORS = ['door', 'doorTimber', 'doorPlank', 'doorHoly'];
/**
 * The cells the rule checks: the building walls and doors the town tiles added (timber, plank, marble and their doors). The older `wall` and
 * `door` tiles are the generic stone of dozens of dungeon, castle and interior maps, where a wall row is meant to stand alone, so they are
 * not checked (they still count as "something above"). A map that uses the building tiles is held to the rule.
 */
const FLOATING_CHECKED = new Set(['timber', 'plank', 'marble', 'doorTimber', 'doorPlank', 'doorHoly']);
const BUILDING_CELLS = new Set([...BUILDING_ROOFS, ...BUILDING_WALLS, ...BUILDING_DOORS]);

const BATTLE_ACTIONS = new Set<StoryAction['do']>(['say', 'ask', 'if', 'setFlag', 'clearFlag', 'setVar', 'addVar', 'giveItem', 'takeItem', 'spawnWave', 'defeatTag', 'applyCondition', 'reveal', 'appear', 'stage', 'wait', 'run']);
const FIELD_ONLY_FORBIDDEN = new Set<StoryAction['do']>(['spawnWave', 'defeatTag', 'applyCondition', 'reveal', 'appear', 'stage']);

export function compileCampaign(folderId: string, files: CampaignFiles, catalogInput: unknown): CompileResult {
  const errors: string[] = [];
  const warnings: string[] = [];
  const err = (where: string, msg: string) => errors.push(`${where}: ${msg}`);
  const warn = (where: string, msg: string) => warnings.push(`${where}: ${msg}`);

  // ---- stub folders --------------------------------------------------------------------------
  const head = files['campaign.json'] as { status?: unknown } | undefined;
  const building = head?.status === 'building';
  const status: CampaignStatus | null = head?.status === 'stub' ? 'stub' : building ? 'building' : head?.status === undefined || head.status === 'playable' ? 'playable' : null;
  if (head?.status === 'stub') {
    const r = StubManifestSchema.safeParse(head);
    if (!r.success) for (const i of r.error.issues) err(`campaign.json ${i.path.join('.')}`, i.message);
    else if (r.data.id !== folderId) err('campaign.json id', `"${r.data.id}" must match the folder name "${folderId}"`);
    for (const path of Object.keys(files))
      if (path !== 'campaign.json' && !path.startsWith('art/')) err(path, 'a stub campaign holds only campaign.json and its art pack (art/); set status "playable" to build it');
    // A stub may carry its art pack ahead of its content (designs awaiting approval, title art).
    // There is no content to check the catalog against yet, so only its shape is checked.
    if (files['art/catalog.json'] !== undefined) {
      const cat = ArtCatalogSchema.safeParse(files['art/catalog.json']);
      if (!cat.success) for (const i of cat.error.issues) err(`art/catalog.json ${i.path.join('.')}`, i.message);
    }
    return { campaign: null, errors, warnings: errors.length ? warnings : [...warnings, 'stub campaign: checked, not compiled'], stub: true, status: 'stub' };
  }

  // ---- art catalog ---------------------------------------------------------------------------
  const cat = ArtCatalogSchema.safeParse(catalogInput);
  let catalog: ArtCatalog | null = null;
  if (cat.success) catalog = cat.data;
  else for (const i of cat.error.issues) err(`art/catalog.json ${i.path.join('.')}`, i.message);

  // ---- singletons ----------------------------------------------------------------------------
  function single<K extends keyof typeof SINGLETONS>(name: K): Raw<(typeof SINGLETONS)[K]> | null {
    const path = `${name}.json`;
    if (!(path in files)) {
      err(path, 'missing (required)');
      return null;
    }
    const schema = (name === 'campaign' && building ? BuildingManifestSchema : SINGLETONS[name]) as z.ZodType;
    const r = schema.safeParse(files[path]);
    if (!r.success) {
      for (const i of r.error.issues) err(`${path} ${i.path.join('.')}`, i.message);
      return null;
    }
    return r.data as Raw<(typeof SINGLETONS)[K]>;
  }
  // A building campaign's manifest has no start state; the playable-only checks at the end are skipped for it.
  const manifest = single('campaign') as Raw<typeof ManifestSchema> | null;
  const rules = single('rules') as Raw<typeof RulesSchema> | null;
  const movementRaw = single('movement') as Raw<typeof MovementSchema> | null;

  // ---- collections ---------------------------------------------------------------------------
  const raw: { [K in CollectionName]: Map<string, { where: string; value: Raw<(typeof COLLECTIONS)[K]> }> } = {
    terrain: new Map(), conditions: new Map(), zones: new Map(), abilities: new Map(), items: new Map(),
    gear: new Map(), runes: new Map(), heroes: new Map(), monsters: new Map(), drops: new Map(),
    encounters: new Map(), maps: new Map(), npcs: new Map(), dialogue: new Map(), illustrations: new Map(), events: new Map(),
  };
  const paths = Object.keys(files).sort();
  for (const path of paths) {
    if (path.startsWith('art/')) continue; // the art pack: catalog passed separately, code loaded by the engine
    if (path.startsWith('audio/')) continue; // the audio folder: checked below
    const seg = path.split('/');
    const top = seg[0].replace(/\.json$/, '');
    if (seg.length === 1 && (top in SINGLETONS || top === 'text' || top === 'guide' || top === 'dev-checkpoints' || top === 'approved-portraits')) continue; // text.json, guide.json, dev-checkpoints.json and approved-portraits.json are optional singletons, read below
    if (!(top in COLLECTIONS)) {
      err(path, `unknown file (collections: ${Object.keys(COLLECTIONS).join(', ')}; singletons: ${Object.keys(SINGLETONS).join(', ')})`);
      continue;
    }
    if (seg.length > 2) {
      err(path, 'collections are one level deep: <collection>.json or <collection>/<file>.json');
      continue;
    }
    const coll = top as CollectionName;
    const value = files[path];
    const list = Array.isArray(value) ? value : [value];
    const oneInFolder = seg.length === 2 && !Array.isArray(value);
    list.forEach((entity, i) => {
      const where = Array.isArray(value) ? `${path}[${i}]` : path;
      const r = (COLLECTIONS[coll] as z.ZodType).safeParse(entity);
      if (!r.success) {
        const id = (entity as { id?: unknown })?.id;
        for (const iss of r.error.issues) err(`${where}${typeof id === 'string' ? ` (${id})` : ''} ${iss.path.join('.')}`, iss.message);
        return;
      }
      const e = r.data as RawEntity;
      if (oneInFolder && e.id !== seg[1].replace(/\.json$/, '')) err(where, `id "${e.id}" must match the file name`);
      const table = raw[coll] as Map<string, { where: string; value: unknown }>;
      const prev = table.get(e.id);
      if (prev) err(where, `duplicate ${coll} id "${e.id}" (also in ${prev.where})`);
      else table.set(e.id, { where, value: e });
    });
  }

  // ---- text.json and guide.json (optional singletons) ---------------------------------------
  let text: Campaign['text'] = {};
  if ('text.json' in files) {
    const r = TextSchema.safeParse(files['text.json']);
    if (r.success) text = r.data;
    else for (const i of r.error.issues) err(`text.json ${i.path.join('.')}`, i.message);
  }
  let guide: Campaign['guide'];
  if ('guide.json' in files) {
    const r = GuideSchema.safeParse(files['guide.json']);
    if (r.success) guide = r.data;
    else for (const i of r.error.issues) err(`guide.json ${i.path.join('.')}`, i.message);
  }

  let approvedPortraits: string[] | undefined;
  if ('approved-portraits.json' in files) {
    const r = ApprovedPortraitsSchema.safeParse(files['approved-portraits.json']);
    if (r.success) approvedPortraits = r.data;
    else for (const i of r.error.issues) err(`approved-portraits.json ${i.path.join('.')}`, i.message);
  }
  let devCheckpoints: Campaign['devCheckpoints'];
  if ('dev-checkpoints.json' in files) {
    const r = DevCheckpointsSchema.safeParse(files['dev-checkpoints.json']);
    if (r.success) devCheckpoints = r.data;
    else for (const i of r.error.issues) err(`dev-checkpoints.json ${i.path.join('.')}`, i.message);
  }

  // ---- audio (content/<campaign>/audio/: music/<id>.json and sfx.json) -------------------------
  const audio: AudioBank = { music: {}, sfx: {} };
  for (const path of paths) {
    if (!path.startsWith('audio/')) continue;
    const show = (i: { path: PropertyKey[]; message: string }) => `${path} ${i.path.map(String).join('.')}`.trimEnd() + ': ' + i.message;
    const music = /^audio\/music\/([^/]+)\.json$/.exec(path);
    if (path === 'audio/sfx.json') {
      const r = SfxFileSchema.safeParse(files[path]);
      if (r.success) audio.sfx = r.data.sfx;
      else for (const i of r.error.issues) errors.push(show(i));
    } else if (music) {
      const r = AnyMusicSchema.safeParse(files[path]);
      if (!r.success) for (const i of r.error.issues) errors.push(show(i));
      else if (r.data.id !== music[1]) err(path, `id "${r.data.id}" must match the file name`);
      else audio.music[r.data.id] = r.data;
    } else err(path, 'unknown audio file (audio/music/<id>.json and audio/sfx.json only)');
  }
  const music = (id: string | undefined, where: string) => {
    if (id !== undefined && !(id in audio.music)) err(where, `unknown music track "${id}" (audio/music/${id}.json)`);
  };
  if (manifest?.music) for (const [role, id] of Object.entries(manifest.music)) music(id, `campaign.json music.${role}`);

  if (!manifest || !rules || !movementRaw || !catalog) return { campaign: null, status, errors, warnings };
  if (manifest.id !== folderId) err('campaign.json id', `"${manifest.id}" must match the folder name "${folderId}"`);
  const art = catalog;

  const has = (coll: CollectionName, id: string) => raw[coll].has(id);
  const ref = (coll: CollectionName, id: string, where: string, what: string = coll) => {
    if (!has(coll, id)) err(where, `unknown ${what} "${id}"`);
  };

  // ---- movement ------------------------------------------------------------------------------
  const kinds = new Set(movementRaw.kinds);
  const movement: MovementTable = { baseMove: movementRaw.baseMove, kinds: movementRaw.kinds, cost: {}, fieldMoveType: movementRaw.fieldMoveType };
  for (const [mt, row] of Object.entries(movementRaw.cost)) {
    movement.cost[mt] = {};
    for (const k of movementRaw.kinds) {
      if (!(k in row)) err(`movement.json cost.${mt}`, `missing terrain kind "${k}"`);
      movement.cost[mt][k] = row[k] ?? Infinity;
    }
    for (const k of Object.keys(row)) if (!kinds.has(k)) err(`movement.json cost.${mt}.${k}`, `unknown terrain kind "${k}"`);
  }
  const moveTypeRef = (mt: string, where: string) => {
    if (!(mt in movement.cost)) err(where, `unknown movement type "${mt}"`);
  };
  moveTypeRef(movement.fieldMoveType, 'movement.json fieldMoveType');

  // ---- rules ---------------------------------------------------------------------------------
  if (rules.xp.action.cap < rules.xp.action.works) err('rules.json xp.action.cap', 'the cap is below what one working action earns');
  if (rules.xp.together.halfAt >= rules.xp.together.zeroAt) err('rules.json xp.together.halfAt', 'the half-XP step must come before the no-XP one (zeroAt)');

  // ---- art helpers ---------------------------------------------------------------------------
  // In a building campaign the art is drawn after the content: a missing art id is collected into one
  // warning instead of an error. In a playable campaign it is always an error.
  const artGaps: string[] = [];
  const artErr = (where: string, msg: string) => void (building ? artGaps.push(msg.replace(/^unknown /, '').replace(' in the art catalog', '')) : err(where, msg));
  const charArt = (id: string, where: string, need: ('map' | 'battle' | 'face' | 'portrait')[]) => {
    const c = art.characters[id];
    if (!c) return artErr(where, `unknown character art "${id}" in the art catalog`);
    for (const n of need) if (!c[n]) artErr(where, `character art "${id}" has no ${n} sprite`);
  };
  const tileArt = (id: string, where: string) => {
    if (!(id in art.tiles)) artErr(where, `unknown tile art "${id}"`);
  };

  // ---- terrain -------------------------------------------------------------------------------
  const terrain: Campaign['terrain'] = {};
  const defaultLegend: Record<string, string> = {};
  for (const [id, { where, value: t }] of raw.terrain as Map<string, { where: string; value: Raw<typeof TerrainSchema> }>) {
    if (!kinds.has(t.kind)) err(`${where} kind`, `unknown terrain kind "${t.kind}"`);
    tileArt(t.tile, `${where} tile`);
    for (const a of t.animate ?? []) tileArt(a, `${where} animate`);
    if (t.char) {
      if (defaultLegend[t.char]) err(`${where} char`, `"${t.char}" is already used by terrain "${defaultLegend[t.char]}"`);
      else defaultLegend[t.char] = id;
    }
    const cover = t.cover ? rules.cover[t.cover] : undefined;
    if (t.cover && !cover) err(`${where} cover`, `unknown cover "${t.cover}" (rules.json cover has ${Object.keys(rules.cover).join(', ') || 'none'})`);
    terrain[id] = { id, kind: t.kind, ...(t.cover ? { cover: t.cover } : {}), defense: cover?.defense ?? 0, resilience: cover?.resilience ?? 0, tile: t.tile, ...(t.animate ? { animate: t.animate } : {}) };
  }

  /** Rows -> terrain grid through the legend. */
  function grid(rows: string[], legend: Record<string, string>, where: string): string[][] {
    const width = [...rows[0]].length;
    const full = { ...defaultLegend, ...legend };
    for (const [ch, tid] of Object.entries(legend)) if (!terrain[tid]) err(`${where} legend.${ch}`, `unknown terrain "${tid}"`);
    return rows.map((row, y) => {
      const chars = [...row];
      if (chars.length !== width) err(`${where} rows[${y}]`, `is ${chars.length} wide; the first row is ${width}`);
      return chars.map((ch, x) => {
        const tid = full[ch];
        if (!tid) {
          err(`${where} rows[${y}]`, `character "${ch}" at x=${x} is not in the legend`);
          return Object.keys(terrain)[0] ?? 'unknown';
        }
        return tid;
      });
    });
  }
  const inBounds = (p: Point, w: number, h: number) => p.x >= 0 && p.y >= 0 && p.x < w && p.y < h;

  // ---- conditions ----------------------------------------------------------------------------
  const conditions: Campaign['conditions'] = {};
  for (const [id, { where, value: c }] of raw.conditions as Map<string, { where: string; value: Raw<typeof ConditionSchema> }>) {
    if (!(c.icon in art.icons)) artErr(`${where} icon`, `unknown icon art "${c.icon}"`);
    for (const g of c.grantsImmunity) ref('conditions', g, `${where} grantsImmunity`, 'condition');
    if (c.bossWeakensTo) ref('conditions', c.bossWeakensTo.id, `${where} bossWeakensTo`, 'condition');
    if (c.moveTypeOverride) moveTypeRef(c.moveTypeOverride, `${where} moveTypeOverride`);
    if (c.dot && !(c.magnitude > 0)) err(`${where} magnitude`, 'a damage-over-time condition needs a magnitude above 0');
    if (Object.keys(c.shifts).length && !(c.magnitude > 0)) err(`${where} magnitude`, 'a stat-shift condition needs a magnitude above 0');
    const def: ConditionDef = {
      id, name: c.name, kind: c.kind, strength: c.strength, icon: c.icon, magnitude: c.magnitude, shifts: c.shifts,
      grantsImmunity: c.grantsImmunity, bossWeakensTo: c.bossWeakensTo, aiValue: c.aiValue, description: c.description,
    };
    if (c.moveMultiplier !== undefined) def.moveMultiplier = c.moveMultiplier;
    if (c.noMove) def.noMove = true;
    if (c.skipsTurn) def.skipsTurn = true;
    if (c.endsOnDamage) def.endsOnDamage = true;
    if (c.endsOnAttack) def.endsOnAttack = true;
    if (c.endsOnHit) def.endsOnHit = true;
    if (c.dot) def.dot = true;
    if (c.bonusDamage) def.bonusDamage = parseDice(c.bonusDamage);
    if (c.moveTypeOverride) def.moveTypeOverride = c.moveTypeOverride;
    if (c.tempHp) def.tempHp = c.tempHp;
    if (c.passesEnemies) def.passesEnemies = true;
    conditions[id] = def;
  }
  /** Turns written as a number or dice ("1d4+2"): the stand-in number (the average for dice) and the dice, if any. */
  const turnsOf = (t: number | string): { turns: number; turnsDice?: DiceSpec } => {
    if (typeof t === 'number') return { turns: t };
    const d = parseDice(t);
    if (d.count === 0) return { turns: d.fixed };
    return { turns: Math.max(1, Math.round(d.fixed + (d.count * (d.sides + 1)) / 2)), turnsDice: d };
  };
  const rider = (r: Raw<typeof ConditionRiderSchema>, where: string): ConditionRider => {
    ref('conditions', r.id, where, 'condition');
    const { turns, savedTurns, magnitude, magnitudeByLevel } = r;
    const out: ConditionRider = { id: r.id, turns: 1 };
    if (turns === 'until-broken') {
      out.turns = UNTIL_BROKEN;
      out.untilBroken = true;
    } else Object.assign(out, turnsOf(turns));
    if (savedTurns !== undefined) out.savedTurns = savedTurns;
    if (typeof magnitude === 'number') out.magnitude = magnitude;
    else if (typeof magnitude === 'string') {
      const d = parseDice(magnitude);
      if (d.count === 0) out.magnitude = d.fixed;
      else {
        out.magnitudeDice = d;
        out.magnitude = Math.max(1, Math.round(d.fixed + (d.count * (d.sides + 1)) / 2));
      }
    }
    if (magnitudeByLevel) out.magnitudeByLevel = magnitudeByLevel;
    return out;
  };

  // ---- zones ---------------------------------------------------------------------------------
  const zones: Campaign['zones'] = {};
  for (const [id, { where, value: z }] of raw.zones as Map<string, { where: string; value: Raw<typeof ZoneSchema> }>) {
    if (!(z.overlay in art.overlays)) artErr(`${where} overlay`, `unknown overlay art "${z.overlay}"`);
    const def: ZoneDef = {
      id, name: z.name, overlay: z.overlay, landDefense: z.landDefense, landResilience: z.landResilience,
      extraMoveCost: z.extraMoveCost, groundOnly: z.groundOnly, save: z.save, affects: z.affects, aiAvoid: z.aiAvoid, description: z.description,
    };
    if (z.damageOnEnter) def.damageOnEnter = parseDice(z.damageOnEnter);
    if (z.damageAtTurnStart) def.damageAtTurnStart = parseDice(z.damageAtTurnStart);
    if (z.condition) def.condition = rider(z.condition, `${where} condition`);
    zones[id] = def;
  }

  // ---- abilities -----------------------------------------------------------------------------
  const abilities: Campaign['abilities'] = {};
  for (const [id, { where, value: a }] of raw.abilities as Map<string, { where: string; value: Raw<typeof AbilitySchema> }>) {
    if (a.fx !== 'none' && !(a.fx in art.fx)) artErr(`${where} fx`, `unknown fx art "${a.fx}"`);
    if (a.verb === 'damage' && !a.damage && !a.damageByLevel) err(where, 'a damage ability needs damage or damageByLevel');
    if (a.verb === 'heal' && !a.heal) err(where, 'a heal ability needs heal');
    if (a.verb === 'restore' && !a.restore && !a.cleanse) err(where, 'a restore ability needs restore or cleanse');
    if (a.verb === 'terrain' && !a.zone) err(where, 'a terrain ability needs zone');
    if ((a.verb === 'buff' || a.verb === 'debuff') && !a.condition && !a.cleanse) err(where, `a ${a.verb} ability needs a condition (or a cleanse)`);
    if (a.roll === 'attack-then-save' && !a.condition) err(`${where} roll`, 'an attack-then-save ability needs a condition rider (the save is what the rider waits on)');
    if (a.target === 'self' && a.shape !== 'single' && a.shape !== 'self') warn(where, `target "self" with shape "${a.shape}" ignores the shape`);
    if (a.zone) ref('zones', a.zone.id, `${where} zone`, 'zone');
    for (const c of a.cleanse?.ids ?? []) ref('conditions', c, `${where} cleanse.ids`, 'condition');
    for (const b of a.bonusDamage ?? []) ref('conditions', b.userHas, `${where} bonusDamage.userHas`, 'condition');
    for (const c of a.gates.userHas ?? []) ref('conditions', c, `${where} gates.userHas`, 'condition');
    for (const c of a.gates.userLacks ?? []) ref('conditions', c, `${where} gates.userLacks`, 'condition');
    for (const c of a.afterUse.userLoses) ref('conditions', c, `${where} afterUse.userLoses`, 'condition');
    const byLevel = a.damageByLevel?.map((s) => ({ level: s.level, damage: parseDice(s.damage) }));
    const def: AbilityDef = {
      id, name: a.name, verb: a.verb, shape: a.shape, range: a.range, cost: a.cost, roll: a.roll, target: a.target,
      gates: { ...a.gates },
      afterUse: { userGains: a.afterUse.userGains.map((r, i) => rider(r, `${where} afterUse.userGains[${i}]`)), userLoses: a.afterUse.userLoses },
      friendlyFire: a.friendlyFire, fx: a.fx, description: a.description,
    };
    if (a.damage) def.damage = parseDice(a.damage);
    else if (byLevel?.length) def.damage = byLevel[0].damage;
    if (byLevel) def.damageByLevel = byLevel;
    if (a.heal) def.heal = parseDice(a.heal);
    if (a.healPerLevel) {
      if (!a.heal) err(`${where} healPerLevel`, 'healPerLevel needs heal (the dice rolled once per level)');
      def.healPerLevel = { ...a.healPerLevel };
    }
    if (a.restore) def.restore = parseDice(a.restore);
    if (a.condition) def.condition = rider(a.condition, `${where} condition`);
    if (a.cleanse) def.cleanse = { count: a.cleanse.count, kinds: a.cleanse.kinds, ...(a.cleanse.ids ? { ids: a.cleanse.ids } : {}) };
    if (a.zone) def.zone = { id: a.zone.id, ...turnsOf(a.zone.turns) };
    if (a.bonusDamage) def.bonusDamage = a.bonusDamage.map((b) => ({ userHas: b.userHas, damage: parseDice(b.damage) }));
    if (a.reveals) def.reveals = true;
    abilities[id] = def;
  }

  // ---- traits --------------------------------------------------------------------------------
  const traits = (list: TraitDef[], where: string): TraitDef[] => {
    list.forEach((t, i) => {
      if (t.kind === 'immune') for (const c of t.conditions) ref('conditions', c, `${where}[${i}] conditions`, 'condition');
      if (t.kind === 'move-cost' && !kinds.has(t.terrainKind)) err(`${where}[${i}] terrainKind`, `unknown terrain kind "${t.terrainKind}"`);
    });
    return list.map((t) => ({ ...t }));
  };

  // ---- items, gear, runes --------------------------------------------------------------------
  const items: Campaign['items'] = {};
  for (const [id, { where, value: it }] of raw.items as Map<string, { where: string; value: Raw<typeof ItemSchema> }>) {
    for (const c of it.cleanse?.ids ?? []) ref('conditions', c, `${where} cleanse.ids`, 'condition');
    if (it.douse && (it.heal || it.restoreMana || it.cleanse || it.condition || it.kind === 'key')) err(where, 'a douse item does nothing else, and cannot be a key item');
    else if (it.kind !== 'key' && !it.douse && !it.heal && !it.restoreMana && !it.cleanse && !it.condition) err(where, 'a usable item needs heal, restoreMana, cleanse, condition or douse');
    items[id] = {
      id, name: it.name, kind: it.kind, rarity: it.rarity, revives: it.revives, field: it.field, douse: it.douse, description: it.description,
      ...(it.heal ? { heal: parseDice(it.heal) } : {}),
      ...(it.restoreMana ? { restoreMana: parseDice(it.restoreMana) } : {}),
      ...(it.cleanse ? { cleanse: { count: it.cleanse.count, kinds: it.cleanse.kinds, ...(it.cleanse.ids ? { ids: it.cleanse.ids } : {}) } } : {}),
      ...(it.condition ? { condition: rider(it.condition, `${where} condition`) } : {}),
    };
  }
  const gear: Campaign['gear'] = {};
  for (const [id, { where, value: g }] of raw.gear) gear[id] = { id, name: g.name, traits: traits(g.traits as TraitDef[], `${where} traits`), description: g.description };
  const runes: Campaign['runes'] = {};
  for (const [id, { value: r }] of raw.runes) runes[id] = { id, name: r.name, stat: r.stat, amount: r.amount, description: r.description };

  // ---- heroes --------------------------------------------------------------------------------
  const heroes: Campaign['heroes'] = {};
  for (const [id, { where, value: h }] of raw.heroes as Map<string, { where: string; value: Raw<typeof HeroSchema> }>) {
    moveTypeRef(h.moveType, `${where} moveType`);
    charArt(h.art, `${where} art`, ['map', 'battle', 'face']);
    h.learnset.forEach((l, i) => {
      ref('abilities', l.ability, `${where} learnset[${i}]`, 'ability');
      if (l.level > h.growth.length) err(`${where} learnset[${i}]`, `level ${l.level} is past the growth table (${h.growth.length} levels)`);
    });
    if (!h.learnset.some((l) => l.level === 1)) err(`${where} learnset`, 'needs at least one level-1 ability (slot 1, D-048)');
    if (h.growth.length < manifest.levelCap && !h.guest) warn(`${where} growth`, `${h.growth.length} levels, below the campaign's level cap ${manifest.levelCap}`);
    const def: HeroDef = {
      id, name: h.name, className: h.className, moveType: h.moveType, art: h.art, poolName: h.poolName,
      growth: h.growth.map((r) => ({ ...r })), learnset: h.learnset.map((l) => ({ level: l.level, abilityId: l.ability })),
      traits: traits(h.traits as TraitDef[], `${where} traits`), guest: h.guest, description: h.description,
    };
    heroes[id] = def;
  }

  // ---- monsters and drops --------------------------------------------------------------------
  const monsters: Campaign['monsters'] = {};
  for (const [id, { where, value: m }] of raw.monsters as Map<string, { where: string; value: Raw<typeof MonsterSchema> }>) {
    if (!(m.profile in rules.ai.profiles)) err(`${where} profile`, `unknown AI profile "${m.profile}"`);
    if (!(m.tier in rules.ai.tiers)) err(`${where} tier`, `unknown AI tier "${m.tier}"`);
    moveTypeRef(m.moveType, `${where} moveType`);
    charArt(m.art, `${where} art`, ['map', 'battle', 'face']);
    m.abilities.forEach((a, i) => ref('abilities', a, `${where} abilities[${i}]`, 'ability'));
    m.immune.forEach((c, i) => ref('conditions', c, `${where} immune[${i}]`, 'condition'));
    if (m.drops) ref('drops', m.drops, `${where} drops`, 'drop table');
    const def: MonsterDef = {
      id, name: m.name, level: m.level, profile: m.profile, tier: m.tier, moveType: m.moveType, art: m.art,
      stats: { ...m.stats }, abilities: m.abilities, immune: m.immune, traits: traits(m.traits as TraitDef[], `${where} traits`),
      boss: m.boss, drops: m.drops, fleesAtZero: m.fleesAtZero, description: m.description,
    };
    monsters[id] = def;
  }
  const dropTables: Campaign['dropTables'] = {};
  for (const [id, { where, value: d }] of raw.drops) {
    d.entries.forEach((e, i) => ('gear' in e ? ref('gear', e.gear, `${where} entries[${i}]`, 'gear') : ref('items', e.item, `${where} entries[${i}]`, 'item')));
    dropTables[id] = { id, chance: d.chance, entries: d.entries.map((e) => ('gear' in e ? { gearId: e.gear, weight: e.weight } : { itemId: e.item, weight: e.weight })) };
  }

  // ---- npcs and dialogue ---------------------------------------------------------------------
  const npcs: Campaign['npcs'] = {};
  for (const [id, { where, value: n }] of raw.npcs) {
    charArt(n.art, `${where} art`, ['map']);
    let portrait = n.portrait;
    if (portrait) charArt(portrait, `${where} portrait`, ['portrait']);
    else if (art.characters[n.art]?.portrait) portrait = n.art;
    npcs[id] = { id, name: n.name, art: n.art, ...(portrait ? { portrait } : {}), services: n.services, description: n.description };
  }
  const line = (l: Raw<typeof DialogueLineSchema>, where: string): DialogueLine => {
    if (l.speaker && !has('npcs', l.speaker) && !has('heroes', l.speaker)) err(`${where} speaker`, `unknown speaker "${l.speaker}" (an npc or hero id; use "label" for a plain name)`);
    if (l.speaker && l.label) err(where, 'use speaker or label, not both');
    if (l.portrait) charArt(l.portrait, `${where} portrait`, ['portrait']);
    if (l.text.startsWith('@') && typeof text[l.text.slice(1)] !== 'string') err(`${where} text`, `"${l.text}" points at no string in text.json`);
    return { ...l };
  };
  const dialogue: Campaign['dialogue'] = {};
  for (const [id, { where, value: d }] of raw.dialogue) dialogue[id] = { id, lines: d.lines.map((l, i) => line(l, `${where} lines[${i}]`)) };
  const illustrations: Campaign['illustrations'] = {};
  for (const [id, { where, value: il }] of raw.illustrations) {
    if (!(il.art in art.illustrations) && !(il.art in art.backdrops)) artErr(`${where} art`, `unknown illustration art "${il.art}"`);
    illustrations[id] = { id, art: il.art, motion: il.motion, narration: il.narration.map((l, i) => line(l, `${where} narration[${i}]`)) };
  }

  // ---- encounters ----------------------------------------------------------------------------
  const encounters: Campaign['encounters'] = {};
  for (const [id, { where, value: e }] of raw.encounters as Map<string, { where: string; value: Raw<typeof EncounterSchema> }>) {
    music(e.music, `${where} music`);
    if (!(e.backdrop in art.backdrops)) artErr(`${where} backdrop`, `unknown backdrop art "${e.backdrop}"`);
    const tiles = grid(e.rows, e.legend, where);
    const height = tiles.length;
    const width = tiles[0]?.length ?? 0;
    const taken = new Map<string, string>();
    const place = (p: Point, label: string, where2: string) => {
      if (!inBounds(p, width, height)) return err(where2, `${label} at ${p.x},${p.y} is outside the ${width}x${height} map`);
      const k = `${p.x},${p.y}`;
      if (taken.has(k)) err(where2, `${label} at ${k} shares a tile with ${taken.get(k)}`);
      taken.set(k, label);
      const t = terrain[tiles[p.y][p.x]];
      if (t && Object.values(movement.cost).every((row) => !Number.isFinite(row[t.kind]))) err(where2, `${label} at ${k} stands on ${t.id}, which nothing can enter`);
    };
    e.heroStarts.forEach((p, i) => place(p, `hero start ${i + 1}`, `${where} heroStarts[${i}]`));
    if (e.guestStart) place(e.guestStart, 'guest start', `${where} guestStart`);
    let awakeWarned = false;
    const enemy = (en: EncounterEnemy, where2: string): EncounterEnemy => {
      if (en.awake !== undefined && !awakeWarned) {
        awakeWarned = true;
        warn(where2, 'awake is ignored (D-196)');
      }
      if (en.offstage && !en.tag) err(where2, 'an offstage enemy needs a tag (the `appear` action names it)');
      ref('monsters', en.monster, `${where2} monster`, 'monster');
      place(en, en.monster, where2);
      return { ...en };
    };
    e.party?.forEach((p, i) => {
      const h = raw.heroes.get(p.hero) as { value: Raw<typeof HeroSchema> } | undefined;
      if (!h) err(`${where} party[${i}]`, `unknown hero "${p.hero}"`);
      else if (p.level > h.value.growth.length) err(`${where} party[${i}]`, `level ${p.level} is past ${p.hero}'s growth table`);
    });
    if (e.party && e.party.length > e.heroStarts.length) warn(`${where} party`, `${e.party.length} heroes but only ${e.heroStarts.length} hero start tile(s): the extra heroes are cut`);
    e.props.forEach((p, i) => {
      if (!(p.art in art.characters)) artErr(`${where} props[${i}] art`, `unknown character art "${p.art}"`);
      else if (!art.characters[p.art].map) artErr(`${where} props[${i}] art`, `character art "${p.art}" has no map sprite`);
      place(p, `prop ${p.art}`, `${where} props[${i}]`);
      if (e.props.findIndex((q) => (q.id ?? q.art) === (p.id ?? p.art)) !== i) err(`${where} props[${i}]`, `two props are called "${p.id ?? p.art}" (give one an id)`);
    });
    const waveIds = new Set<string>();
    const def: EncounterDef = {
      id, name: e.name, width, height, backdrop: e.backdrop, tiles, heroStarts: e.heroStarts.map((p) => ({ ...p })),
      ...(e.music ? { music: e.music } : {}),
      ...(e.difficulty ? { difficulty: e.difficulty } : {}),
      ...(e.party ? { party: e.party.map((p) => ({ ...p })) } : {}),
      ...(e.guestStart ? { guestStart: { ...e.guestStart } } : {}),
      enemies: e.enemies.map((en, i) => enemy(en, `${where} enemies[${i}]`)),
      props: e.props.map((p) => ({ ...p })),
      ...(e.ambush ? { ambush: true } : {}),
      ...(e.practice ? { practice: true } : {}),
      ...(e.leash !== undefined ? { leash: e.leash } : {}),
      ...(e.musicOnAppear ? { musicOnAppear: true } : {}),
      waves: e.waves.map((w, wi) => {
        if (waveIds.has(w.id)) err(`${where} waves[${wi}]`, `duplicate wave id "${w.id}"`);
        waveIds.add(w.id);
        return { id: w.id, trigger: { ...w.trigger }, enemies: w.enemies.map((en, i) => enemy(en, `${where} waves[${wi}].enemies[${i}]`)) };
      }),
    };
    encounters[id] = def;
  }
  const encounterTags = (encId: string) =>
    new Set([...(encounters[encId]?.enemies ?? []), ...(encounters[encId]?.waves.flatMap((w) => w.enemies) ?? [])].flatMap((e) => (e.tag ? [e.tag] : [])));

  // ---- maps ----------------------------------------------------------------------------------
  const maps: Campaign['maps'] = {};
  for (const [id, { where, value: m }] of raw.maps as Map<string, { where: string; value: Raw<typeof MapSchema> }>) {
    music(m.music, `${where} music`);
    const tiles = grid(m.rows, m.legend, where);
    const height = tiles.length;
    const width = tiles[0]?.length ?? 0;
    // A building's wall or door must sit under a roof, a wall or a door (the cell above it), never loose on the grass: a "floating wall"
    // reads as a stray plaster square (Q-22). Roofs, walls and doors are the terrain ids below; the town wall (rampart) is not a building.
    tiles.forEach((row, y) =>
      row.forEach((t, x) => {
        if (!FLOATING_CHECKED.has(t)) return;
        const above = y > 0 ? tiles[y - 1][x] : '';
        if (!BUILDING_CELLS.has(above)) err(`${where} tiles`, `floating wall: "${t}" at ${x},${y} has no roof, wall or door above it (put a roof over it, or make it open ground)`);
      }),
    );
    const entityIds = new Set<string>();
    const entities: MapEntity[] = m.entities.map((en, i) => {
      const w2 = `${where} entities[${i}] (${en.id})`;
      if (entityIds.has(en.id)) err(w2, `duplicate entity id "${en.id}"`);
      entityIds.add(en.id);
      if (!inBounds(en.at, width, height)) err(w2, `at ${en.at.x},${en.at.y} is outside the ${width}x${height} map`);
      let artId = en.art ?? '';
      if (en.kind === 'npc') {
        if (!en.npc) err(w2, 'an npc entity needs "npc"');
        else if (!has('npcs', en.npc)) err(w2, `unknown npc "${en.npc}"`);
        else artId = en.art ?? npcs[en.npc]?.art ?? '';
        if (artId) charArt(artId, `${w2} art`, ['map']);
      } else if (en.kind === 'object') {
        if (!en.art) err(w2, 'an object entity needs "art"');
        else if (!(en.art in art.objects)) artErr(`${w2} art`, `unknown object art "${en.art}"`);
      } else {
        if (!en.art) err(w2, 'a marker entity needs "art"');
        else charArt(en.art, `${w2} art`, ['map']);
      }
      if (en.when) cond(en.when, `${w2} when`);
      const idle = en.idle ?? (en.kind === 'npc' ? 'sway' : en.kind === 'marker' ? 'step' : 'none');
      return { id: en.id, kind: en.kind, ...(en.npc ? { npc: en.npc } : {}), art: artId, at: { ...en.at }, facing: en.facing, solid: en.solid, ...(en.when ? { when: en.when } : {}), idle, pose: en.pose, faceOnTalk: en.faceOnTalk };
    });
    const patches = m.patches.map((p, i) => {
      const t = grid(p.rows, m.legend, `${where} patches[${i}]`);
      if (!inBounds(p.at, width, height) || !inBounds({ x: p.at.x + (t[0]?.length ?? 1) - 1, y: p.at.y + t.length - 1 }, width, height)) err(`${where} patches[${i}]`, 'runs outside the map');
      cond(p.when, `${where} patches[${i}] when`);
      return { when: p.when, at: { ...p.at }, tiles: t };
    });
    const spots: MapDef['spots'] = {};
    for (const [sid, s] of Object.entries(m.spots)) {
      if (!inBounds(s, width, height)) err(`${where} spots.${sid}`, 'is outside the map');
      else {
        const t = terrain[tiles[s.y][s.x]];
        if (t && !Number.isFinite(movement.cost[movement.fieldMoveType]?.[t.kind] ?? Infinity)) err(`${where} spots.${sid}`, `stands on ${t.id}, which the party can't walk on`);
      }
      spots[sid] = { x: s.x, y: s.y, facing: s.facing };
    }
    const locationIds = new Set<string>();
    const locations: MapDef['locations'] = m.locations.map((l, i) => {
      const w2 = `${where} locations[${i}] (${l.id})`;
      if (locationIds.has(l.id)) err(w2, `duplicate location id "${l.id}"`);
      locationIds.add(l.id);
      if (!inBounds(l.at, width, height) || !inBounds({ x: l.at.x + l.w - 1, y: l.at.y + l.h - 1 }, width, height)) err(w2, `${l.w}x${l.h} at ${l.at.x},${l.at.y} runs outside the ${width}x${height} map`);
      return { id: l.id, at: { ...l.at }, w: l.w, h: l.h };
    });
    maps[id] = { id, name: m.name, kind: m.kind, ...(m.music ? { music: m.music } : {}), width, height, tiles, patches, entities, locations, spots };
  }

  // ---- conditions (story) ---------------------------------------------------------------------
  function cond(c: Condition, where: string): void {
    if ('item' in c) ref('items', c.item, `${where} item`, 'item');
    else if ('inParty' in c) ref('heroes', c.inParty, `${where} inParty`, 'hero');
    else if ('leader' in c) ref('heroes', c.leader, `${where} leader`, 'hero');
    else if ('all' in c) c.all.forEach((x, i) => cond(x, `${where}.all[${i}]`));
    else if ('any' in c) c.any.forEach((x, i) => cond(x, `${where}.any[${i}]`));
    else if ('not' in c) cond(c.not, `${where}.not`);
  }

  // ---- events --------------------------------------------------------------------------------
  const events: StoryEvent[] = [];
  const claimed = new Map<string, string>();
  const allEntityIds = new Set(Object.values(maps).flatMap((m) => m.entities.map((e) => e.id)));
  for (const [id, { where, value: ev }] of raw.events as Map<string, { where: string; value: Raw<typeof EventSchema> }>) {
    const triggers: Trigger[] = [...(ev.trigger ? [ev.trigger] : []), ...(ev.triggers ?? [])];
    if (!triggers.length) err(where, 'needs "trigger" or "triggers"');
    const battle = triggers.some((t) => BATTLE_TRIGGERS.has(t.on));
    if (battle && triggers.some((t) => !BATTLE_TRIGGERS.has(t.on))) err(where, 'mixes battle triggers (battleStart, round, unitDown, victoryScene) with field triggers');
    const encs = new Set<string>();
    const mapIds = new Set<string>();
    triggers.forEach((t, i) => {
      const w2 = `${where} triggers[${i}]`;
      if ('map' in t) {
        if (!maps[t.map]) err(w2, `unknown map "${t.map}"`);
        else {
          mapIds.add(t.map);
          if ('entity' in t && !maps[t.map].entities.some((e) => e.id === t.entity)) err(w2, `no entity "${t.entity}" on map "${t.map}"`);
          if ('location' in t && !maps[t.map].locations.some((l) => l.id === t.location)) err(w2, `no location "${t.location}" on map "${t.map}"`);
          if ('tiles' in t) for (const p of t.tiles) if (!inBounds(p, maps[t.map].width, maps[t.map].height)) err(w2, `tile ${p.x},${p.y} is outside the map`);
        }
      }
      if ('encounter' in t) {
        if (!encounters[t.encounter]) err(w2, `unknown encounter "${t.encounter}"`);
        else {
          encs.add(t.encounter);
          if (t.on === 'unitDown') {
            if (t.tag && !encounterTags(t.encounter).has(t.tag)) err(w2, `no enemy tagged "${t.tag}" in encounter "${t.encounter}"`);
            if (t.monster) ref('monsters', t.monster, `${w2} monster`, 'monster');
          }
        }
      }
    });
    if (ev.when) cond(ev.when, `${where} when`);
    const check = (acts: StoryAction[], w: string) =>
      acts.forEach((a, i) => {
        const w2 = `${w}[${i}] ${a.do}`;
        if (battle && !BATTLE_ACTIONS.has(a.do)) err(w2, 'not allowed in a battle event (battleStart, round, unitDown, victoryScene)');
        if (!battle && FIELD_ONLY_FORBIDDEN.has(a.do)) err(w2, 'only allowed in a battle event');
        switch (a.do) {
          case 'say':
            if (!!a.dialogue === !!a.lines) err(w2, 'needs exactly one of "dialogue" or "lines"');
            if (a.dialogue) ref('dialogue', a.dialogue, w2, 'dialogue');
            a.lines?.forEach((l, j) => line(l as Raw<typeof DialogueLineSchema>, `${w2} lines[${j}]`));
            break;
          case 'ask':
            line(a.line as Raw<typeof DialogueLineSchema>, `${w2} line`);
            a.choices.forEach((c, j) => check(c.then, `${w2} choices[${j}].then`));
            break;
          case 'if':
            cond(a.cond, `${w2} cond`);
            check(a.then, `${w2} then`);
            if (a.else) check(a.else, `${w2} else`);
            break;
          case 'giveItem':
          case 'takeItem':
            ref('items', a.item, w2, 'item');
            break;
          case 'giveGear':
            ref('gear', a.gear, w2, 'gear');
            break;
          case 'giveRune':
            ref('runes', a.rune, w2, 'rune');
            break;
          case 'heroJoin':
          case 'heroLeave':
            ref('heroes', a.hero, w2, 'hero');
            break;
          case 'setHeroArt':
            ref('heroes', a.hero, w2, 'hero');
            charArt(a.art, `${w2} art`, ['map', 'battle', 'face']);
            break;
          case 'equipAbility': {
            ref('heroes', a.hero, w2, 'hero');
            ref('abilities', a.ability, w2, 'ability');
            const h = heroes[a.hero];
            if (h && !h.learnset.some((l) => l.abilityId === a.ability)) warn(w2, `"${a.hero}" never learns "${a.ability}"`);
            break;
          }
          case 'guestJoin':
            ref('heroes', a.hero, w2, 'hero');
            if (heroes[a.hero] && !heroes[a.hero].guest) warn(w2, `"${a.hero}" is not marked guest: true`);
            break;
          case 'moveEntity':
          case 'faceEntity': {
            const onMap = [...mapIds].some((m) => maps[m]?.entities.some((e) => e.id === a.entity));
            if (!onMap && !allEntityIds.has(a.entity)) err(w2, `unknown entity "${a.entity}"`);
            break;
          }
          case 'warp': {
            const m = maps[a.map];
            if (!m) err(w2, `unknown map "${a.map}"`);
            else if (a.spot && !m.spots[a.spot]) err(w2, `no spot "${a.spot}" on map "${a.map}"`);
            else if (!a.spot && !a.at) err(w2, 'needs "spot" or "at"');
            else if (a.at && !inBounds(a.at, m.width, m.height)) err(w2, 'at is outside the map');
            break;
          }
          case 'setStage':
            if (!maps[a.map]) err(w2, `unknown map "${a.map}"`);
            break;
          case 'startBattle':
            ref('encounters', a.encounter, w2, 'encounter');
            break;
          case 'illustration':
            ref('illustrations', a.id, w2, 'illustration');
            break;
          case 'run':
            if (a.event === id) err(w2, 'an event cannot run itself');
            else ref('events', a.event, w2, 'event');
            break;
          case 'spawnWave':
            if (![...encs].some((e) => encounters[e]?.waves.some((wv) => wv.id === a.wave))) err(w2, `no wave "${a.wave}" in ${[...encs].join(', ') || 'this event\'s encounter'}`);
            break;
          case 'defeatTag':
            if (![...encs].some((e) => encounterTags(e).has(a.tag))) err(w2, `no enemy tagged "${a.tag}" in ${[...encs].join(', ') || 'this event\'s encounter'}`);
            break;
          case 'stage':
            a.moves.forEach((m, j) => {
              const w3 = `${w2} moves[${j}]`;
              if (m.to && m.exit) err(w3, 'give "to" or "exit", not both');
              if (!m.pose && !m.to && !m.exit) err(w3, 'needs a "pose", a "to" or an "exit"');
              const known = [...encs].some((e) => (encounters[e]?.props ?? []).some((p) => (p.id ?? p.art) === m.actor) || encounterTags(e).has(m.actor)) || !!heroes[m.actor] || /^[a-z0-9-]+-\d+$/.test(m.actor);
              if (!known) err(w3, `unknown actor "${m.actor}" (a prop id, an enemy tag, a hero id or a unit id) in ${[...encs].join(', ') || 'this event\'s encounter'}`);
              if (m.pose && !(encs.size && [...encs].some((e) => (encounters[e]?.props ?? []).some((p) => (p.id ?? p.art) === m.actor))) && !heroes[m.actor]) warn(w3, `"pose" only changes a prop's angle; "${m.actor}" is not a prop`);
            });
            break;
          case 'appear':
            if (![...encs].some((e) => encounters[e]?.enemies.some((en) => en.offstage && en.tag === a.tag))) err(w2, `no offstage enemy tagged "${a.tag}" in ${[...encs].join(', ') || 'this event\'s encounter'}`);
            break;
          case 'reveal':
            if (![...encs].some((e) => encounterTags(e).has(a.tag))) err(w2, `no enemy tagged "${a.tag}" in ${[...encs].join(', ') || 'this event\'s encounter'}`);
            break;
          case 'applyCondition':
            if (![...encs].some((e) => encounterTags(e).has(a.tag))) err(w2, `no enemy tagged "${a.tag}" in ${[...encs].join(', ') || 'this event\'s encounter'}`);
            ref('conditions', a.condition, w2, 'condition');
            break;
          default:
            break;
        }
      });
    check(ev.actions, `${where} actions`);
    const afterBattle = (acts: StoryAction[], w: string): void => {
      acts.forEach((a, i) => {
        if (a.do === 'startBattle' && i < acts.length - 1) warn(`${w}[${i}]`, 'actions after startBattle never run (put them in the victory/defeat events)');
        if (a.do === 'if') {
          afterBattle(a.then, `${w}[${i}].then`);
          if (a.else) afterBattle(a.else, `${w}[${i}].else`);
        }
        if (a.do === 'ask') a.choices.forEach((c, j) => afterBattle(c.then, `${w}[${i}].choices[${j}].then`));
      });
    };
    afterBattle(ev.actions, `${where} actions`);
    // One trigger runs one event (the first match): an unconditional event shadows later ones.
    for (const t of triggers) {
      const sig = JSON.stringify(t);
      const prior = claimed.get(sig);
      if (prior) warn(where, `can never run on ${t.on}: event "${prior}" has the same trigger and no condition`);
    }
    if (!ev.when && !ev.once) for (const t of triggers) if (!claimed.has(JSON.stringify(t))) claimed.set(JSON.stringify(t), id);
    events.push({ id, triggers, ...(ev.when ? { when: ev.when } : {}), once: ev.once, actions: ev.actions });
  }

  // ---- manifest ------------------------------------------------------------------------------
  // A playable campaign must have a start state. A building one may not have one yet; once it has, it is checked the same way.
  if (!building || manifest.start || manifest.defeatSpot) {
    if (!manifest.start) err('campaign.json start', 'a defeatSpot needs a start');
    if (!manifest.defeatSpot) err('campaign.json defeatSpot', 'a start needs a defeatSpot');
  }
  if (manifest.start && manifest.defeatSpot) {
    const startMap = maps[manifest.start.map];
    if (!startMap) err('campaign.json start.map', `unknown map "${manifest.start.map}"`);
    else if (!startMap.spots[manifest.start.spot]) err('campaign.json start.spot', `no spot "${manifest.start.spot}" on map "${manifest.start.map}"`);
    manifest.start.party.forEach((p, i) => {
      const h = heroes[p.hero];
      if (!h) err(`campaign.json start.party[${i}]`, `unknown hero "${p.hero}"`);
      else if (p.level > h.growth.length) err(`campaign.json start.party[${i}]`, `level ${p.level} is past ${p.hero}'s growth table`);
    });
    if (manifest.start.party.length > manifest.partySize) err('campaign.json start.party', `more heroes than partySize ${manifest.partySize}`);
    for (const it of Object.keys(manifest.start.bag)) ref('items', it, 'campaign.json start.bag', 'item');
    const dm = maps[manifest.defeatSpot.map];
    if (!dm) err('campaign.json defeatSpot.map', `unknown map "${manifest.defeatSpot.map}"`);
    else if (!dm.spots[manifest.defeatSpot.spot]) err('campaign.json defeatSpot.spot', `no spot "${manifest.defeatSpot.spot}" on map "${manifest.defeatSpot.map}"`);
  }

  // ---- approved portraits and dev checkpoints ------------------------------------------------
  approvedPortraits?.forEach((a, i) => charArt(a, `approved-portraits.json[${i}]`, ['portrait']));
  devCheckpoints?.forEach((d, i) => {
    const w = `dev-checkpoints.json[${i}] (${d.id})`;
    if (devCheckpoints.findIndex((o) => o.id === d.id) !== i) err(w, `duplicate checkpoint id "${d.id}"`);
    if (d.encounter && !encounters[d.encounter]) err(`${w} encounter`, `unknown encounter "${d.encounter}"`);
    // A field checkpoint stands at its map and spot; a battle one starts the fight and keeps its map and spot as where the party stands when it ends (the start spot if absent).
    if (!d.encounter || d.map || d.spot) {
      const m = d.map ? maps[d.map] : undefined;
      if (!m) err(`${w} map`, `unknown map "${d.map}"`);
      else if (!d.spot || !m.spots[d.spot]) err(`${w} spot`, `no spot "${d.spot}" on map "${d.map}"`);
    }
    for (const h of Object.values(heroes)) if (!h.guest && d.level > h.growth.length) err(`${w} level`, `level ${d.level} is past ${h.id}'s growth table`);
  });

  if (errors.length) return { campaign: null, status, errors, warnings };
  if (building) {
    const m = manifest as unknown as BuildingCampaign['manifest'];
    const gaps = [...new Set(artGaps)];
    if (gaps.length) warnings.push(`building campaign: ${gaps.length} art id${gaps.length === 1 ? '' : 's'} not drawn yet (${gaps.join('; ')})`);
    const bm: BuildingCampaign['manifest'] = { id: m.id, name: m.name, formatVersion: m.formatVersion, artPack: m.artPack, levelCap: m.levelCap, partySize: m.partySize, guestSeats: m.guestSeats, panelTitle: m.panelTitle, ...(m.music ? { music: m.music } : {}), notes: m.notes, ...(m.start ? { start: { ...m.start } } : {}), ...(m.defeatSpot ? { defeatSpot: { ...m.defeatSpot } } : {}) };
    const built: BuildingCampaign = { id: m.id, manifest: bm, tuning: rules, movement, terrain, conditions, zones, abilities, items, gear, runes, heroes, monsters, dropTables, encounters, maps, npcs, dialogue, illustrations, audio, events };
    return { campaign: null, status, building: built, errors, warnings: [...warnings, 'building campaign: validated and compiled, not playable'] };
  }
  const campaign: Campaign = {
    id: manifest.id,
    manifest: { ...manifest, start: { ...manifest.start } },
    tuning: rules,
    movement,
    terrain,
    conditions,
    zones,
    abilities,
    items,
    gear,
    runes,
    heroes,
    monsters,
    dropTables,
    encounters,
    maps,
    npcs,
    dialogue,
    illustrations,
    audio,
    events,
    text,
    ...(guide ? { guide } : {}),
    ...(devCheckpoints ? { devCheckpoints } : {}),
    ...(approvedPortraits ? { approvedPortraits } : {}),
  };
  return { campaign, status, errors, warnings };
}

/** The art catalog a compiled campaign was checked against, for the engine's boot check. */
export function parseArtCatalog(input: unknown): ArtCatalog {
  return ArtCatalogSchema.parse(input);
}
