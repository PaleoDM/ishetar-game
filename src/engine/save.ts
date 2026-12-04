/**
 * SAVES (docs/architecture.md §9, D-056): a few slots per campaign, versioned, migrated forward,
 * and sanitized against the current content on load so a content change never crashes a save.
 * Pure: storage is passed in (localStorage in the browser, a Map in tests).
 */
import { xpNeeded, type Campaign } from '../campaign';
import { learnedAbilities, statRowAt, type HeroProgress } from '../rules';
import { blankSession, type Session } from './session';

const FACINGS = ['up', 'down', 'left', 'right'];

/**
 * 2: settings moved out of the session to the device-wide store (engine/settings.ts); see MIGRATIONS[1].
 * 3: `session.entities`, where story events left moved NPCs and objects (Q-4); see MIGRATIONS[2].
 * 4: `session.heroArt`, the art ids story events gave heroes (`setHeroArt`); see MIGRATIONS[3].
 * 5: `session.leader`, the hero the player chose at the start (D-136); see MIGRATIONS[4].
 * 6: `session.chapter`, the chapter the party is in (D-303, Chapter 2); see MIGRATIONS[5].
 */
export const SAVE_FORMAT = 6;
export const SAVE_SLOTS = 3;

export interface SaveStorage {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  /** Optional: a storage without it clears a slot by writing an empty string (read back as empty). */
  removeItem?(key: string): void;
}

export interface SaveSummary {
  level: number;
  map: string;
  mapName: string;
  playMs: number;
  /** The chapter label for the slot card (chapterLabel()); written only when the campaign has chapters. */
  chapter?: string;
}

export interface SaveFile {
  format: number;
  campaign: string;
  savedAt: string;
  summary: SaveSummary;
  session: Session;
}

export type LoadFailure = { ok: false; reason: 'empty' | 'corrupt' | 'newer' | 'other-campaign'; detail?: string };
export type LoadResult = { ok: true; file: SaveFile; session: Session; repairs: string[] } | LoadFailure;

/** MIGRATIONS[n] upgrades a format-n file to format n+1. Add one whenever SAVE_FORMAT goes up. */
const MIGRATIONS: Record<number, (file: Record<string, unknown>) => Record<string, unknown>> = {
  // 1 -> 2: settings left the session (they are device preferences now), so a save no longer carries them.
  1: (file) => {
    const session = { ...(file.session as Record<string, unknown>) };
    delete session.settings;
    return { ...file, session };
  },
  // 2 -> 3: remembered entity moves. An older save never recorded any, so every entity stands where its map puts it.
  2: (file) => ({ ...file, session: { ...(file.session as Record<string, unknown>), entities: {} } }),
  // 3 -> 4: hero art overrides. An older save never changed anyone's art, so every hero wears the art in its own file.
  3: (file) => ({ ...file, session: { ...(file.session as Record<string, unknown>), heroArt: {} } }),
  // 4 -> 5: the chosen hero. An older save never chose one, so the leader is whoever led the party: the first hero in it.
  4: (file) => {
    const session = { ...(file.session as Record<string, unknown>) };
    const first = Array.isArray(session.party) ? (session.party[0] as { id?: string } | undefined)?.id : undefined;
    return { ...file, session: { ...session, leader: typeof first === 'string' ? first : '' } };
  },
  // 5 -> 6: the chapter (D-303). Every save made before Chapter 2 was built is a Chapter 1 save, including one made in Ishetar after the maple:
  // that one stays in Chapter 1 here, and the load-time story event (`chapterAtLeast: 2` not yet true) plays the Chapter 2 card once and moves it forward (D-381).
  // (Its slot card has no chapter label until it is saved again; the save select shows the first chapter's for a save without one.)
  5: (file) => ({ ...file, session: { ...(file.session as Record<string, unknown>), chapter: 1 } }),
};

/** The label of the chapter the party is in, or null for a campaign without chapters (the slice). */
export function chapterLabel(c: Campaign, s: Session): string | null {
  const chapters = c.manifest.chapters;
  if (!chapters?.length) return null;
  return chapters[Math.min(Math.max(1, Math.floor(s.chapter || 1)), chapters.length) - 1].label;
}

export const slotKey = (campaignId: string, slot: number): string => `ishetar:${campaignId}:slot${slot}`;

/** The browser's localStorage, or an in-memory stand-in where it's unavailable (private mode). */
let storageCache: SaveStorage | null = null;
export function browserStorage(): SaveStorage {
  if (storageCache) return storageCache;
  storageCache = openBrowserStorage();
  return storageCache;
}

