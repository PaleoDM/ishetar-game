/**
 * THE STORY-EVENT RUNNER (docs/architecture.md §7). Scene-independent: it matches a trigger to an
 * event, runs the event's actions in order, does the pure ones itself on the session (flags, vars,
 * bag, party, rest), and hands everything visual to the scene through StoryHost.
 *
 * Matching: one trigger runs one event, the first (file order) that lists a matching trigger,
 * whose `when` holds and that isn't a spent `once` event. While an event runs, new triggers are
 * ignored (the scene is locked anyway).
 */
import { campaign, getHero, type Facing, type ServiceKind, type StageMove, type StoryAction, type StoryEvent, type Trigger } from '../../campaign';
import { equipLearned, newHeroProgress } from '../../rules';
import { guestFlag, partyLevel, rememberEntity, restParty, sendGuestHome, session as liveSession, type EntityPlace, type Session } from '../session';
import { evalCondition } from './conditions';
import { resolveLines, resolveLine, type UiLine } from './lines';

/** A trigger as it happens (concrete), matched against the triggers events list. */
export type TriggerEvent =
  | { on: 'interact' | 'approach'; map: string; entity: string }
  | { on: 'step'; map: string; x: number; y: number }
  | { on: 'enter'; map: string; location: string }
  | { on: 'enterMap'; map: string }
  | { on: 'newGame' }
  | { on: 'load' }
  | { on: 'battleStart' | 'victoryScene' | 'victory' | 'defeat'; encounter: string }
  | { on: 'round'; encounter: string; round: number }
  | { on: 'unitDown'; encounter: string; tag?: string; monster?: string };

export interface FieldHost {
  /** Walk an entity along a path. Resolves to where it ended up (the runner remembers it, Q-4), or nothing if the entity is not on the map. */
  moveEntity(entity: string, path: { x: number; y: number }[]): Promise<EntityPlace | void>;
  faceEntity(entity: string, facing: Facing | 'player'): void;
  /** Move the party (same map or another; the event keeps running). */
  warp(map: string, x: number, y: number, facing?: Facing): Promise<void>;
  /** Start a battle. The event ends here; the encounter's victory/defeat events carry on. */
  startBattle(encounter: string): void;
  /** Save to a slot, or open the save menu when no slot is given. */
  save(slot?: number): Promise<void>;
  openService(service: ServiceKind): Promise<void>;
  /** Optional building block: play one-shot strips over a map object, together, and leave the object hidden. Resolves when the last frame is shown. */
  playObjectAnim?(entity: string, strips: string[], ms?: number): Promise<void>;
}

export interface BattleHost {
  spawnWave(wave: string): Promise<void>;
  defeatTag(tag: string): Promise<void>;
  /** Optional building block: fade in the offstage enemies with a tag (and start the music that waited for them). */
  appear?(tag: string, ms?: number, frame?: boolean): Promise<void>;
  /** Optional building block: stage actors on the battle map (poses and walks, all together). Resolves when the slowest move is done. */
  stage?(moves: StageMove[]): Promise<void>;
}

export interface StoryHost {
  /** Lines through the one text box (D-060). */
  say(lines: UiLine[]): Promise<void>;
  /** A question in the box with a choice menu; resolves to the chosen index. */
  ask(line: UiLine, choices: string[]): Promise<number>;
  wait(ms: number): Promise<void>;
  /** Story state changed: re-check entity and patch conditions, republish the panel. */
  refresh(): void;
  illustration(id: string): Promise<void>;
  /** The chapter card (D-303): "<title> / Level Cap: <levelCap>" on black, then the screen goes on. Field hosts only; absent in headless hosts. */
  chapterCard?(card: { title: string; levelCap: number }): Promise<void>;
  /** The end of the game: roll the credits and return to the title (D-132). Absent in headless hosts. */
  ending?(): Promise<void>;
  field?: FieldHost;
  battle?: BattleHost;
}

