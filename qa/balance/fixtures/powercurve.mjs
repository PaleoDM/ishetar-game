// NOT GAME CONTENT. Measurement-only fixture for the power-curve report (see README.md in this folder).
// buildFixture(sliceFiles) returns campaign files = a copy of the slice files plus the five heroes from
// heroes.md, generic tier monsters from power-curve.md 10, and 30 encounters (3 tiers x levels 1 to 10).
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const T = JSON.parse(readFileSync(fileURLToPath(new URL('./powercurve-tables.json', import.meta.url)), 'utf8'));
const S = (L) => T.scale_2_1[L - 1];
const m = (c) => T.costCurve_4_3[c];
const f1 = (x) => Math.round(x * 10) / 10;

/** An average -> "fixed+NdS" (spell-style damage keeps most of its average in the fixed part, 4.2). */
export function toDice(avg, spell = false) {
  avg = Math.max(1, avg);
  const sides = avg >= 18 ? 8 : avg >= 6 ? 6 : 4;
  const mean = (sides + 1) / 2;
  let count = Math.max(1, Math.round((avg * (spell ? 0.35 : 0.45)) / mean));
  let fixed = Math.round(avg - count * mean);
  if (fixed < 0) { fixed = 0; count = Math.max(1, Math.round(avg / mean)); }
  return fixed ? `${fixed}+${count}d${sides}` : `${count}d${sides}`;
}

const area = (shape) => T.areaFactor_4_4[shape] ?? 1;
/** Attack-roll ability: average on a hit at learn level L (4.3 table; range tax 4.1; area 4.4). */
const atkAvg = (L, cost, shape = 'single', range = 1, ff = 1) => 4.5 * S(L) * m(cost) * (T.rangeTax_4_1[range] ?? 1) * area(shape) * ff;
/** Spell: average on a failed save. */
const spellAvg = (L, cost, shape = 'single', ff = 1) => (4.5 * S(L) * m(cost) * area(shape) * ff) / T.attackOverSpell;
/** Heal: m(c) x 0.71 x the ladder base (6.1), then the area factor. */
const healAvg = (L, cost, shape = 'single') => 4.5 * S(L) * T.ladderStrike * m(cost) * area(shape);

const ab = (id, name, o) => ({ id: `pc-${id}`, name, verb: 'damage', shape: 'single', range: 1, cost: 0, roll: 'attack', target: 'enemy', friendlyFire: 'enemies', fx: 'bolt', description: 'Power-curve fixture ability (NOT GAME CONTENT).', ...o });
const rider = (id, turns) => ({ id, turns });

