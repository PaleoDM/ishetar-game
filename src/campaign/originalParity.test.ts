// @ts-nocheck -- a Node-only test (it reads files); the project has no @types/node
/**
 * PARITY WITH THE USER'S ORIGINAL GAME (D-208): fails if our Chapter 1 heroes, their fifteen abilities or Chapter 1's monsters
 * drift from tools/original-ref/data/ (heroes.json, abilities.json, enemies.json) and its SaveManager.ts tables.
 *
 * The only differences the test allows are the documented ones:
 *   - Shatter's, Entangle's and Fire Breath's 2x2 areas are a cross (D-049, approved in D-208); Celestial Storm stays 3x3.
 *   - Our ids (kebab-case) and our art; the original's monster ids map to ours below.
 *   - The monsters' levels and the Chapter 1 parties' levels: the pacing in design/systems-spec.md section 1.
 *   - Levels 2 to 5: the user's own stat tables replaced the original's (D-280 to D-286, design/hero-stats.md), checked in heroTables.test.ts.
 *     Only level 1 is compared with the original here.
 *   - The user's Phase 7 balance calls, listed in DECIDED below: Celestial Storm is 3d6 and the divine wisp has 2 MP (D-230);
 *     the hellhound has 20 HP and the death dog 15 (D-234); the shadow wisp has 7 MP (D-235).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { beforeAll, describe, expect, it } from 'vitest';
import { campaign, parseDice } from './index';
import { useTestCampaign } from './testing';

const REF = join(process.cwd(), 'tools', 'original-ref');

/** The user's decided changes to the original's numbers (Phase 7 balance). Anything else that differs is drift and fails. */
const DECIDED = {
  /** D-230: Vessan acts twice a round, so his Storm hits for about 0.7 (D-087): 4d6 becomes 3d6. */
  abilityDamage: { celestial_storm: '3d6' } as Record<string, string>,
  /** D-230: one heal per wisp, so the healing doesn't feel endless. D-235: one Hold and one Poison per shadow wisp, so no stun locks. */
  monsterMana: { divine_wisp: 2, divine_wisp_dark: 7 } as Record<string, number>,
  /** D-234: the den is two hellhounds and six death dogs, tougher each. */
  monsterHp: { hellhound: 20, death_dog: 15 } as Record<string, number>,
  /** D-253: the heroes' two heals grow with the healer: these dice once per level, plus the healer's Resilience. */
  heroHeal: { cure_light_wounds: '1d8', healing_hands: '1d4' } as Record<string, string>,
  /**
   * D-253: the divine wisp keeps the original's Cure Light Wounds (2d6) as its own spell, under the original's name, so the
   * heroes' change doesn't reach it (D-260: the name "Healing Spark" was the PM's, not the user's).
   */
  monsterAbility: { 'divine_wisp:cure_light_wounds': 'wisp-cure-light-wounds' } as Record<string, string>,
  monsterAbilityName: {} as Record<string, string>,
};
const json = (f: string) => JSON.parse(readFileSync(join(REF, 'data', f), 'utf8'));
const heroesRef = json('heroes.json');
const abilitiesRef = json('abilities.json');
const enemiesRef = json('enemies.json');
const saveManager = readFileSync(join(REF, 'code', 'SaveManager.ts'), 'utf8');

beforeAll(() => void useTestCampaign('ishetar'));

const kebab = (id: string) => id.replace(/_/g, '-');
const nums = (text: string) => text.split(',').map((n) => Number(n.trim())).filter((n) => !Number.isNaN(n));
const dice = (d: string | number) => parseDice(String(d));

/** The original's growth tables, read out of SaveManager.ts: HP per hero, and the Mana and Ki lists. */
const hpTables: Record<string, number[]> = {};
{
  const block = saveManager.slice(saveManager.indexOf('hpTables'), saveManager.indexOf('};', saveManager.indexOf('hpTables')));
  for (const m of block.matchAll(/(\w+):\s*\[([^\]]*)\]/g)) hpTables[m[1]] = nums(m[2]);
}
const manaTable = nums(/const manaTable = \[([^\]]*)\]/.exec(saveManager)![1]);
const kiTable = nums(/const kiTable = \[([^\]]*)\]/.exec(saveManager)![1]);

