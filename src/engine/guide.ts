/**
 * THE COMBAT GUIDE (D-144, D-145, D-147; playtest notes 3, 4 and 7), pure and tested. Two halves:
 *
 *  - GENERAL pages (Hrothgar's Guide): hand-written structure and voice in `content/<campaign>/guide.json`, laid out as bullets and
 *    tables, with every number and rule value a `{data.path}` token resolved against the campaign's own data at render time
 *    (`guideRoot`). Nothing is typed by hand. A line is read as:
 *      `- text`           a bullet
 *      `## text`          a heading
 *      `| a | b |`        a table row (a following `|---|` row makes the row above it the header)
 *      `@name`            a table built from the data (`@conditions`, `@movecost`, `@landeffect`, `@items`; see DIRECTIVES)
 *      anything else      one line of plain prose
 *    A token may carry a format: `{rules.xp.together.zeroAt:pct}` shows 0.5 as 50%.
 *  - HERO pages (Sombra's Guide): a status page per hero (`ui/heroStatus.ts`), generated from the heroes' data, with the shared
 *    ability card (`ui/abilityText.ts`). A learnset change needs no guide change.
 *
 * A general page records a fingerprint of the data it draws on (`stamp`); `scripts/guide-check.mjs` (a verify step) fails when the
 * data moved since the page was last reviewed, and `npm run guide:stamp -- <page>` re-stamps it. A page written ahead of its data
 * lists the paths it waits for in `pending`: a line citing a pending path that isn't in the data yet is left out, and the check fails
 * once the path arrives, so the page is re-read and the list shrinks. The review export is `guideDraft.ts`.
 */
import type { Campaign, ConditionDef, ItemDef } from '../campaign';
import type { GuidePage } from '../campaign/schema';
import { guideHeroIds, heroStatus } from './ui/heroStatus';
import { joinWords, showDice, showValue, words } from './ui/words';

export type GuideBlock =
  | { kind: 'text'; text: string }
  | { kind: 'bullet'; text: string }
  | { kind: 'heading'; text: string }
  | { kind: 'table'; header: string[] | null; rows: string[][] }
  | { kind: 'gap' };

export interface GuideScreen {
  blocks: GuideBlock[];
}

export interface GuideSection {
  id: string;
  title: string;
  /** 'general': Hrothgar's text pages. 'hero': a status page (`hero` is the hero's id; `screens` is empty). */
  kind: 'general' | 'hero';
  screens: GuideScreen[];
  hero?: string;
}

/** The data a token path starts from. */
export function guideRoot(c: Campaign): Record<string, unknown> {
  return { rules: c.tuning, move: c.movement, terrain: c.terrain, cond: c.conditions, items: c.items, heroes: c.heroes, abilities: c.abilities, manifest: c.manifest };
}

const TOKEN = /\{([a-z][A-Za-z0-9_.-]*)(?::([a-z]+))?\}/g;

/** One value at a dotted path (numeric segments index arrays), or undefined. */
export function valueAt(root: unknown, path: string): unknown {
  let v: unknown = root;
  for (const seg of path.split('.')) {
    if (v === null || typeof v !== 'object') return undefined;
    v = (v as Record<string, unknown>)[seg];
  }
  return v;
}

const isDice = (v: unknown): boolean => !!v && typeof v === 'object' && 'fixed' in v && 'count' in v && 'sides' in v;
const isValue = (v: unknown): boolean => v !== undefined && (typeof v !== 'object' || v === null || isDice(v) || Array.isArray(v));

function show(v: unknown, fmt?: string): string {
  if (fmt === 'pct' && typeof v === 'number') return `${Math.round(v * 100)}%`;
  if (typeof v === 'number' && !Number.isFinite(v)) return '-';
  if (Array.isArray(v)) return v.map((x) => show(x)).join(', ');
  return showValue(v);
}

/** Fill every `{path}` token. An unresolved token throws, so a stale path can never reach the player. */
export function resolveTokens(text: string, c: Campaign): string {
  const root = guideRoot(c);
  return text.replace(TOKEN, (_m, path: string, fmt?: string) => {
    const v = valueAt(root, path);
    if (!isValue(v)) throw new Error(`guide: "{${path}}" is not a value in the campaign data`);
    return show(v, fmt);
  });
}

/** The token paths a line cites. */
const tokensIn = (line: string): string[] => [...line.matchAll(TOKEN)].map((m) => m[1]);

// ------------------------------------------------------------------------------------------------ tables built from the data

interface Directive {
  /** The data the table draws on (added to the page's fingerprint). */
  watch: string[];
  build: (c: Campaign) => GuideBlock;
}

const kindWord = (c: Campaign, d: ConditionDef) => words(c, d.kind === 'buff' ? 'guide.cond.boost' : 'guide.cond.harm');