export function triggerMatches(t: Trigger, e: TriggerEvent): boolean {
  if (t.on !== e.on) return false;
  switch (t.on) {
    case 'interact':
    case 'approach':
      return e.on === t.on && t.map === e.map && t.entity === e.entity;
    case 'step':
      return e.on === 'step' && t.map === e.map && t.tiles.some((p) => p.x === e.x && p.y === e.y);
    case 'enter':
      return e.on === 'enter' && t.map === e.map && t.location === e.location;
    case 'enterMap':
      return e.on === 'enterMap' && t.map === e.map;
    case 'newGame':
      return e.on === 'newGame';
    case 'load':
      return e.on === 'load';
    case 'battleStart':
    case 'victoryScene':
    case 'victory':
    case 'defeat':
      return 'encounter' in e && t.encounter === e.encounter;
    case 'round':
      return e.on === 'round' && t.encounter === e.encounter && t.round === e.round;
    case 'unitDown':
      return e.on === 'unitDown' && t.encounter === e.encounter && (!t.tag || t.tag === e.tag) && (!t.monster || t.monster === e.monster);
  }
}

export const onceFlag = (eventId: string): string => `event:${eventId}`;

/** The event a trigger would run right now, or null. */
export function findEvent(e: TriggerEvent, s: Session = liveSession): StoryEvent | null {
  for (const ev of campaign().events) {
    if (!ev.triggers.some((t) => triggerMatches(t, e))) continue;
    if (ev.once && s.flags[onceFlag(ev.id)]) continue;
    if (ev.when && !evalCondition(ev.when, s)) continue;
    return ev;
  }
  return null;
}

const MAX_DEPTH = 16;

export class StoryRunner {
  private busy = false;

  constructor(
    private host: StoryHost,
    private s: Session = liveSession,
  ) {}

  get running(): boolean {
    return this.busy;
  }

  /** Run the event this trigger selects. Resolves true if one ran. */
  async fire(e: TriggerEvent): Promise<boolean> {
    if (this.busy) return false;
    const ev = findEvent(e, this.s);
    if (!ev) return false;
    this.busy = true;
    try {
      if (ev.once) this.s.flags[onceFlag(ev.id)] = true;
      await this.runActions(ev.actions, 0);
    } finally {
      this.busy = false;
    }
    return true;
  }

  /** Run actions in order. Resolves 'stop' if a battle started (the rest of the event is skipped). */
  async runActions(actions: StoryAction[], depth: number): Promise<'stop' | 'go'> {
    if (depth > MAX_DEPTH) {
      console.error('story: event nesting too deep (a run loop?)');
      return 'stop';
    }
    for (const a of actions) {
      const r = await this.act(a, depth);
      if (r === 'stop') return 'stop';
    }
    return 'go';
  }