const HEROES = ['vicas', 'azrael', 'lyra', 'thump', 'rooker'];
/** Our monster ids -> the original's ids. */
const MONSTERS: Record<string, string> = {
  lemure: 'lemure',
  imp: 'imp',
  'spined-devil': 'spined_devil',
  ogre: 'ogre_brute',
  'ogre-crossbow': 'ogre_hunter',
  'ogre-mage': 'ogre_shaman',
  'divine-wisp': 'divine_wisp',
  'divine-wisp-dark': 'divine_wisp_dark',
  vessan: 'vessan',
  hellhound: 'hellhound',
  'death-dog': 'death_dog',
};
/** The pacing in systems-spec.md section 1: the party's level in each Chapter 1 fight, and the level we give its monsters. */
const PACING: Record<string, { party: number; monsters: Record<string, number> }> = {
  'south-gate': { party: 1, monsters: { lemure: 1, imp: 1, 'spined-devil': 1 } },
  'ogre-toll': { party: 2, monsters: { ogre: 2, 'ogre-crossbow': 2, 'ogre-mage': 2 } },
  'oracles-shrine': { party: 2, monsters: { vessan: 2, 'divine-wisp': 2 } },
  'hellhound-den': { party: 3, monsters: { hellhound: 3, 'death-dog': 3 } },
  'maple-tree': { party: 3, monsters: { 'divine-wisp-dark': 3 } },
};

describe('the five heroes, level 1, against heroes.json and SaveManager.ts', () => {
  it('reads the original tables it checks', () => {
    expect(Object.keys(hpTables).sort()).toEqual([...HEROES].sort());
    expect(manaTable).toHaveLength(5);
    expect(kiTable).toHaveLength(5);
    for (const t of Object.values(hpTables)) expect(t).toHaveLength(5);
  });

  for (const id of HEROES) {
    it(`${id}: level 1 stats, HP and pool are the original's`, () => {
      const orig = heroesRef[id];
      const hero = campaign().heroes[id];
      // Levels 2 to 5 follow the user's own tables since D-280 to D-286 (heroTables.test.ts); level 1 was left as it was.
      expect(hero.growth).toHaveLength(6); // Chapter 3 adds level 6 (D-410)
      for (let level = 1; level <= 1; level++) {
        const row = hero.growth[level - 1];
        const where = `${id} level ${level}`;
        // D-282: Lyra and Rooker never roll to hit, so their ATK is half the others' (3 at level 1, not the original's 5).
        const skip = (stat: string) => stat === 'attack' && (id === 'lyra' || id === 'rooker');
        for (const stat of ['attack', 'defense', 'magic', 'resilience', 'speed']) if (!skip(stat)) expect(row[stat], `${where} ${stat}`).toBe(orig[stat]);
        expect(row.maxHp, `${where} HP`).toBe(hpTables[id][level - 1]);
        const pool = id === 'vicas' ? kiTable[level - 1] : id === 'azrael' ? 0 : manaTable[level - 1];
        expect(row.maxMana, `${where} pool`).toBe(pool);
      }
      expect(hero.poolName).toBe(id === 'vicas' ? 'Ki' : id === 'azrael' ? '' : 'Mana');
    });

    it(`${id}: the learnset through level 4 is the original's levelRequired, and nothing new at levels 2 and 4`, () => {
      const orig = heroesRef[id].abilities.map((a: string) => ({ level: abilitiesRef[a].levelRequired, ability: kebab(a) }));
      const ours = campaign().heroes[id].learnset.filter((l) => l.level < 5).map((l) => ({ level: l.level, ability: l.abilityId }));
      expect(ours).toEqual(orig);
      expect(ours.filter((l) => l.level === 1)).toHaveLength(2);
      expect(ours.filter((l) => l.level === 3)).toHaveLength(1);
      expect(ours.filter((l) => l.level === 2 || l.level === 4)).toHaveLength(0);
    });
  }

  it("Azrael's special is two actions if he doesn't move", () => {
    expect(heroesRef.azrael.special).toBe('double_action_if_stationary');
    expect(campaign().heroes.azrael.traits).toEqual([{ kind: 'extra-action-if-stationary', actions: 1 }]);
  });
});