// ---- hero abilities: learn level L fixes the numbers (D-047), except slot 1 which climbs the ladder ----------
function ladder(mod, spell) {
  return T.ladderAvg_4_1.map((avg, i) => ({ level: i + 1, damage: toDice(avg * mod, spell) })).filter((e, i, a) => i === 0 || e.damage !== a[i - 1].damage);
}
const poisonByLevel = [{ level: 1, magnitude: 2 }, { level: 5, magnitude: 3 }, { level: 9, magnitude: 4 }];
const abilityRows = [
  // Vicas (Ki)
  ['vicas', 1, ab('strike', 'Strike', { damage: toDice(4.5 * 1.15), damageByLevel: ladder(1.15) })],
  ['vicas', 1, ab('healing-hands', 'Healing Hands', { verb: 'heal', cost: 1, roll: 'none', target: 'ally', heal: toDice(healAvg(1, 1), true), friendlyFire: 'allies', fx: 'none' })],
  ['vicas', 1, ab('flurry-of-blows', 'Flurry of Blows', { cost: 2, damage: toDice(atkAvg(1, 2)), fx: 'slash' })],
  ['vicas', 2, ab('patient-defense', 'Patient Defense', { verb: 'buff', range: 0, cost: 1, roll: 'none', target: 'self', condition: rider('guarded', 2), friendlyFire: 'allies', fx: 'none' })],
  ['vicas', 3, ab('stunning-strike', 'Stunning Strike', { cost: 3, damage: toDice(atkAvg(3, 3) * 0.75), condition: rider('slowed', 2), fx: 'slash' })],
  ['vicas', 4, ab('wing-grapple', 'Wing Grapple', { cost: 3, damage: toDice(atkAvg(4, 3) * 0.75), condition: rider('rooted', 1), fx: 'slash' })],
  ['vicas', 5, ab('dragon-breath', 'Dragon Breath', { shape: 'cone', range: 3, cost: 4, roll: 'save', target: 'direction', damage: toDice(spellAvg(5, 4, 'cone', 1.2), true), friendlyFire: 'all', fx: 'burst' })],
  ['vicas', 7, ab('poison', 'Poison', { verb: 'debuff', range: 2, cost: 2, roll: 'save', condition: { id: 'poisoned', turns: 3, magnitudeByLevel: poisonByLevel } })],
  ['vicas', 8, ab('mending-touch', 'Mending Touch', { verb: 'heal', cost: 3, roll: 'none', target: 'ally', heal: toDice(healAvg(8, 3), true), friendlyFire: 'allies', fx: 'none' })],
  ['vicas', 10, ab('open-palm', 'Open Palm', { cost: 6, damage: toDice(atkAvg(10, 6)), condition: rider('exposed', 2), fx: 'slash' })],
  // Azrael (free abilities: about one Strike each, gated ones more, 4.6)
  ['azrael', 1, ab('psychic-blade', 'Psychic Blade', { range: 2, damage: toDice(4.5 * 0.88), damageByLevel: ladder(0.88), fx: 'slash' })],
  ['azrael', 1, ab('hide', 'Hide', { verb: 'buff', range: 0, roll: 'none', target: 'self', condition: rider('hidden', 3), friendlyFire: 'allies', fx: 'none' })],
  ['azrael', 1, ab('expose-weakness', 'Expose Weakness', { verb: 'debuff', range: 2, roll: 'none', condition: rider('exposed', 2) })],
  ['azrael', 2, ab('cunning-strike', 'Cunning Strike', { damage: toDice(atkAvg(2, 0) * 0.75), condition: rider('slowed', 2), fx: 'slash' })],
  ['azrael', 4, ab('psychic-volley', 'Psychic Volley', { shape: 'line', range: 4, target: 'direction', damage: toDice(atkAvg(4, 0, 'line', 1) * 1.25), gates: { notMoved: true } })],
  ['azrael', 5, ab('hamstring', 'Hamstring', { verb: 'debuff', range: 1, roll: 'attack', condition: rider('slowed', 2) })],
  ['azrael', 8, ab('deathblow', 'Deathblow', { damage: toDice(atkAvg(8, 0) * 2), gates: { notMoved: true, userHas: ['hidden'] }, afterUse: { userGains: [rider('exposed', 1)], userLoses: ['hidden'] }, fx: 'slash' })],
  ['azrael', 10, ab('phantom-blades', 'Phantom Blades', { shape: 'cross', range: 3, target: 'ground', damage: toDice(atkAvg(10, 0, 'cross', 3) * 1.25), gates: { notMoved: true }, friendlyFire: 'all', fx: 'burst' })],
  // Lyra (Mana)
  ['lyra', 1, ab('sacred-flame', 'Sacred Flame', { range: 3, roll: 'save', damage: toDice(4.5 * 0.83, true), damageByLevel: ladder(0.83, true) })],
  ['lyra', 1, ab('cure-wounds', 'Cure Wounds', { verb: 'heal', range: 3, cost: 2, roll: 'none', target: 'ally', heal: toDice(healAvg(1, 2), true), friendlyFire: 'allies', fx: 'none' })],
  ['lyra', 1, ab('healing-word', 'Healing Word', { verb: 'heal', range: 4, cost: 1, roll: 'none', target: 'ally', heal: toDice(healAvg(1, 1), true), friendlyFire: 'allies', fx: 'none' })],
  ['lyra', 2, ab('bless', 'Bless', { verb: 'buff', shape: 'cross', range: 3, cost: 3, roll: 'none', target: 'ally', condition: rider('blessed', 2), friendlyFire: 'allies', fx: 'none' })],
  ['lyra', 3, ab('spirit-guardians', 'Spirit Guardians', { shape: 'self', range: 0, cost: 4, roll: 'save', target: 'self', damage: toDice(spellAvg(3, 4, 'self', 0.9), true), fx: 'burst' })],
  ['lyra', 4, ab('lesser-restoration', 'Lesser Restoration', { verb: 'restore', range: 3, cost: 2, roll: 'none', target: 'ally', cleanse: { count: 1 }, friendlyFire: 'allies', fx: 'none' })],
  ['lyra', 5, ab('revealing-light', 'Revealing Light', { verb: 'debuff', shape: 'cross', range: 3, cost: 3, roll: 'save', target: 'ground', condition: rider('exposed', 2), fx: 'burst' })],
  ['lyra', 6, ab('prayer-of-healing', 'Prayer of Healing', { verb: 'heal', shape: 'square', range: 3, cost: 5, roll: 'none', target: 'ground', heal: toDice(healAvg(6, 5, 'square'), true), friendlyFire: 'allies', fx: 'none' })],
  ['lyra', 10, ab('mass-healing-word', 'Mass Healing Word', { verb: 'heal', shape: 'diamond', range: 4, cost: 6, roll: 'none', target: 'ground', heal: toDice(healAvg(10, 6, 'diamond'), true), friendlyFire: 'allies', fx: 'none' })],
  // Thump (Mana)
  ['thump', 1, ab('thorn-whip', 'Thorn Whip', { range: 2, damage: toDice(4.5 * 0.9), damageByLevel: ladder(0.9), fx: 'slash' })],
  ['thump', 1, ab('barkskin', 'Barkskin', { verb: 'buff', range: 2, cost: 2, roll: 'none', target: 'ally', condition: rider('guarded', 2), friendlyFire: 'allies', fx: 'none' })],
  ['thump', 1, ab('sleep', 'Sleep', { verb: 'debuff', shape: 'square', range: 3, cost: 4, roll: 'save', target: 'ground', condition: rider('asleep', 1), fx: 'burst' })],
  ['thump', 3, ab('entangle', 'Entangle', { verb: 'debuff', shape: 'cross', range: 3, cost: 3, roll: 'save', target: 'ground', condition: rider('rooted', 1), fx: 'burst' })],
  ['thump', 4, ab('moonbeam', 'Moonbeam', { shape: 'cross', range: 3, cost: 3, roll: 'save', target: 'ground', damage: toDice(spellAvg(4, 3, 'cross'), true), fx: 'burst' })],
  ['thump', 5, ab('call-lightning', 'Call Lightning', { shape: 'square', range: 3, cost: 5, roll: 'save', target: 'ground', damage: toDice(spellAvg(5, 5, 'square'), true), fx: 'burst' })],
  ['thump', 7, ab('grasping-vine', 'Grasping Vine', { range: 4, cost: 4, roll: 'save', damage: toDice(spellAvg(7, 4) * 0.6, true), condition: rider('rooted', 1), fx: 'bolt' })],
  ['thump', 10, ab('lightning-bolt', 'Lightning Bolt', { shape: 'line', range: 5, cost: 6, roll: 'save', target: 'direction', damage: toDice(spellAvg(10, 6, 'line', 1.2), true), friendlyFire: 'all', fx: 'burst' })],
  // Rooker (Mana)
  ['rooker', 1, ab('eldritch-blast', 'Eldritch Blast', { range: 3, damage: toDice(4.5 * 0.78), damageByLevel: ladder(0.78) })],
  ['rooker', 1, ab('magic-missile', 'Magic Missile', { range: 4, cost: 2, roll: 'none', damage: toDice(spellAvg(1, 2) * 1.0, true) })],
  ['rooker', 1, ab('hideous-laughter', 'Hideous Laughter', { verb: 'debuff', range: 3, cost: 4, roll: 'save', condition: rider('held', 1) })],
  ['rooker', 3, ab('shatter', 'Shatter', { shape: 'square', range: 3, cost: 5, roll: 'save', target: 'ground', damage: toDice(spellAvg(3, 5, 'square'), true), fx: 'burst' })],
  ['rooker', 5, ab('hex', 'Hex', { verb: 'debuff', range: 3, cost: 2, roll: 'save', condition: rider('frail', 3) })],
  ['rooker', 7, ab('fireball', 'Fireball', { shape: 'diamond', range: 4, cost: 6, roll: 'save', target: 'ground', damage: toDice(spellAvg(7, 6, 'diamond', 1.2), true), friendlyFire: 'all', fx: 'burst' })],
  ['rooker', 8, ab('cone-of-cold', 'Cone of Cold', { shape: 'cone', range: 3, cost: 7, roll: 'save', target: 'direction', damage: toDice(spellAvg(8, 7, 'cone', 1.2), true), condition: { id: 'slowed', turns: 2, savedTurns: 0 }, friendlyFire: 'all', fx: 'burst' })],
  ['rooker', 9, ab('hold-person', 'Hold Person', { verb: 'debuff', range: 4, cost: 6, roll: 'save', condition: rider('held', 2) })],
];

