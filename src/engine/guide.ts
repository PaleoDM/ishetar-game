/**
 * THE COMBAT GUIDE (D-144, D-145, D-147), pure and tested. Two halves:
 *
 *  - GENERAL pages (Hrothgar's Guide): hand-written structure and voice in `content/<campaign>/guide.json`, with every number and rule
 *    value a `{data.path}` token resolved against the campaign's own data at render time (`guideRoot`). Nothing is typed by hand.
 *  - HERO pages (Sombra's Guide): generated entirely from the heroes' data: role, pool, traits in plain words, and every ability
 *    in the learnset with its learn level, cost, reach, area, dice and effects. A learnset change needs no guide code change.
 *
 * A general page records a fingerprint of the data it draws on (`stamp`); `scripts/guide-check.mjs` (a verify step) fails when the
 * data moved since the page was last reviewed, and `npm run guide:stamp -- <page>` re-stamps it. The same text is exported to
 * planning/story/combat-guide-draft.md for the user's review (`npm run guide:draft`; the first draft is archived in ../Archive/planning-history-2026-11-29/story/).
 */
import type { AbilityDef, Campaign, ConditionDef, HeroDef } from '../campaign';
import type { GuidePage } from '../campaign/schema';
import { formatDice } from '../rules/dice';
import { abilityShape, costText, traitText } from './loadoutText';

export interface GuideScreen {
  lines: string[];
}
export interface GuideSection {
  id: string;
  title: string;
  screens: GuideScreen[];
}

/** The data a token path starts from. */
export function guideRoot(c: Campaign): Record<string, unknown> {
  return { rules: c.tuning, move: c.movement, terrain: c.terrain, cond: c.conditions, items: c.items, heroes: c.heroes, abilities: c.abilities, manifest: c.manifest };
}

const TOKEN = /\{([a-z][A-Za-z0-9_.-]*)\}/g;

/** One value at a dotted path (numeric segments index arrays), or undefined. */
export function valueAt(root: unknown, path: string): unknown {
  let v: unknown = root;
  for (const seg of path.split('.')) {
    if (v === null || typeof v !== 'object') return undefined;
    v = (v as Record<string, unknown>)[seg];
  }
  return v;
}

const isDice = (v: unknown): v is { fixed: number; count: number; sides: number } =>
  !!v && typeof v === 'object' && 'fixed' in v && 'count' in v && 'sides' in v;

function show(v: unknown): string {
  if (isDice(v)) return formatDice(v);
  if (Array.isArray(v)) return v.map(show).join(', ');
  return String(v);
}

/** Fill every `{path}` token. An unresolved token throws, so a stale path can never reach the player. */
export function resolveTokens(text: string, c: Campaign): string {
  const root = guideRoot(c);
  return text.replace(TOKEN, (_m, path: string) => {
    const v = valueAt(root, path);
    if (v === undefined || (typeof v === 'object' && v !== null && !isDice(v) && !Array.isArray(v))) throw new Error(`guide: "{${path}}" is not a value in the campaign data`);
    return show(v);
  });
}