/** Compare one of our abilities with the original's definition of it (a hero's, unless `forMonster` names the monster's copy). */
function expectAbilityParity(origId: string, forMonster?: string): void {
  const o = abilitiesRef[origId];
  const id = forMonster ?? kebab(origId);
  const grows = forMonster === undefined ? DECIDED.heroHeal[origId] : undefined;
  const a = campaign().abilities[id];
  expect(a, `${id} exists`).toBeDefined();
  const w = (what: string) => `${id} ${what}`;
  expect(a.name, w('name')).toBe(DECIDED.monsterAbilityName[id] ?? o.name);
  expect(a.cost, w('cost')).toBe(o.cost);
  expect(a.range, w('range')).toBe(o.range);
  expect(a.target, w('target')).toBe({ enemy: 'enemy', ally: 'ally', self: 'self', area: 'ground' }[o.targetType]);

  // shape: the 2x2 becomes a cross (D-049, D-208); the 3x3 stays a square
  const area = o.areaSize ? `${o.areaSize.width}x${o.areaSize.height}` : null;
  expect(a.shape, w('shape')).toBe(area === '2x2' ? 'cross' : area === '3x3' ? 'square' : 'single');
  if (o.targetType === 'area') expect(area === '2x2' || area === '3x3', w('an area the test knows')).toBe(true);

  // roll: attacks roll to hit; spells make the target save; heals, buffs, toggles and debuffs have no roll
  expect(a.roll, w('roll')).toBe(o.type === 'attack' ? 'attack' : o.type === 'spell' ? 'save' : 'none');

  // damage, and half on a save (the engine halves on every save, so the original must say 'half' wherever it has a save and damage)
  if (o.damage) {
    expect(a.damage, w('damage')).toEqual(dice(DECIDED.abilityDamage[origId] ?? o.damage));
    expect(a.verb, w('verb')).toBe('damage');
  } else expect(a.damage, w('no damage')).toBeUndefined();
  expect(a.damageByLevel, w('no cantrip scaling')).toBeUndefined();
  if (o.damage && o.type === 'spell') expect(o.damageOnSave, `${origId} damageOnSave`).toBe('half');
  if (o.healing) {
    expect(a.heal, w('healing')).toEqual(dice(grows ?? o.healing));
    expect(a.healPerLevel, w('healing grows with the healer (D-253)')).toEqual(grows ? { plus: 'resilience' } : undefined);
    expect(a.verb, w('verb')).toBe('heal');
  } else expect(a.heal, w('no healing')).toBeUndefined();

  // a free ability stays free, and a Hide/Expose-style effect has no cost
  const e = o.effect;
  const cond = a.condition;
  const def = (cid: string) => campaign().conditions[cid];
  if (o.bonusDamageIfHidden) expect(a.bonusDamage, w('bonus while hidden')).toEqual([{ userHas: 'hidden', damage: dice(o.bonusDamageIfHidden) }]);
  else expect(a.bonusDamage, w('no bonus damage')).toBeUndefined();

  switch (e?.type) {
    case 'poison':
      expect(cond?.id, w('condition')).toBe('poisoned');
      expect(cond.turnsDice, w('duration on a failed save')).toEqual(dice(e.durationOnFail));
      expect(cond.savedTurns, w('duration on a passed save')).toBe(e.durationOnSave);
      expect(cond.magnitudeDice, w('damage a turn')).toEqual(dice(e.damagePerTurn));
      expect(def('poisoned').dot, 'poison is damage over time').toBe(true);
      break;
    case 'held':
      expect(cond?.id, w('condition')).toBe('held');
      expect(cond.turnsDice, w('duration on a failed save')).toEqual(dice(e.durationOnFail));
      expect(cond.savedTurns, w('duration on a passed save')).toBe(e.durationOnSave);
      expect(def('held').skipsTurn, 'held loses its turns').toBe(true);
      break;
    case 'hidden':
      expect(cond?.id, w('condition')).toBe('hidden');
      expect(cond.untilBroken, w('lasts until broken')).toBe(true);
      expect(def('hidden').shifts.defense * def('hidden').magnitude, 'hidden Defense').toBe(e.defenseBonus);
      expect(e.breaksOn.sort()).toEqual(['attack', 'damage_taken']);
      expect(def('hidden').endsOnAttack, 'breaks on attack').toBe(true);
      expect(def('hidden').endsOnDamage, 'breaks on damage taken').toBe(true);
      expect(a.gates.userLacks, w("can't hide twice")).toEqual(['hidden']);
      break;
    case 'exposed':
      expect(cond?.id, w('condition')).toBe('exposed');
      expect(e.duration).toBe('next_attack');
      expect(cond.untilBroken, w('lasts until the next attack')).toBe(true);
      expect(def('exposed').endsOnHit, 'ends on the next attack that hits').toBe(true);
      expect(def('exposed').shifts.defense * def('exposed').magnitude, 'exposed Defense').toBe(-e.defensePenalty);
      break;
    case 'barkskin':
      expect(cond?.id, w('condition')).toBe('barkskin');
      expect(cond.turnsDice, w('duration')).toEqual(dice(e.duration));
      expect(def('barkskin').shifts.defense * def('barkskin').magnitude, 'barkskin Defense').toBe(e.defenseBonus);
      break;
    case 'remove_status':
      // The original removed e.count (1); ours removes every debuff, never a buff (the user, D-261).
      expect(a.cleanse?.kinds, w('removes debuffs only')).toEqual(['debuff']);
      expect(a.cleanse?.ids, w('any debuff')).toBeUndefined();
      expect(a.verb).toBe('restore');
      break;
    case 'entangle_zone': {
      expect(a.zone?.turnsDice, w('zone duration')).toEqual(dice(e.duration));
      const zone = campaign().zones[a.zone.id];
      expect(zone.extraMoveCost > 0, 'difficult terrain').toBe(e.createsDifficultTerrain);
      expect(zone.damageOnEnter, 'damage on entry').toEqual(e.damageOnEntry ? dice(o.damage) : undefined);
      expect(zone.damageAtTurnStart, 'damage at the start of a turn').toEqual(e.damageOnTurnStart ? dice(o.damage) : undefined);
      expect(zone.save, 'the zone allows a save, half on a pass').toBe(true);
      break;
    }
    case undefined:
      expect(cond, w('no condition')).toBeUndefined();
      expect(a.zone, w('no zone')).toBeUndefined();
      expect(a.cleanse, w('no cleanse')).toBeUndefined();
      break;
    default:
      throw new Error(`the parity test does not know the original's effect "${e.type}" (${origId}): teach it, or it is not Chapter 1's`);
  }
}