/** Hand-picked priority per hero: slot 1, then the first three learned and not superseded (D-047 upgrades). */
const PRIORITY = {
  vicas: ['mending-touch', 'healing-hands', 'open-palm', 'dragon-breath', 'stunning-strike', 'flurry-of-blows', 'wing-grapple', 'patient-defense', 'poison'],
  azrael: ['phantom-blades', 'psychic-volley', 'cunning-strike', 'expose-weakness', 'hamstring', 'hide'],
  lyra: ['mass-healing-word', 'prayer-of-healing', 'cure-wounds', 'spirit-guardians', 'healing-word', 'bless', 'revealing-light', 'lesser-restoration'],
  thump: ['lightning-bolt', 'call-lightning', 'moonbeam', 'sleep', 'entangle', 'grasping-vine', 'barkskin'],
  rooker: ['fireball', 'cone-of-cold', 'shatter', 'hold-person', 'hideous-laughter', 'magic-missile', 'hex'],
};
const SUPERSEDED = { 'healing-hands': 'mending-touch', 'flurry-of-blows': 'open-palm', 'cure-wounds': 'prayer-of-healing', 'healing-word': 'prayer-of-healing', 'prayer-of-healing': 'mass-healing-word', 'hideous-laughter': 'hold-person' };
const SLOT1 = { vicas: 'strike', azrael: 'psychic-blade', lyra: 'sacred-flame', thump: 'thorn-whip', rooker: 'eldritch-blast' };

