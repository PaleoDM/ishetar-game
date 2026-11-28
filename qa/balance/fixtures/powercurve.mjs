// NOT GAME CONTENT. Measurement-only fixture for the power-curve report (see README.md in this folder).
// buildFixture(files) returns campaign files = a copy of the slice files, overlaid with content/ishetar's real rules base AND its
// five heroes, abilities, conditions and zones (Q-5), plus generic tier monsters from power-curve.md 10 and 30 encounters
// (3 tiers x levels 1 to 10). The heroes are the real data; only the monsters and the encounters are generated.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { S, m, healAvg, spellAvg, toDice } from '../budget.mjs';

export { toDice };
const T = JSON.parse(readFileSync(fileURLToPath(new URL('./powercurve-tables.json', import.meta.url)), 'utf8'));

const ab = (id, name, o) => ({ id: `pc-${id}`, name, verb: 'damage', shape: 'single', range: 1, cost: 0, roll: 'attack', target: 'enemy', friendlyFire: 'enemies', fx: 'bolt', description: 'Power-curve fixture ability (NOT GAME CONTENT).', ...o });
const rider = (id, turns) => ({ id, turns });

// ---- hero loadouts: hand-picked priority lists, not player choices -----------------------------------------------------
/** Hand-picked priority per hero: slot 1, then the first three learned and not superseded (D-047 upgrades). */
const PRIORITY = {
  vicas: ['mending-touch', 'healing-hands', 'open-palm', 'dragon-breath', 'stunning-strike', 'flurry-of-blows', 'wing-grapple', 'patient-defense', 'poison'],
  azrael: ['phantom-blades', 'psychic-volley', 'deathblow', 'cunning-strike', 'expose-weakness', 'hamstring', 'hide'],
  lyra: ['mass-healing-word', 'prayer-of-healing', 'cure-wounds', 'spirit-guardians', 'healing-word', 'bless', 'revealing-light', 'lesser-restoration'],
  thump: ['lightning-bolt', 'call-lightning', 'moonbeam', 'sleep', 'entangle', 'grasping-vine', 'barkskin'],
  rooker: ['fireball', 'cone-of-cold', 'shatter', 'hold-person', 'hideous-laughter', 'magic-missile', 'hex'],
};
const SUPERSEDED = { 'healing-hands': 'mending-touch', 'flurry-of-blows': 'open-palm', 'cure-wounds': 'prayer-of-healing', 'healing-word': 'prayer-of-healing', 'prayer-of-healing': 'mass-healing-word', 'hideous-laughter': 'hold-person' };
const SLOT1 = { vicas: 'strike', azrael: 'psychic-blade', lyra: 'sacred-flame', thump: 'thorn-whip', rooker: 'eldritch-blast' };

/** The real hero data's learnset (content/ishetar/heroes/<id>.json): the party is built in the main thread, the battles in workers. */
const learnsetOf = (heroId) => JSON.parse(readFileSync(fileURLToPath(new URL(`../../../content/ishetar/heroes/${heroId}.json`, import.meta.url)), 'utf8')).learnset;
export function loadout(heroId, level) {
  const learned = new Set(learnsetOf(heroId).filter((e) => e.level <= level).map((e) => e.ability));
  const live = PRIORITY[heroId].filter((id) => learned.has(id) && !(SUPERSEDED[id] && learned.has(SUPERSEDED[id])));
  return [SLOT1[heroId], ...live.slice(0, 3)];
}