function openBrowserStorage(): SaveStorage {
  try {
    const ls = window.localStorage;
    const probe = '__ishetar_probe';
    ls.setItem(probe, '1');
    ls.removeItem(probe);
    return ls;
  } catch {
    const mem = new Map<string, string>();
    return { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => void mem.set(k, v), removeItem: (k) => void mem.delete(k) };
  }
}

/** A save file for a session: the summary is derived here, never trusted from outside. */
export function buildSaveFile(s: Session, c: Campaign, savedAt: string): SaveFile {
  const summary: SaveSummary = {
    level: Math.max(0, ...s.party.map((h) => h.level)),
    map: s.position.map,
    mapName: c.maps[s.position.map]?.name ?? s.position.map,
    playMs: s.playMs,
  };
  const chapter = chapterLabel(c, s);
  if (chapter) summary.chapter = chapter;
  return { format: SAVE_FORMAT, campaign: c.id, savedAt, summary, session: structuredClone(s) };
}

export function writeSave(storage: SaveStorage, s: Session, c: Campaign, slot: number, now: Date = new Date()): SaveFile {
  const file = buildSaveFile(s, c, now.toISOString());
  storage.setItem(slotKey(c.id, slot), JSON.stringify(file));
  return file;
}

/** Empty a slot. */
export function deleteSave(storage: SaveStorage, campaignId: string, slot: number): void {
  if (storage.removeItem) storage.removeItem(slotKey(campaignId, slot));
  else storage.setItem(slotKey(campaignId, slot), '');
}

/**
 * Check and migrate one decoded save file. Shared by slot loading and by import, so a file that
 * arrives from outside is judged by exactly the rules a stored one is.
 */
export function parseSaveFile(value: unknown, campaignId: string): LoadFailure | { ok: 'raw'; file: SaveFile } {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) return { ok: false, reason: 'corrupt', detail: 'not a save file' };
  let file = value as Record<string, unknown>;
  if (typeof file.format !== 'number' || !Number.isInteger(file.format) || file.format < 1 || typeof file.session !== 'object' || file.session === null) {
    return { ok: false, reason: 'corrupt', detail: 'not a save file' };
  }
  if (file.format > SAVE_FORMAT) return { ok: false, reason: 'newer', detail: `format ${file.format}, this build reads ${SAVE_FORMAT}` };
  while ((file.format as number) < SAVE_FORMAT) {
    const step = MIGRATIONS[file.format as number];
    if (!step) return { ok: false, reason: 'corrupt', detail: `no migration from format ${file.format}` };
    file = { ...step(file), format: (file.format as number) + 1 };
  }
  if (file.campaign !== campaignId) return { ok: false, reason: 'other-campaign', detail: String(file.campaign) };
  if (typeof file.savedAt !== 'string' || Number.isNaN(Date.parse(file.savedAt)) || typeof file.summary !== 'object' || file.summary === null) {
    return { ok: false, reason: 'corrupt', detail: 'missing save details' };
  }
  return { ok: 'raw', file: file as unknown as SaveFile };
}

/** Parse and migrate a slot without touching content. */
function readFile(storage: SaveStorage, campaignId: string, slot: number): LoadFailure | { ok: 'raw'; file: SaveFile } {
  const raw = storage.getItem(slotKey(campaignId, slot));
  if (raw === null || raw === '') return { ok: false, reason: 'empty' };
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return { ok: false, reason: 'corrupt', detail: 'not JSON' };
  }
  return parseSaveFile(parsed, campaignId);
}

/** A slot's migrated save file as stored (not sanitized), for export. */
export function readSlotFile(storage: SaveStorage, campaignId: string, slot: number): { ok: true; file: SaveFile } | LoadFailure {
  const r = readFile(storage, campaignId, slot);
  return r.ok === 'raw' ? { ok: true, file: r.file } : r;
}

/** The slot menu's line: a summary, null for an empty slot, or the reason it can't load. */
export function slotInfo(storage: SaveStorage, campaignId: string, slot: number): { savedAt: string; summary: SaveSummary } | null | { error: string } {
  const r = readFile(storage, campaignId, slot);
  if (r.ok === 'raw') return { savedAt: r.file.savedAt, summary: r.file.summary };
  if (r.reason === 'empty') return null;
  return { error: r.reason };
}

/**
 * Judge a save file that came from outside (an import): decode rules, then the same sanitizer a
 * load uses. The result is a file ready to store: sanitized session, summary derived from it.
 */