export function loadout(heroId, level) {
  const learned = new Set(abilityRows.filter((r) => r[0] === heroId && r[1] <= level).map((r) => r[2].id.slice(3)));
  const live = PRIORITY[heroId].filter((id) => learned.has(id) && !(SUPERSEDED[id] && learned.has(SUPERSEDED[id])));
  return [`pc-${SLOT1[heroId]}`, ...live.slice(0, 3).map((id) => `pc-${id}`)];
}

// ---- heroes ------------------------------------------------------------------------------------------------
function heroFile(id) {
  const h = T.heroes_heroes_md[id];
  const steps = (key, extra) => (L) => (extra ?? T.steps_2_2[key]).filter((s) => s <= L).length;
  const growth = Array.from({ length: 10 }, (_, i) => {
    const L = i + 1;
    return [h.hp[i], h.mana[i], h.base.attack + steps('attack')(L), h.base.defense + steps('defense')(L), h.base.magic + steps('magic')(L), h.base.resilience + steps('resilience')(L), h.base.speed + steps(null, h.speedSteps)(L)];
  });
  return {
    id: `pc-${id}`, name: h.name, className: h.class, moveType: h.move, art: 'wren', poolName: h.pool,
    description: 'Power-curve fixture hero (NOT GAME CONTENT).',
    growth,
    learnset: abilityRows.filter((r) => r[0] === id).map((r) => ({ level: r[1], ability: r[2].id })),
    ...(id === 'azrael' ? { traits: [{ kind: 'extra-action-if-stationary', actions: 1 }] } : {}),
  };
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

/** Campaign files: the slice's, plus the fixture. */
export function buildFixture(sliceFiles) {
  const files = { ...sliceFiles };
  const abilities = [...files['abilities.json'], ...abilityRows.map((r) => r[2])];
  const monsters = [...files['monsters.json']];
  const rows = mapRows();
  for (let L = 1; L <= 10; L++) for (const role of Object.keys(T.roles_10_1)) { const mf = monsterFile(role, L); monsters.push(mf.monster); abilities.push(...mf.abilities); }
  files['abilities.json'] = abilities;
  files['monsters.json'] = monsters;
  files['conditions.json'] = [...files['conditions.json'], { id: 'frail', name: 'Frail', kind: 'debuff', strength: 'weak', icon: 'exposed', shifts: { resilience: -1 }, magnitude: 2, aiValue: 2.5, description: 'Fixture: -2 Resilience.' }];
  for (const id of FIXTURE_HEROES) files[`heroes/pc-${id}.json`] = heroFile(id);
  for (const tier of TIERS) for (let L = 1; L <= 10; L++) {
    files[`encounters/${encounterId(tier, L)}.json`] = {
      id: encounterId(tier, L), name: `Fixture ${tier} L${L}`, backdrop: 'field', rows, heroStarts: HERO_STARTS,
      enemies: T.tiers_10_2[tier].map((role, i) => ({ monster: `pc-${role}-${L}`, x: FOE_STARTS[i].x, y: FOE_STARTS[i].y, awake: true })),
    };
  }
  return files;
}

/** The party of five at level L with hand-picked loadouts. */
export const fixtureParty = (L, heroes = FIXTURE_HEROES) => heroes.map((id) => ({ hero: `pc-${id}`, level: L, equipped: loadout(id, L) }));
