import { beforeEach, describe, expect, it } from 'vitest';
import type { Facing, ServiceKind } from '../../campaign';
import { useTestEngine } from '../testing';
import { placedEntity, session } from '../session';
import { StoryRunner, findEvent, type StoryHost } from './runner';
import type { UiLine } from './lines';

/** A host that records what the runner asked the scene to do. */
function fakeHost(answers: number[] = [], moved = false) {
  const log: string[] = [];
  const said: UiLine[][] = [];
  const host: StoryHost = {
    say: async (lines) => void said.push(lines),
    ask: async (line, choices) => {
      log.push(`ask ${line.text} [${choices.join('/')}]`);
      return answers.shift() ?? 0;
    },
    wait: async (ms) => void log.push(`wait ${ms}`),
    refresh: () => void log.push('refresh'),
    illustration: async (id) => void log.push(`illustration ${id}`),
    field: {
      moveEntity: async (id, path) => {
        log.push(`move ${id}`);
        return moved ? { ...path.at(-1)!, facing: 'right' as Facing } : undefined; // where the scene says it ended up
      },
      faceEntity: (id: string, f: Facing | 'player') => void log.push(`face ${id} ${f}`),
      warp: async (map: string, x: number, y: number, f?: Facing) => void log.push(`warp ${map} ${x},${y} ${f}`),
      startBattle: (enc: string) => void log.push(`battle ${enc}`),
      save: async (slot?: number) => void log.push(`save ${slot}`),
      openService: async (k: ServiceKind) => void log.push(`service ${k}`),
    },
  };
  return { host, log, said };
}

describe('scripted battle-map scenes: the stage action and the victoryScene trigger (Q-34a)', () => {
  beforeEach(() => useTestEngine());

  it('a battle scene says its lines and stages its actors, in order, on the battle host', async () => {
    const { host, log, said } = fakeHost();
    const staged: string[] = [];
    host.battle = {
      spawnWave: async () => undefined,
      defeatTag: async () => undefined,
      stage: async (moves) => void staged.push(JSON.stringify(moves)),
    };
    const r = new StoryRunner(host);
    expect(await r.fire({ on: 'battleStart', encounter: 'test-scene' })).toBe(true); // a prop lying on its side stands up
    expect(staged).toEqual([JSON.stringify([{ actor: 'sage-lying', pose: 'upright', ms: 500 }])]);
    said.length = 0;
    staged.length = 0;
    expect(await r.fire({ on: 'victoryScene', encounter: 'test-scene' })).toBe(true); // it walks along its row, pauses, then leaves by the left edge
    expect(said[0][0].text).toBe('The Sage walks along the row, then leaves.');
    expect(staged).toEqual([JSON.stringify([{ actor: 'sage-lying', to: { x: 4, y: 1 }, ms: 800 }]), JSON.stringify([{ actor: 'sage-lying', exit: 'left', ms: 1500 }])]);
    expect(log).toContain('wait 300');
  });

  it('appear names a tag to the battle host, between the lines either side of it, and a host without it carries on', async () => {
    const { host } = fakeHost();
    const order: string[] = [];
    host.say = async (lines) => void order.push(lines[0].text);
    host.battle = {
      spawnWave: async () => undefined,
      defeatTag: async () => undefined,
      appear: async (tag, ms) => void order.push(`appear ${tag} ${ms}`),
    };
    const actions = [{ do: 'say' as const, lines: [{ text: 'before' }] }, { do: 'appear' as const, tag: 'shadows', ms: 700 }, { do: 'say' as const, lines: [{ text: 'after' }] }];
    await new StoryRunner(host).runActions(actions, 0);
    expect(order).toEqual(['before', 'appear shadows 700', 'after']);
    order.length = 0;
    host.battle = { spawnWave: async () => undefined, defeatTag: async () => undefined };
    await new StoryRunner(host).runActions(actions, 0);
    expect(order).toEqual(['before', 'after']);
  });

  it('a host with no stage building block ignores the action instead of failing', async () => {
    const { host } = fakeHost();
    host.battle = { spawnWave: async () => undefined, defeatTag: async () => undefined };
    expect(await new StoryRunner(host).fire({ on: 'victoryScene', encounter: 'test-scene' })).toBe(true);
  });
});