export function acceptSaveFile(value: unknown, c: Campaign): { ok: true; file: SaveFile; repairs: string[] } | LoadFailure {
  const r = parseSaveFile(value, c.id);
  if (r.ok !== 'raw') return r;
  const { session, repairs } = sanitizeSession(r.file.session, c);
  return { ok: true, file: buildSaveFile(session, c, new Date(r.file.savedAt).toISOString()), repairs };
}

/** Store an accepted file in a slot. */
export function storeSaveFile(storage: SaveStorage, c: Campaign, slot: number, file: SaveFile): void {
  storage.setItem(slotKey(c.id, slot), JSON.stringify(file));
}

export function loadSave(storage: SaveStorage, c: Campaign, slot: number): LoadResult {
  const r = readFile(storage, c.id, slot);
  if (r.ok !== 'raw') return r;
  const { session, repairs } = sanitizeSession(r.file.session, c);
  return { ok: true, file: r.file, session, repairs };
}

/**
 * Repair a saved session against the current content: drop what no longer exists, clamp what
 * changed, move the party off a map or tile it can no longer stand on. Returns the repairs made.
 */
export function sanitizeSession(input: Session, c: Campaign): { session: Session; repairs: string[] } {
  const repairs: string[] = [];
  const s: Session = { ...blankSession(), ...structuredClone(input) };
  delete (s as unknown as Record<string, unknown>).settings; // a legacy format-1 field; settings live in engine/settings.ts
  s.campaign = c.id;
  // The chapter is a whole number from 1 to the campaign's last chapter (a campaign without chapters is always chapter 1).
  const lastChapter = c.manifest.chapters?.length ?? 1;
  const chapter = Number.isFinite(s.chapter) ? Math.min(Math.max(1, Math.floor(s.chapter)), lastChapter) : 1;
  if (chapter !== s.chapter) repairs.push(`chapter ${String(s.chapter)} set to ${chapter}`);
  s.chapter = chapter;

  const fixHero = (h: HeroProgress, where: string): HeroProgress | null => {
    if (!c.heroes[h.id]) {
      repairs.push(`${where}: hero "${h.id}" no longer exists; removed`);
      return null;
    }
    const def = c.heroes[h.id];
    const level = Math.min(Math.max(1, Math.floor(h.level || 1)), def.growth.length);
    if (level !== h.level) repairs.push(`${h.id}: level ${h.level} clamped to ${level}`);
    const row = statRowAt(def, level);
    const known = new Set(learnedAbilities(def, level));
    let equipped = (h.equipped ?? []).filter((a) => known.has(a));
    if (equipped.length !== (h.equipped ?? []).length) repairs.push(`${h.id}: dropped equipped abilities it no longer knows`);
    // A chosen loadout keeps the free attack in slot 1 (D-048). If it lost it (an ability was cut), put it back first.
    const attack = learnedAbilities(def, level)[0];
    if (equipped.length > 0 && attack && equipped[0] !== attack) {
      equipped = [attack, ...equipped.filter((a) => a !== attack)].slice(0, c.tuning.abilitySlots);
      repairs.push(`${h.id}: put the free attack back in slot 1`);
    }
    const conditions = (h.conditions ?? []).filter((x) => c.conditions[x.id]);
    if (conditions.length !== (h.conditions ?? []).length) repairs.push(`${h.id}: dropped unknown conditions`);
    const gear = h.gear && c.gear[h.gear] ? h.gear : null;
    if (h.gear && !gear) repairs.push(`${h.id}: gear "${h.gear}" no longer exists`);
    const rune = h.rune && c.runes[h.rune] ? h.rune : null;
    if (h.rune && !rune) repairs.push(`${h.id}: rune "${h.rune}" no longer exists`);
    const maxHp = row.maxHp;
    const maxMana = row.maxMana;
    return {
      ...h,
      level,
      xp: Math.max(0, Math.min(h.xp || 0, xpNeeded(c.tuning.xp, level) - 1)), // toward the next level: 50 for level 2, then 100, 250 for level 5 (D-207, D-278)
      maxHp,
      maxMana,
      // The stat tables changed under old saves (D-280, D-281): current HP and pool are clamped to the new maxima, a damaged hero is not healed,
      // and one who was full stays full.
      hp: !h.knockedOut && (h.hp ?? Infinity) >= (h.maxHp || 0) ? maxHp : Math.max(0, Math.min(h.hp ?? maxHp, maxHp)),
      mana: (h.mana ?? Infinity) >= (h.maxMana || 0) ? maxMana : Math.max(0, Math.min(h.mana ?? maxMana, maxMana)),
      conditions,
      knockedOut: !!h.knockedOut,
      equipped,
      gear,
      rune,
    };
  };

  s.party = (s.party ?? []).map((h, i) => fixHero(h, `party[${i}]`)).filter((h): h is HeroProgress => !!h);
  s.guest = s.guest ? fixHero(s.guest, 'guest') : null;
  if (!s.party.length) {
    repairs.push('party was empty; restored the starting party');
    s.party = c.manifest.start.party.map((p) => fixHero({ id: p.hero, level: p.level, xp: 0, hp: Infinity, maxHp: 0, mana: Infinity, maxMana: 0, conditions: [], knockedOut: false, equipped: [], gear: null, rune: null }, 'start')!);
  }

  // The chosen hero must be someone on the roster; otherwise the first hero leads (as it did before format 5).
  if (!s.party.some((h) => h.id === s.leader)) {
    if (s.leader) repairs.push(`leader "${s.leader}" is not on the roster; ${s.party[0].id} leads`);
    s.leader = s.party[0].id;
  }

  for (const [id, n] of Object.entries(s.bag)) {
    if (!c.items[id] || !(n > 0)) {
      if (!c.items[id]) repairs.push(`bag: item "${id}" no longer exists; removed`);
      delete s.bag[id];
    }
  }
  const keepOwned = (list: string[], table: Record<string, unknown>, what: string) =>
    list.filter((id) => {
      if (!table[id]) repairs.push(`${what} "${id}" no longer exists; removed`);
      return !!table[id];
    });
  s.gear = keepOwned(s.gear ?? [], c.gear, 'gear');
  s.runes = keepOwned(s.runes ?? [], c.runes, 'rune');

  // Remembered entity moves: keep the ones that still make sense (the map and entity exist, the tile is on the map and enterable).
  const kept: Session['entities'] = {};
  for (const [key, p] of Object.entries(s.entities ?? {})) {
    const [mapId, entityId] = key.split('/');
    const m = c.maps[mapId];
    const tid = m?.tiles[p?.y]?.[p?.x];
    const kind = tid ? c.terrain[tid]?.kind : undefined;
    const known = !!m?.entities.some((e) => e.id === entityId);
    const enterable = kind !== undefined && Object.values(c.movement.cost).some((row) => Number.isFinite(row[kind] ?? Infinity));
    if (!known || !enterable || !FACINGS.includes(p.facing)) repairs.push(`entities: "${key}" no longer exists or its tile is blocked; it stands at its map's own place`);
    else kept[key] = { x: p.x, y: p.y, facing: p.facing };
  }
  s.entities = kept;

  // Hero art overrides: keep the ones for heroes that still exist.
  const art: Session['heroArt'] = {};
  for (const [hero, id] of Object.entries(s.heroArt ?? {})) {
    if (c.heroes[hero] && typeof id === 'string' && id) art[hero] = id;
    else repairs.push(`heroArt: "${hero}" no longer exists; its art override was dropped`);
  }
  s.heroArt = art;
  const map = c.maps[s.position?.map];
  const startSpot = () => {
    const st = c.manifest.start;
    const sp = c.maps[st.map].spots[st.spot];
    return { map: st.map, x: sp.x, y: sp.y, facing: sp.facing };
  };
  if (!map) {
    repairs.push(`position: map "${s.position?.map}" no longer exists; moved to the start`);
    s.position = startSpot();
  } else {
    const { x, y } = s.position;
    const tid = map.tiles[y]?.[x];
    const kind = tid ? c.terrain[tid]?.kind : undefined;
    const walkable = kind !== undefined && Number.isFinite(c.movement.cost[c.movement.fieldMoveType]?.[kind] ?? Infinity);
    const onSolid = map.entities.some((e) => {
      const at = s.entities[`${map.id}/${e.id}`] ?? e.at; // where it stands now, after any story move
      return e.solid && ((at.x === x && at.y === y) || !!e.footprint?.some((f) => at.x + f.dx === x && at.y + f.dy === y));
    });
    if (!walkable || onSolid) {
      repairs.push(`position: ${x},${y} on "${map.id}" is no longer walkable; moved to the start`);
      s.position = startSpot();
    }
  }
  if (!Number.isFinite(s.dropPity)) s.dropPity = 0;
  if (!Number.isFinite(s.playMs)) s.playMs = 0;
  return { session: s, repairs };
}