  private async act(a: StoryAction, depth: number): Promise<'stop' | 'go'> {
    const s = this.s;
    const h = this.host;
    const c = campaign();
    const changed = () => h.refresh();
    switch (a.do) {
      case 'say': {
        const lines = a.dialogue ? c.dialogue[a.dialogue].lines : (a.lines ?? []);
        await h.say(resolveLines(lines));
        return 'go';
      }
      case 'ask': {
        for (let round = 0; round < 50; round++) {
          const i = await h.ask(resolveLine(a.line), a.choices.map((ch) => ch.label));
          const r = await this.runActions(a.choices[i]?.then ?? [], depth + 1);
          if (r !== 'go' || !a.loop || a.choices[i]?.leave || !a.choices[i]) return r;
        }
        return 'go';
      }
      case 'if':
        return this.runActions(evalCondition(a.cond, s) ? a.then : (a.else ?? []), depth + 1);
      case 'setFlag':
        if (a.value === false) delete s.flags[a.flag];
        else s.flags[a.flag] = true;
        changed();
        return 'go';
      case 'clearFlag':
        delete s.flags[a.flag];
        changed();
        return 'go';
      case 'setVar':
        s.vars[a.name] = a.value;
        changed();
        return 'go';
      case 'addVar':
        s.vars[a.name] = (s.vars[a.name] ?? 0) + a.amount;
        changed();
        return 'go';
      case 'giveItem':
        s.bag[a.item] = (s.bag[a.item] ?? 0) + (a.count ?? 1);
        changed();
        return 'go';
      case 'takeItem': {
        const left = Math.max(0, (s.bag[a.item] ?? 0) - (a.count ?? 1));
        if (left) s.bag[a.item] = left;
        else delete s.bag[a.item];
        changed();
        return 'go';
      }
      case 'giveGear':
        if (!s.gear.includes(a.gear) && !s.party.some((p) => p.gear === a.gear)) s.gear.push(a.gear);
        changed();
        return 'go';
      case 'giveRune':
        s.runes.push(a.rune);
        changed();
        return 'go';
      case 'heroJoin':
        if (!s.party.some((p) => p.id === a.hero)) s.party.push(newHeroProgress(a.hero, clampLevel(a.hero, a.level ?? partyLevel(s))));
        changed();
        return 'go';
      case 'heroLeave':
        s.party = s.party.filter((p) => p.id !== a.hero);
        changed();
        return 'go';
      case 'guestJoin':
        // a guest still in the seat goes home first, with the gear it was given
        if (s.guest) sendGuestHome(s);
        s.guest = newHeroProgress(a.hero, clampLevel(a.hero, a.level ?? partyLevel(s)));
        s.flags[guestFlag(a.hero, 'joined')] = true;
        s.flags[guestFlag(a.hero, 'left')] = false;
        changed();
        return 'go';
      case 'setHeroArt':
        s.heroArt[a.hero] = a.art;
        changed();
        return 'go';
      case 'equipAbility': {
        const p = s.party.find((x) => x.id === a.hero);
        const def = p ? getHero(a.hero) : undefined;
        const list = p && def ? equipLearned(def, p, a.ability) : null;
        if (p && list) p.equipped = list;
        changed();
        return 'go';
      }
      case 'guestLeave':
        sendGuestHome(s);
        changed();
        return 'go';
      case 'setStage':
        s.vars[`stage:${a.map}`] = a.stage;
        changed();
        return 'go';
      case 'rest':
        restParty(s);
        changed();
        return 'go';
      case 'wait':
        await h.wait(a.ms);
        return 'go';
      case 'illustration':
        await h.illustration(a.id);
        return 'go';
      case 'chapterCard': {
        const ch = c.manifest.chapters?.[a.chapter - 1];
        if (!ch) return 'go';
        s.chapter = Math.max(s.chapter ?? 1, a.chapter); // a chapter never goes backwards
        changed();
        await h.chapterCard?.({ title: ch.title, levelCap: ch.levelCap });
        return 'go';
      }
      case 'ending':
        await h.ending?.();
        return 'stop';
      case 'run': {
        const ev = c.events.find((e) => e.id === a.event);
        return ev ? this.runActions(ev.actions, depth + 1) : 'go';
      }
      case 'moveEntity':
        if (h.field) {
          // The map the event runs on, taken before the walk. Where the entity ends up is remembered in the session, so it is
          // still there when the map is entered again, and in a save (Q-4).
          const map = s.position.map;
          const placed = await h.field.moveEntity(a.entity, a.path);
          if (placed) rememberEntity(s, map, a.entity, placed);
        }
        return 'go';
      case 'faceEntity':
        h.field?.faceEntity(a.entity, a.facing);
        return 'go';
      case 'warp': {
        if (!h.field) return 'go';
        const spot = a.spot ? c.maps[a.map].spots[a.spot] : undefined;
        const at = spot ?? a.at ?? { x: s.position.x, y: s.position.y };
        await h.field.warp(a.map, at.x, at.y, a.facing ?? spot?.facing);
        return 'go';
      }
      case 'save':
        if (h.field) await h.field.save(a.slot);
        return 'go';
      case 'service':
        if (h.field) await h.field.openService(a.service);
        return 'go';
      case 'startBattle':
        if (h.field) {
          h.field.startBattle(a.encounter);
          return 'stop';
        }
        return 'go';
      case 'objectAnim':
        if (h.field?.playObjectAnim) await h.field.playObjectAnim(a.entity, a.strips, a.ms);
        return 'go';
      case 'spawnWave':
        if (h.battle) await h.battle.spawnWave(a.wave);
        return 'go';
      case 'defeatTag':
        if (h.battle) await h.battle.defeatTag(a.tag);
        return 'go';
      case 'appear':
        if (h.battle?.appear) await h.battle.appear(a.tag, a.ms, a.frame);
        return 'go';
      case 'stage':
        if (h.battle?.stage) await h.battle.stage(a.moves);
        return 'go';
    }
  }
}

function clampLevel(heroId: string, level: number): number {
  const max = campaign().heroes[heroId]?.growth.length ?? level;
  return Math.max(1, Math.min(level, max));
}