// ---- monsters (power-curve 10.1) -----------------------------------------------------------------------------
const ROLE_ABILITIES = (role, L) => {
  const M = T.monsterStd_2_3;
  // A boss with extra turns (D-083) deals less per action: its damage per round is the guide's, spread over more actions.
  const perAction = role === 'boss' ? (T.bossActionFactor ?? 1) : 1;
  const hit = M.hitPerScale * S(L) * T.roles_10_1[role].dmg * perAction;
  const price = T.monsterSpellPrice_10_1 * perAction;
  const melee = ab(`m-${role}-${L}-hit`, 'Strike', { damage: toDice(hit), fx: 'slash' });
  const bolt = (cost) => ab(`m-${role}-${L}-bolt`, 'Bolt', { range: 3, cost, roll: 'save', damage: toDice(spellAvg(L, cost) * price, true) });
  switch (role) {
    case 'hunter': return { abilities: [ab(`m-${role}-${L}-shot`, 'Shot', { range: 3, damage: toDice(hit * T.rangeTax_4_1[3] / T.roles_10_1.hunter.dmg * 0.85 * 1.0) }), bolt(2)], mana: 9 };
    case 'caster': return { abilities: [melee, bolt(2), ab(`m-${role}-${L}-burst`, 'Burst', { shape: 'cross', range: 3, cost: 4, roll: 'save', target: 'ground', damage: toDice(spellAvg(L, 4, 'cross') * price, true), friendlyFire: 'enemies', fx: 'burst' })], mana: 18 };
    case 'support': return { abilities: [melee, ab(`m-${role}-${L}-heal`, 'Mend', { verb: 'heal', range: 3, cost: 2, roll: 'none', target: 'ally', heal: toDice(healAvg(L, 2) * price, true), friendlyFire: 'allies', fx: 'none' }), ab(`m-${role}-${L}-ward`, 'Ward', { verb: 'buff', range: 3, cost: 2, roll: 'none', target: 'ally', condition: rider('guarded', 2), friendlyFire: 'allies', fx: 'none' })], mana: 10 };
    case 'boss': return { abilities: [melee, ab(`m-${role}-${L}-cone`, 'Roar', { shape: 'cone', range: 3, cost: 4, roll: 'save', target: 'direction', damage: toDice(spellAvg(L, 4, 'cone') * price, true), fx: 'burst' }), ab(`m-${role}-${L}-nova`, 'Nova', { shape: 'self', range: 0, cost: 5, roll: 'save', target: 'self', damage: toDice(spellAvg(L, 5, 'self') * price, true), fx: 'burst' })], mana: 20 };
    default: return { abilities: [melee], mana: 0 };
  }
};

function monsterFile(role, L) {
  const M = T.monsterStd_2_3, r = T.roles_10_1[role];
  const { abilities, mana } = ROLE_ABILITIES(role, L);
  return {
    monster: {
      id: `pc-${role}-${L}`, name: `${role[0].toUpperCase()}${role.slice(1)} L${L}`, level: L, profile: r.profile, tier: r.tier, moveType: r.move, art: 'gloomling',
      stats: { maxHp: Math.round(M.hp[L - 1] * r.hp), maxMana: mana, attack: M.attack[L - 1] + r.attack, defense: M.defense[L - 1] + r.defense, magic: M.magic[L - 1] + r.magic, resilience: M.resilience[L - 1] + r.resilience, speed: M.baseSpeed + r.speed },
      abilities: abilities.map((a) => a.id),
      ...(role === 'boss' ? { boss: true, traits: [{ kind: 'extra-turn', slots: T.bossExtraTurns ?? 1 }] } : {}),
      description: 'Power-curve fixture monster (NOT GAME CONTENT).',
    },
    abilities,
  };
}

// ---- encounters ------------------------------------------------------------------------------------------------
function mapRows() {
  let seed = 20261127;
  const next = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
  return Array.from({ length: 12 }, () => Array.from({ length: 16 }, (_, x) => {
    if (x < 3 || x > 12) return '.';
    const r = next();
    return r < 0.1 ? 'f' : r < 0.2 ? 'r' : r < 0.26 ? ',' : '.';
  }).join(''));
}
const HERO_STARTS = [{ x: 1, y: 3 }, { x: 1, y: 5 }, { x: 1, y: 7 }, { x: 2, y: 4 }, { x: 2, y: 6 }];
const FOE_STARTS = [{ x: 13, y: 5 }, { x: 13, y: 7 }, { x: 13, y: 3 }, { x: 14, y: 4 }, { x: 14, y: 6 }, { x: 14, y: 8 }, { x: 14, y: 2 }];