/** The data paths a page draws on: its `watch` list and every token in its text. */
export function pagePaths(page: GuidePage): string[] {
  const found = new Set(page.watch);
  for (const s of page.screens) for (const l of s) for (const m of l.matchAll(TOKEN)) found.add(m[1]);
  return [...found].sort();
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

/** What changed under a page: the paths whose values differ from a baseline (for the verify message). Without a baseline, the page's paths. */
export const pageWatched = (page: GuidePage): string[] => pagePaths(page);

// ------------------------------------------------------------------------------------------------ general pages

const cap = (s: string): string => s.charAt(0).toUpperCase() + s.slice(1);

/** The conditions as screens: two to a screen, name and kind first. */
function conditionScreens(c: Campaign): GuideScreen[] {
  const list = Object.values(c.conditions);
  const out: GuideScreen[] = [];
  for (let i = 0; i < list.length; i += 2) out.push({ lines: list.slice(i, i + 2).flatMap((d: ConditionDef) => [`${d.name} (${d.kind === 'buff' ? 'boost' : 'harm'}, ${d.strength})`, d.description, '']).slice(0, -1) });
  return out;
}

export function generalSections(c: Campaign): GuideSection[] {
  const g = c.guide;
  if (!g) return [];
  return g.general.map((p) => {
    const screens: GuideScreen[] = p.screens.map((s) => ({ lines: s.map((l) => resolveTokens(l, c)) }));
    if (p.id === 'conditions') screens.push(...conditionScreens(c));
    return { id: p.id, title: p.title, screens };
  });
}

// ------------------------------------------------------------------------------------------------ abilities

const ROLL: Record<AbilityDef['roll'], string> = {
  attack: 'Attack roll against Defense',
  save: "The target saves against the caster's Magic",
  'attack-then-save': 'An attack roll; on a hit the target also saves',
  none: 'No roll: it always works',
};
const AIM: Record<AbilityDef['target'], string> = {
  self: 'on yourself',
  enemy: 'at an enemy',
  ally: 'at an ally',
  unit: 'at any unit',
  ground: 'at any tile in range',
  direction: 'in a direction',
};

const turnsText = (n: number) => `${n} turn${n === 1 ? '' : 's'}`;

/** The effects of an ability as plain lines (damage, healing, conditions, zones), from its data. */
export function abilityEffects(a: AbilityDef, c: Campaign): string[] {
  const out: string[] = [];
  if (a.damage) {
    out.push(`Damage ${formatDice(a.damage)}`);
    if (a.damageByLevel && a.damageByLevel.length > 1) out.push(`grows: ${a.damageByLevel.map((s) => `${formatDice(s.damage)} at Lv${s.level}`).join(', ')}`);
  }
  if (a.heal) out.push(`Heals ${formatDice(a.heal)} HP`);
  if (a.restore) out.push(`Restores ${formatDice(a.restore)} pool`);
  if (a.cleanse) out.push(`Removes ${a.cleanse.count === 'all' ? 'every' : a.cleanse.count} condition${a.cleanse.count === 1 ? '' : 's'}`);
  if (a.condition) {
    const d = c.conditions[a.condition.id];
    const saved = a.roll === 'save' || a.roll === 'attack-then-save' ? ' (a passed save shortens it)' : '';
    out.push(`${d?.name ?? a.condition.id} for ${turnsText(a.condition.turns)}${saved}`);
  }
  if (a.zone) {
    const z = c.zones[a.zone.id];
    out.push(`${z?.name ?? a.zone.id} for ${turnsText(a.zone.turns)}`);
  }
  if (a.reveals) out.push('Reveals hidden enemies');
  if (a.gates?.notMoved) out.push("Only if the user hasn't moved");
  if (a.gates?.userHas?.length) out.push(`Needs: ${a.gates.userHas.map((id) => c.conditions[id]?.name ?? id).join(', ')}`);
  if (a.afterUse.userGains.length) out.push(`Afterwards the user is ${a.afterUse.userGains.map((r) => `${c.conditions[r.id]?.name ?? r.id} ${turnsText(r.turns)}`).join(', ')}`);
  return out;
}

/** A hero's pool name for costs ("Mana", "Ki"). */
const poolOf = (h: HeroDef | undefined): string => h?.poolName || 'MP';

/**
 * The battle's one-line read-out for an ability under the cursor: range, then the effect, from the same data as the hero pages.
 * "Range 4, single target. 3+1d4 damage." Kept short; the text box wraps it if it must.
 */
export function abilityInfoLine(a: AbilityDef, c: Campaign): string {
  const bits: string[] = [];
  const reach = a.target === 'self' || a.range <= 0 ? 'Self' : `Range ${a.range}`;
  bits.push(`${reach}, ${a.shape === 'self' ? 'around self' : a.shape === 'single' ? 'one target' : a.shape}`);
  const eff = abilityEffects(a, c).filter((l) => !l.startsWith('grows'));
  if (eff.length) bits.push(eff.slice(0, 2).map((l) => l.replace(/^Damage (.+)$/, '$1 damage').replace(/^Heals (.+) HP$/, 'heals $1')).join(', '));
  return `${bits[0]}. ${cap(bits[1] ?? '')}`.trim();
}

// ------------------------------------------------------------------------------------------------ hero pages

function traitLine(h: HeroDef, c: Campaign, i: number): string {
  const t = h.traits[i];
  const tpl = c.guide?.traits[t.kind];
  if (!tpl) return traitText(t);
  const n = 'actions' in t ? t.actions : 'slots' in t ? t.slots : 'amount' in t ? t.amount : 'min' in t ? t.min : '';
  return tpl.split('{hero}').join(h.name).split('{n}').join(String(n)).split('{n+1}').join(String(typeof n === 'number' ? n + 1 : n));
}

export function heroSections(c: Campaign): GuideSection[] {
  const out: GuideSection[] = [];
  // In the party's order (the manifest's start party), then any other hero.
  const order = c.manifest.start.party.map((p) => p.hero);
  const heroes = Object.values(c.heroes).filter((x) => !x.guest).sort((a, b) => (order.indexOf(a.id) + 99) % 99 - (order.indexOf(b.id) + 99) % 99);
  for (const h of heroes) {
    const pool = poolOf(h);
    const screens: GuideScreen[] = [];
    const lv1 = h.growth[0];
    const head = [`${h.name}, ${h.className}`, h.description, `Pool: ${h.poolName || 'none'}. Moves as: ${h.moveType}.`];
    if (lv1) head.push(`At level 1: HP ${lv1.maxHp}, Attack ${lv1.attack}, Defense ${lv1.defense}, Magic ${lv1.magic}, Resilience ${lv1.resilience}, Speed ${lv1.speed}.`);
    screens.push({ lines: head });
    if (h.traits.length) screens.push({ lines: ['Special rules', ...h.traits.map((_, i) => traitLine(h, c, i))] });
    for (const ls of h.learnset) {
      const a = c.abilities[ls.abilityId];
      if (!a) continue;
      screens.push({
        lines: [
          `Lv${ls.level}  ${a.name}`,
          `${costText(a, pool)}. ${abilityShape(a)}, ${AIM[a.target]}.`,
          ROLL[a.roll] + '.',
          ...abilityEffects(a, c).map((l) => `${l}.`),
          a.description,
        ],
      });
    }
    out.push({ id: h.id, title: h.name, screens });
  }
  return out;
}

/** The fingerprint of everything the hero pages draw on (heroes, abilities, conditions, zones, the guide's trait lines). */
export function heroFingerprint(c: Campaign): string {
  const heroes = Object.values(c.heroes).filter((h) => !h.guest);
  const ids = new Set(heroes.flatMap((h) => h.learnset.map((l) => l.abilityId)));
  return hash(canon({ heroes, abilities: [...ids].map((id) => c.abilities[id]), conditions: c.conditions, zones: c.zones, traits: c.guide?.traits ?? {} }));
}

// ------------------------------------------------------------------------------------------------ the draft export

/** The whole guide as a review draft, in Markdown: Hrothgar's general pages, Sombra's hero pages and Sombra's relearn line. */
export function guideDraft(c: Campaign): string {
  const out: string[] = ['# The Combat Guide: draft for your review', ''];
  out.push('Every number below is read from the game data when the page is shown, so it can never go stale; a page you have approved is stamped, and the build fails if the data under it changes.', '');
  const sec = (s: GuideSection) => {
    out.push(`### ${s.title}`, '');
    s.screens.forEach((sc, i) => {
      out.push(`**Screen ${i + 1}**`, '');
      for (const l of sc.lines) out.push(l ? `- ${l}` : '');
      out.push('');
    });
  };
  out.push("## Hrothgar's pages (the general guide)", '');
  generalSections(c).forEach(sec);
  out.push("## Sombra's pages (the heroes)", '');
  heroSections(c).forEach(sec);
  out.push("## Sombra: what Relearn does", '', `Her two lines before the menu (town.sombra.1 and town.sombra.2 in the pre-battle script) cover it: "${typeof c.text?.['town.sombra.1'] === 'string' ? c.text['town.sombra.1'] : ''}" "${typeof c.text?.['town.sombra.2'] === 'string' ? c.text['town.sombra.2'] : ''}"`, '');
  out.push('## The battle line (what the text box shows when the cursor rests on an ability)', '', 'One line from the ability data: its range and shape, then its effect. For example:', '');
  for (const id of ['strike', 'healing-hands', 'sleep']) {
    const a = c.abilities[id];
    if (a) out.push(`- ${a.name}: ${abilityInfoLine(a, c)}`);
  }
  out.push('');
  return out.join('\n');
}