function itemLine(c: Campaign, it: ItemDef): string {
  const parts: string[] = [];
  if (it.heal) parts.push(words(c, it.revives ? 'guide.item.heal-revive' : 'guide.item.heal', { dice: showDice(it.heal) }));
  if (it.restoreMana) parts.push(words(c, 'guide.item.restore', { dice: showDice(it.restoreMana) }));
  if (it.cleanse) {
    const names = it.cleanse.ids?.map((id) => c.conditions[id]?.name ?? id);
    parts.push(names?.length ? words(c, 'guide.item.cure', { names: joinWords(c, names, 'or') }) : words(c, 'guide.item.cure-any'));
  }
  if (it.condition) parts.push(c.conditions[it.condition.id]?.name ?? it.condition.id);
  return joinWords(c, parts, 'semi');
}

const DIRECTIVES: Record<string, Directive> = {
  /** Every condition: its name, boost or harm, and what it does (its own description). */
  conditions: {
    watch: ['cond'],
    build: (c) => ({
      kind: 'table',
      header: [words(c, 'guide.col.condition'), words(c, 'guide.col.kind'), words(c, 'guide.col.does')],
      rows: Object.values(c.conditions).map((d) => [d.name, kindWord(c, d), d.description]),
    }),
  },
  /** Move cost of each terrain kind for each way of moving (a dash: can't enter). */
  movecost: {
    watch: ['move'],
    build: (c) => {
      const kinds = c.movement.kinds.filter((k) => Object.values(c.movement.cost).some((row) => Number.isFinite(row[k])));
      return {
        kind: 'table',
        header: [words(c, 'guide.col.moves'), ...kinds.map((k) => words(c, `move.kind.${k}`))],
        rows: Object.entries(c.movement.cost).map(([type, row]) => [words(c, `move.type.${type}`), ...kinds.map((k) => show(row[k]))]),
      };
    },
  },
  /** The ground that helps whoever stands on it (land effect, D-046): one row per kind of cover (D-241), never per tile. */
  landeffect: {
    watch: ['rules.cover'],
    build: (c) => {
      const rows: string[][] = [];
      for (const [kind, b] of Object.entries(c.tuning.cover)) {
        const bits: string[] = [];
        if (b.defense) bits.push(words(c, 'guide.land.defense', { n: b.defense }));
        if (b.resilience) bits.push(words(c, 'guide.land.resilience', { n: b.resilience }));
        if (bits.length) rows.push([words(c, `guide.cover.${kind}`), joinWords(c, bits, 'semi')]);
      }
      return { kind: 'table', header: [words(c, 'guide.col.ground'), words(c, 'guide.col.bonus')], rows };
    },
  },
  /** The bag's items that can be used, and what each does. */
  items: {
    watch: ['items'],
    build: (c) => ({
      kind: 'table',
      header: [words(c, 'guide.col.item'), words(c, 'guide.col.does')],
      rows: Object.values(c.items)
        .filter((it) => it.kind !== 'key')
        .map((it) => [it.name, itemLine(c, it)])
        .filter((r) => r[1]),
    }),
  },
};

const directiveOf = (line: string): string | null => (/^@([a-z]+)$/.exec(line.trim())?.[1] ?? null);

/** The data paths a page draws on: its `watch` list, its pending paths, every token in its text, and its data tables' data. */
export function pagePaths(page: GuidePage): string[] {
  const found = new Set([...page.watch, ...page.pending]);
  for (const s of page.screens)
    for (const l of s) {
      for (const p of tokensIn(l)) found.add(p);
      const d = directiveOf(l);
      if (d && DIRECTIVES[d]) for (const p of DIRECTIVES[d].watch) found.add(p);
    }
  return [...found].sort();
}

/** A page's pending paths that the data now has (the check fails on these: re-read the page, then take them out of `pending`). */
export function arrivedPending(page: GuidePage, c: Campaign): string[] {
  const root = guideRoot(c);
  return page.pending.filter((p) => isValue(valueAt(root, p)));
}

/** A page's pending paths still missing from the data. */
export function waitingPending(page: GuidePage, c: Campaign): string[] {
  const root = guideRoot(c);
  return page.pending.filter((p) => !isValue(valueAt(root, p)));
}

/** cyrb53: a small, stable 53-bit hash (the same in Node and the browser). */
function hash(str: string): string {
  let h1 = 0xdeadbeef;
  let h2 = 0x41c6ce57;
  for (let i = 0; i < str.length; i++) {
    const ch = str.charCodeAt(i);
    h1 = Math.imul(h1 ^ ch, 2654435761);
    h2 = Math.imul(h2 ^ ch, 1597334677);
  }
  h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
  h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
  return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(16).padStart(14, '0');
}