export const FIXTURE_HEROES = Object.keys(T.heroes_heroes_md);
export const heroProfile = (id) => T.heroes_heroes_md[id].profile;
export const encounterId = (tier, L) => `pc-${tier}-L${L}`;
export const TIERS = Object.keys(T.tiers_10_2);

/** The campaign content the fixture borrows from a campaign folder: its rules base and its five heroes (power-curve + heroes.md). */
export const BORROWED = ['rules.json', 'movement.json', 'terrain.json', 'conditions.json', 'zones.json', 'abilities.json'];

/**
 * Campaign files: `files` (the slice's, with the borrowed campaign's rules base already overlaid, see lib/worker.mjs), plus the real
 * heroes and abilities from `own` (the borrowed campaign's folder), plus the generated monsters and encounters. `catalog` is the art
 * catalog the result compiles against: art ids it lacks are mapped to ones it has (the fixture is never drawn).
 */
export function buildFixture(files, own, catalog) {
  const out = { ...files };
  const has = (table, id) => Object.prototype.hasOwnProperty.call(catalog[table] ?? {}, id);
  // The slice's own test abilities ride along (monsters use some), but one whose rider is a slice-only test condition (the building-block
  // tests: temporary HP, passing through enemies) is left out: the fixture runs on the real campaign's conditions.
  const known = new Set(own['conditions.json'].map((c) => c.id));
  const usable = (a) => [a.condition, ...(a.afterUse?.userGains ?? [])].every((r) => !r || known.has(r.id));
  out['abilities.json'] = [...out['abilities.json'].filter(usable), ...own['abilities.json'].map((a) => (a.fx === 'none' || has('fx', a.fx) ? a : { ...a, fx: 'bolt' }))];
  out['conditions.json'] = own['conditions.json'].map((c) => (has('icons', c.icon) ? c : { ...c, icon: c.kind === 'buff' ? 'blessed' : 'exposed' }));
  // The borrowed terrain may use tiles the slice's tileset lacks (Ishetar's cobbles, walls, roofs): stand in a slice tile of the same kind.
  const STAND_IN = { open: 'grass', rough: 'forest', water: 'water0', blocked: 'rock' };
  const stand = (t) => STAND_IN[t.kind] ?? 'grass';
  out['terrain.json'] = own['terrain.json'].map((t) => {
    const tile = has('tiles', t.tile) ? t.tile : stand(t);
    const animate = t.animate?.map((a) => (has('tiles', a) ? a : tile)); // an animation names tiles too (the shallows)
    return { ...t, tile, ...(animate ? { animate } : {}) };
  });
  out['zones.json'] = own['zones.json'].map((z) => (has('overlays', z.overlay) ? z : { ...z, overlay: 'thorns' }));
  for (const id of FIXTURE_HEROES) {
    const h = own[`heroes/${id}.json`];
    out[`heroes/${id}.json`] = { ...h, art: 'wren' };
  }
  const monsters = [...out['monsters.json']];
  const abilities = [...out['abilities.json']];
  const rows = mapRows();
  for (let L = 1; L <= 10; L++) for (const role of Object.keys(T.roles_10_1)) { const mf = monsterFile(role, L); monsters.push(mf.monster); abilities.push(...mf.abilities); }
  out['abilities.json'] = abilities;
  out['monsters.json'] = monsters;
  for (const tier of TIERS) for (let L = 1; L <= 10; L++) {
    out[`encounters/${encounterId(tier, L)}.json`] = {
      id: encounterId(tier, L), name: `Fixture ${tier} L${L}`, backdrop: 'field', rows, heroStarts: HERO_STARTS,
      enemies: T.tiers_10_2[tier].map((role, i) => ({ monster: `pc-${role}-${L}`, x: FOE_STARTS[i].x, y: FOE_STARTS[i].y, awake: true })),
    };
  }
  return out;
}

/** The party of five at level L with hand-picked loadouts. */
export const fixtureParty = (L, heroes = FIXTURE_HEROES) => heroes.map((id) => ({ hero: id, level: L, equipped: loadout(id, L) }));
