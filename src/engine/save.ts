/**
 * SAVES (docs/architecture.md §9, D-056): a few slots per campaign, versioned, migrated forward,
 * and sanitized against the current content on load so a content change never crashes a save.
 * Pure: storage is passed in (localStorage in the browser, a Map in tests).
 */
import type { Campaign } from '../campaign';
import { learnedAbilities, statRowAt, type HeroProgress } from '../rules';
import { blankSession, type Session } from './session';

export const SAVE_FORMAT = 1;
export const SAVE_SLOTS = 3;

export interface SaveStorage {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
}

export interface SaveSummary {
  level: number;
  map: string;
  mapName: string;
  playMs: number;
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
const MIGRATIONS: Record<number, (file: Record<string, unknown>) => Record<string, unknown>> = {};

export const slotKey = (campaignId: string, slot: number): string => `ishetar:${campaignId}:slot${slot}`;

/** The browser's localStorage, or an in-memory stand-in where it's unavailable (private mode). */
export function browserStorage(): SaveStorage {
  try {
    const ls = window.localStorage;
    const probe = '__ishetar_probe';
    ls.setItem(probe, '1');
    ls.removeItem(probe);
    return ls;
  } catch {
    const mem = new Map<string, string>();
    return { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => void mem.set(k, v) };
  }
}

export function writeSave(storage: SaveStorage, s: Session, c: Campaign, slot: number, now: Date = new Date()): SaveFile {
  const file: SaveFile = {
    format: SAVE_FORMAT,
    campaign: c.id,
    savedAt: now.toISOString(),
    summary: {
      level: Math.max(0, ...s.party.map((h) => h.level)),
      map: s.position.map,
      mapName: c.maps[s.position.map]?.name ?? s.position.map,
      playMs: s.playMs,
    },
    session: structuredClone(s),
  };
  storage.setItem(slotKey(c.id, slot), JSON.stringify(file));
  return file;
}

/** Parse and migrate a slot without touching content. */
function readFile(storage: SaveStorage, campaignId: string, slot: number): LoadFailure | { ok: 'raw'; file: SaveFile } {
  const raw = storage.getItem(slotKey(campaignId, slot));
  if (raw === null) return { ok: false, reason: 'empty' };
  let file: Record<string, unknown>;
  try {
    file = JSON.parse(raw) as Record<string, unknown>;
  } catch {
    return { ok: false, reason: 'corrupt', detail: 'not JSON' };
  }
  if (typeof file !== 'object' || file === null || typeof file.format !== 'number' || typeof file.session !== 'object') {
    return { ok: false, reason: 'corrupt', detail: 'not a save file' };
  }
  if (file.format > SAVE_FORMAT) return { ok: false, reason: 'newer', detail: `format ${file.format}, this build reads ${SAVE_FORMAT}` };
  while ((file.format as number) < SAVE_FORMAT) {
    const step = MIGRATIONS[file.format as number];
    if (!step) return { ok: false, reason: 'corrupt', detail: `no migration from format ${file.format}` };
    file = { ...step(file), format: (file.format as number) + 1 };
  }
  if (file.campaign !== campaignId) return { ok: false, reason: 'other-campaign', detail: String(file.campaign) };
  return { ok: 'raw', file: file as unknown as SaveFile };
}

/** The slot menu's line: a summary, null for an empty slot, or the reason it can't load. */
export function slotInfo(storage: SaveStorage, campaignId: string, slot: number): { savedAt: string; summary: SaveSummary } | null | { error: string } {
  const r = readFile(storage, campaignId, slot);
  if (r.ok === 'raw') return { savedAt: r.file.savedAt, summary: r.file.summary };
  if (r.reason === 'empty') return null;
  return { error: r.reason };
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
  const s: Session = { ...blankSession(), ...structuredClone(input), settings: { ...blankSession().settings, ...(input.settings ?? {}) } };
  s.campaign = c.id;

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
    const equipped = (h.equipped ?? []).filter((a) => known.has(a));
    if (equipped.length !== (h.equipped ?? []).length) repairs.push(`${h.id}: dropped equipped abilities it no longer knows`);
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
      xp: Math.max(0, Math.min(h.xp || 0, c.tuning.xp.perLevel - 1)),
      maxHp,
      maxMana,
      hp: Math.max(0, Math.min(h.hp ?? maxHp, maxHp)),
      mana: Math.max(0, Math.min(h.mana ?? maxMana, maxMana)),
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
    const onSolid = map.entities.some((e) => e.solid && e.at.x === x && e.at.y === y);
    if (!walkable || onSolid) {
      repairs.push(`position: ${x},${y} on "${map.id}" is no longer walkable; moved to the start`);
      s.position = startSpot();
    }
  }
  if (!Number.isFinite(s.dropPity)) s.dropPity = 0;
  if (!Number.isFinite(s.playMs)) s.playMs = 0;
  return { session: s, repairs };
}