describe('the fifteen Chapter 1 hero abilities, against abilities.json', () => {
  const ids = HEROES.flatMap((h) => heroesRef[h].abilities);
  it('are fifteen, three a hero', () => {
    expect(ids).toHaveLength(15);
    expect(new Set(ids).size).toBe(15);
  });
  for (const origId of ids) it(`${abilitiesRef[origId].name} is as the original defines it`, () => expectAbilityParity(origId));

  it('their cost type is the hero pool: Ki for Vicas, Mana for the rest', () => {
    for (const h of HEROES) {
      for (const origId of heroesRef[h].abilities) {
        const o = abilitiesRef[origId];
        if (o.cost === 0) {
          expect(o.costType, `${origId} is free`).toBeNull();
          continue;
        }
        expect(o.costType, origId).toBe(h === 'vicas' ? 'ki' : 'mana');
        expect(campaign().heroes[h].poolName, `${h} pays ${origId} from ${o.costType}`).toBe(o.costType === 'ki' ? 'Ki' : 'Mana');
      }
    }
  });
});

describe("Chapter 1's monsters, against enemies.json", () => {
  for (const [id, origId] of Object.entries(MONSTERS)) {
    it(`${id}: HP, stats, flying and abilities`, () => {
      const o = enemiesRef[origId];
      const m = campaign().monsters[id];
      expect(m, `${id} exists`).toBeDefined();
      expect(m.stats).toEqual({
        maxHp: DECIDED.monsterHp[origId] ?? o.maxHp,
        maxMana: DECIDED.monsterMana[origId] ?? o.maxMana ?? 0,
        attack: o.attack,
        defense: o.defense,
        magic: o.magic,
        resilience: o.resilience,
        speed: o.speed,
      });
      expect(m.moveType === 'flying', 'flies').toBe(o.flying === true);
      expect(m.abilities).toEqual(o.abilities.map((x: string) => DECIDED.monsterAbility[`${origId}:${x}`] ?? kebab(x)));
    });
    for (const abilityId of enemiesRef[origId].abilities)
      it(`${id}: ${abilitiesRef[abilityId].name} is as the original defines it`, () => expectAbilityParity(abilityId, DECIDED.monsterAbility[`${origId}:${abilityId}`] ?? kebab(abilityId)));
  }

  it('every monster in Chapter 1 is one of the original\'s eleven, and the original has no others', () => {
    expect(Object.keys(MONSTERS)).toHaveLength(11);
    expect(Object.keys(enemiesRef).sort()).toEqual(Object.values(MONSTERS).sort());
    const used = new Set<string>();
    for (const enc of Object.keys(PACING)) for (const e of campaign().encounters[enc].enemies) used.add(e.monster);
    expect([...used].sort()).toEqual(Object.keys(MONSTERS).sort());
  });

  it('no area in Chapter 1 is a 2x2: the shape does not exist, and Celestial Storm is the one square', () => {
    for (const orig of Object.keys(enemiesRef).flatMap((k) => enemiesRef[k].abilities)) {
      const a = campaign().abilities[kebab(orig)];
      expect(['single', 'cross', 'square']).toContain(a.shape);
      if (a.shape === 'square') expect(orig).toBe('celestial_storm');
    }
  });
});

describe('the intended pacing (systems-spec.md section 1)', () => {
  for (const [enc, p] of Object.entries(PACING)) {
    it(`${enc}: the party is level ${p.party} and its monsters are at the levels given`, () => {
      const e = campaign().encounters[enc];
      expect(e.party, `${enc} has a party`).toBeDefined();
      expect(e.party.map((m) => m.hero).sort()).toEqual([...HEROES].sort());
      for (const m of e.party) expect(m.level, `${enc} ${m.hero}`).toBe(p.party);
      for (const [monster, level] of Object.entries(p.monsters)) expect(campaign().monsters[monster].level, `${monster} level`).toBe(level);
    });
  }
});
