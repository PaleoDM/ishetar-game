import { beforeAll, describe, expect, it } from 'vitest';
import type { Campaign, StoryAction } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { createBattle, newHeroProgress, rollDrops, createRng } from '../rules';
import { BattleLog } from './battle/log';

/** The training arena (D-240): the ogre fight reskinned as practice, offered by Gertrude after the South Gate, with a Leave command. */
let c: Campaign;
beforeAll(() => {
  c = useTestCampaign('ishetar');
});

const DUMMY_OF: [string, string][] = [
  ['training-dummy-sword', 'ogre'],
  ['training-dummy-bow', 'ogre-crossbow'],
  ['training-dummy-hat', 'ogre-mage'],
];

describe('the training arena (D-240)', () => {
  it("is the ogre fight reskinned: 2 of each dummy, each with its ogre's stat block", () => {
    const e = c.encounters['training-arena'];
    expect(e.practice).toBe(true);
    expect([e.width, e.height]).toEqual([12, 12]);
    const count: Record<string, number> = {};
    for (const en of e.enemies) count[en.monster] = (count[en.monster] ?? 0) + 1;
    expect(count).toEqual({ 'training-dummy-sword': 2, 'training-dummy-bow': 2, 'training-dummy-hat': 2 });
    expect(e.waves).toEqual([]);
    for (const [dummy, ogre] of DUMMY_OF) {
      const d = c.monsters[dummy];
      const o = c.monsters[ogre];
      expect(d.stats, dummy).toEqual(o.stats);
      expect([d.level, d.profile, d.tier, d.moveType], dummy).toEqual([o.level, o.profile, o.tier, o.moveType]);
    }
  });

  it("uses the ogres' attacks, renamed for the sword and the bow", () => {
    expect(c.monsters['training-dummy-sword'].abilities).toEqual(['sword-slash']);
    expect(c.monsters['training-dummy-bow'].abilities).toEqual(['bow-shot']);
    expect(c.monsters['training-dummy-hat'].abilities).toEqual(c.monsters['ogre-mage'].abilities);
    const same = (a: string, b: string) => {
      const { id: _a, name: _an, description: _ad, ...x } = c.abilities[a];
      const { id: _b, name: _bn, description: _bd, ...y } = c.abilities[b];
      expect(x, `${a} works as ${b}`).toEqual(y);
    };
    same('sword-slash', 'club-smash');
    same('bow-shot', 'crossbow-bolt');
    expect([c.abilities['sword-slash'].name, c.abilities['bow-shot'].name]).toEqual(['Sword Slash', 'Bow Shot']);
  });

  it("drops nothing, and the next battle's drop bonus carries through it", () => {
    for (const [dummy] of DUMMY_OF) expect(c.monsters[dummy].drops, dummy).toBeNull();
    const s = createBattle('training-arena', ['vicas', 'azrael', 'lyra', 'thump', 'rooker'].map((h) => newHeroProgress(h, 2)));
    for (const u of s.units) if (u.side === 'enemy') u.knockedOut = true;
    s.outcome = 'victory';
    const roll = rollDrops(s, createRng('arena'), 0.2);
    expect(roll.drops).toEqual([]);
    expect(roll.nextBattleBonus).toBe(0.2);
  });

  it('is offered by Gertrude after the South Gate, and only then', () => {
    const starts = (acts: StoryAction[]): boolean =>
      acts.some((a) => (a.do === 'startBattle' && a.encounter === 'training-arena') || (a.do === 'ask' && a.choices.some((ch) => starts(ch.then))) || (a.do === 'if' && (starts(a.then) || starts(a.else ?? []))));
    const talks = c.events.filter((e) => e.triggers.some((t) => t.on === 'interact' && t.entity === 'gertrude-start'));
    const offering = talks.filter((e) => starts(e.actions)).map((e) => e.id);
    expect(offering).toEqual(expect.arrayContaining(['c1-gate-talk-gertrude', 'c1-quetzi-talk-gertrude', 'c1-end-talk-gertrude', 'c2-ishetar-gertrude', 'c3-talk-gertrude-start']));
    expect(offering).toHaveLength(5);
    expect(talks.find((e) => e.id === 'c1-start-talk-gertrude')).toBeDefined();
    expect(offering).not.toContain('c1-start-talk-gertrude');
    // and nothing else starts it
    const elsewhere = c.events.filter((e) => !talks.includes(e) && starts(e.actions));
    expect(elsewhere).toEqual([]);
  });

  it('is the only practice fight, so no other battle offers Leave', () => {
    const practice = Object.values(c.encounters).filter((e) => e.practice).map((e) => e.id);
    expect(practice).toEqual(['training-arena']);
  });

  it('a fight left early says so, and the XP earned is kept', () => {
    const log = new BattleLog();
    log.addXp('lyra', 'Lyra', 5);
    expect(log.resultLines('left', 'The party', [])).toEqual(['The party has left the fight.', 'Lyra gained 5 XP.', 'The XP earned is kept.']);
    expect(log.resultLines('left', 'Lyra and Azrael', [])[0]).toBe('Lyra and Azrael have left the fight.');
  });
});