describe('the slice story beats run as data', () => {
  beforeEach(() => useTestEngine());

  it("the Sage turns to the player, sets met_sage and gives the welcome through the box", async () => {
    const { host, log, said } = fakeHost();
    expect(await new StoryRunner(host).fire({ on: 'interact', map: 'outskirts', entity: 'sage' })).toBe(true);
    expect(log[0]).toBe('face sage player');
    expect(session.flags.met_sage).toBe(true);
    expect(said[0]).toHaveLength(4);
    expect(said[0][0]).toMatchObject({ speaker: 'Sage', portrait: 'face-sage-lg' });
  });

  it('the sign reads with a plain label', async () => {
    const { host, said } = fakeHost();
    await new StoryRunner(host).fire({ on: 'interact', map: 'outskirts', entity: 'sign' });
    expect(said[0][0]).toEqual({ speaker: 'Sign', text: expect.stringContaining('Bridge and Ridge Road') });
  });

  it('approaching the ridge pack starts the battle, and nothing runs after', async () => {
    const { host, log } = fakeHost();
    await new StoryRunner(host).fire({ on: 'approach', map: 'outskirts', entity: 'ridge-emberling' });
    expect(log).toEqual(['battle ridge']);
  });

  it('a cleared ridge has no encounter', () => {
    session.flags.ridge_cleared = true;
    expect(findEvent({ on: 'approach', map: 'outskirts', entity: 'ridge-gloomling' })).toBeNull();
  });

  it('victory clears the ridge; the shrine rests, saves and brings the pack back', async () => {
    const r = new StoryRunner(fakeHost().host);
    await r.fire({ on: 'victory', encounter: 'ridge' });
    expect(session.flags.ridge_cleared).toBe(true);

    session.party[0].hp = 3;
    session.party[0].conditions = [{ id: 'burning', turns: 2 }];
    const { host, log, said } = fakeHost([0]);
    await new StoryRunner(host).fire({ on: 'interact', map: 'outskirts', entity: 'shrine' });
    expect(log[0]).toMatch(/^ask Rest at the Dawnfather's shrine\? \[Yes\/No\]$/);
    expect(session.party[0]).toMatchObject({ hp: session.party[0].maxHp, conditions: [] });
    expect(session.flags.ridge_cleared).toBeUndefined();
    expect(log).toContain('save 1');
    expect(said[0].map((l) => l.text)).toEqual([expect.stringContaining('Warm light'), expect.stringContaining('something stirs')]);
  });

  it('saying No at the shrine does nothing', async () => {
    session.party[0].hp = 3;
    const { host, log } = fakeHost([1]);
    await new StoryRunner(host).fire({ on: 'interact', map: 'outskirts', entity: 'shrine' });
    expect(session.party[0].hp).toBe(3);
    expect(log).not.toContain('save 1');
  });

  it('defeat rests the party and wakes it at the shrine', async () => {
    session.party[0].hp = 0;
    session.party[0].knockedOut = true;
    const { host, log, said } = fakeHost();
    await new StoryRunner(host).fire({ on: 'defeat', encounter: 'ridge' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
    expect(log).toContain('warp outskirts 7,16 up');
    expect(said[0][0].text).toContain('wakes');
  });

  it('ignores a trigger while an event is running', async () => {
    let release!: () => void;
    const { host } = fakeHost();
    host.say = () => new Promise<void>((res) => (release = res));
    const r = new StoryRunner(host);
    const first = r.fire({ on: 'interact', map: 'outskirts', entity: 'sign' });
    expect(await r.fire({ on: 'interact', map: 'outskirts', entity: 'sage' })).toBe(false);
    release();
    await first;
  });
});

describe('pure actions', () => {
  beforeEach(() => useTestEngine());

  it('items, gear, runes, vars, stages and the guest seat', async () => {
    const r = new StoryRunner(fakeHost().host);
    await r.runActions(
      [
        { do: 'giveItem', item: 'potion', count: 2 },
        { do: 'takeItem', item: 'ether' },
        { do: 'giveGear', gear: 'pathfinder-boots' },
        { do: 'giveRune', rune: 'rune-of-might' },
        { do: 'addVar', name: 'trust', amount: 2 },
        { do: 'setStage', map: 'outskirts', stage: 3 },
        { do: 'guestJoin', hero: 'test-rogue' },
      ],
      0,
    );
    expect(session.bag).toEqual({ potion: 4 });
    expect(session.gear).toEqual(['pathfinder-boots']);
    expect(session.runes).toEqual(['rune-of-might']);
    expect(session.vars).toEqual({ trust: 2, 'stage:outskirts': 3 });
    expect(session.guest).toMatchObject({ id: 'test-rogue', level: 3 });
    await r.runActions([{ do: 'guestLeave' }, { do: 'heroJoin', hero: 'test-rogue', level: 2 }], 0);
    expect(session.guest).toBeNull();
    expect(session.party.map((p) => `${p.id}:${p.level}`)).toEqual(['wren:3', 'test-rogue:2']);
  });

  it('if, var conditions and inParty', async () => {
    const { host, said } = fakeHost();
    const r = new StoryRunner(host);
    session.vars.trust = 3;
    await r.runActions(
      [
        { do: 'if', cond: { all: [{ var: 'trust', gte: 3 }, { inParty: 'wren' }, { not: { item: 'potion', atLeast: 5 } }] }, then: [{ do: 'say', lines: [{ text: 'yes' }] }], else: [{ do: 'say', lines: [{ text: 'no' }] }] },
      ],
      0,
    );
    expect(said[0][0].text).toBe('yes');
  });
});

describe('moved entities are remembered (Q-4)', () => {
  beforeEach(() => useTestEngine());

  it('records where a story event left an entity, on the map the event ran on', async () => {
    const { host, log } = fakeHost([], true);
    session.flags.test_sage_wanders = true;
    await new StoryRunner(host).fire({ on: 'enterMap', map: 'outskirts' });
    expect(log).toContain('move sage');
    expect(session.entities).toEqual({ 'outskirts/sage': { x: 9, y: 9, facing: 'right' } });
    expect(placedEntity(session, 'outskirts', 'sage')).toEqual({ x: 9, y: 9, facing: 'right' });
    expect(placedEntity(session, 'outskirts', 'sign')).toBeNull(); // never moved: stands where the map puts it
  });

  it('remembers nothing when the scene says the entity was not there', async () => {
    const { host } = fakeHost([], false);
    session.flags.test_sage_wanders = true;
    await new StoryRunner(host).fire({ on: 'enterMap', map: 'outskirts' });
    expect(session.entities).toEqual({});
  });

  it('a later move replaces the earlier one; a new game starts with none', async () => {
    const { host } = fakeHost([], true);
    const r = new StoryRunner(host);
    await r.runActions([{ do: 'moveEntity', entity: 'sage', path: [{ x: 8, y: 9 }] }], 0);
    await r.runActions([{ do: 'moveEntity', entity: 'sage', path: [{ x: 7, y: 8 }] }], 0);
    expect(session.entities['outskirts/sage']).toMatchObject({ x: 7, y: 8 });
    useTestEngine();
    expect(session.entities).toEqual({});
  });
});