/** Stable JSON: object keys sorted, so the order a file lists them in never changes a fingerprint. */
function canon(v: unknown): string {
  if (Array.isArray(v)) return `[${v.map(canon).join(',')}]`;
  if (v && typeof v === 'object') return `{${Object.keys(v).sort().map((k) => `${JSON.stringify(k)}:${canon((v as Record<string, unknown>)[k])}`).join(',')}}`;
  return JSON.stringify(v) ?? 'null';
}

/** The fingerprint of the data one general page draws on. */
export function pageFingerprint(page: GuidePage, c: Campaign): string {
  const root = guideRoot(c);
  return hash(pagePaths(page).map((p) => `${p}=${canon(valueAt(root, p))}`).join('|'));
}

/** What a page cites, for the check's message. */
export const pageWatched = (page: GuidePage): string[] => pagePaths(page);

// ------------------------------------------------------------------------------------------------ general pages

const cells = (line: string): string[] =>
  line
    .trim()
    .replace(/^\|/, '')
    .replace(/\|$/, '')
    .split('|')
    .map((s) => s.trim());
const isRule = (line: string): boolean => /^\|(\s*:?-{3,}:?\s*\|)+\s*$/.test(line.trim());

/** One authored screen as blocks: tokens filled, pending lines left out, tables gathered, data tables built. */
export function screenBlocks(lines: string[], c: Campaign, pending: string[] = []): GuideBlock[] {
  const root = guideRoot(c);
  const out: GuideBlock[] = [];
  let table: Extract<GuideBlock, { kind: 'table' }> | null = null;
  for (const raw of lines) {
    if (pending.length && tokensIn(raw).some((p) => pending.includes(p) && !isValue(valueAt(root, p)))) continue;
    const trimmed = raw.trim();
    if (trimmed.startsWith('|')) {
      if (isRule(trimmed)) {
        if (table && !table.header && table.rows.length === 1) table.header = table.rows.pop() ?? null;
        continue;
      }
      const row = cells(resolveTokens(trimmed, c));
      if (!table) out.push((table = { kind: 'table', header: null, rows: [] }));
      table.rows.push(row);
      continue;
    }
    table = null;
    const d = directiveOf(trimmed);
    if (d) {
      const dir = DIRECTIVES[d];
      if (!dir) throw new Error(`guide: no data table "@${d}" (tables: ${Object.keys(DIRECTIVES).map((k) => `@${k}`).join(', ')})`);
      out.push(dir.build(c));
    } else if (!trimmed) out.push({ kind: 'gap' });
    else if (trimmed.startsWith('## ')) out.push({ kind: 'heading', text: resolveTokens(trimmed.slice(3), c) });
    else if (trimmed.startsWith('- ')) out.push({ kind: 'bullet', text: resolveTokens(trimmed.slice(2), c) });
    else out.push({ kind: 'text', text: resolveTokens(trimmed, c) });
  }
  // A heading with nothing under it (its lines all wait on pending data) is left out too.
  return out.filter((b, i) => b.kind !== 'heading' || (out[i + 1] !== undefined && out[i + 1].kind !== 'heading' && out[i + 1].kind !== 'gap'));
}

export function generalSections(c: Campaign): GuideSection[] {
  const g = c.guide;
  if (!g) return [];
  return g.general.map((p) => ({
    id: p.id,
    title: p.title,
    kind: 'general' as const,
    screens: p.screens.map((s) => ({ blocks: screenBlocks(s, c, p.pending) })).filter((s) => s.blocks.length),
  }));
}

// ------------------------------------------------------------------------------------------------ hero pages

/** One section per hero Sombra's guide covers; each opens that hero's status page. */
export function heroSections(c: Campaign): GuideSection[] {
  return guideHeroIds(c).map((id) => ({ id, title: c.heroes[id].name, kind: 'hero' as const, screens: [], hero: id }));
}

/** Every hero page's missing role line (guide.json `roles`): the check fails on these, since a status page shows one. */
export const missingRoles = (c: Campaign): string[] => guideHeroIds(c).filter((id) => !heroStatus(c, id).role);

/** The fingerprint of everything the hero pages draw on (heroes, abilities, conditions, zones, the guide's trait and role lines). */
export function heroFingerprint(c: Campaign): string {
  const heroes = Object.values(c.heroes).filter((h) => !h.guest);
  const ids = new Set(heroes.flatMap((h) => h.learnset.map((l) => l.abilityId)));
  return hash(canon({ heroes, abilities: [...ids].map((id) => c.abilities[id]), conditions: c.conditions, zones: c.zones, traits: c.guide?.traits ?? {}, roles: c.guide?.roles ?? {} }));
}
