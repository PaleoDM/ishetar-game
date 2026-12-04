import Phaser from 'phaser';
import { NATIVE_WIDTH } from '../../config';
import { isUntilBroken } from '../../campaign';
import { input, type Action } from '../../platform/input';
import { BATTLE_FEET_Y, BATTLE_SPRITE_SIZE, battleFrameIndex, type BattleFrame } from '../../art/keys';
import { CUT_SHADOW_KEY } from '../../art/backdrops';
import { FX_AURA_KEY } from '../../art/fx';
import { PixelText, StatBar, UiColor, UiWindow, addText } from '../../ui';
import { demoCutaways } from '../battle/cutawayBridge';
import { settings } from '../settings';
import { textOf } from '../text';
import { onQaSettleScene } from '../../platform/qa';
import { CUTAWAY_DONE, type CutawayCombatant, type CutawayRequest } from './cutawayContract';
import { SceneKey } from './keys';

/**
 * ATTACK CUTAWAY (D-009, D-043, D-060). Shows an already-resolved action, Shining Force II style:
 * the two fighters on a stage, the strike or spell, the hit. Every word the player reads goes
 * through the one message box at the bottom, in order: who acts, the roll, the outcome, a KO.
 * No floating or popping text over the playfield (D-060); flashes, shakes and FX are not text.
 * Never changes game state. Emits CUTAWAY_DONE on game.events and stops itself.
 * Once the result is up it WAITS (blinking down-arrow) for A, B or a tap, unless
 * the autoMessages setting is on, in which case it closes about 1.2 s later.
 * Promoted from the prototype (D-063); every texture key and name now arrives in the request.
 *   During the animation: B or a tap fast-forwards to the result (then still waits); A plays at 2x.
 * Launched without a request (?scene=cutaway) it plays a demo playlist built from the active
 * campaign; closing a case goes to the next.
 */

type Side = 'left' | 'right';

interface Fighter {
  side: Side;
  c: CutawayCombatant;
  spr: Phaser.GameObjects.Sprite;
  shadow: Phaser.GameObjects.Image;
  home: number;
  idle: boolean;
  body: { x: number; y: number; top: number };
  bar?: StatBar;
  hpText?: PixelText;
}

const GROUND_Y = 137; // feet line on screen
const SPR_Y = GROUND_Y - BATTLE_FEET_Y; // battle frames (96x96) stand on y = BATTLE_FEET_Y
const HOME: Record<Side, number> = { left: 12, right: 148 };
const STRIKE: Record<Side, number> = { left: 84, right: 76 }; // where an attacker on this side lunges to
const CHAR_MS = 13;
const AUTO_CLOSE_MS = 1200;
/** The one message box: three rows that scroll up as new lines arrive. */
const BOX = { x: 4, y: 178, w: 248, h: 44 };
const ROW_X = BOX.x + 7;
const ROW_Y = BOX.y + 6;
const ROW_H = 11;
const ROWS = 3;
const BOX_CHARS = Math.floor((BOX.w - 14 + 1) / 6);

type Seg = { text: string; color?: number };
interface Row {
  texts: PixelText[];
  extra: Phaser.GameObjects.GameObject[];
  /** QA only: show the whole row, or put the typed part back (the row keeps typing on its own timer meanwhile). */
  settle: () => void;
  restore: () => void;
}

export class CutawayScene extends Phaser.Scene {
  private req!: CutawayRequest;
  private demo = false;
  private demoIndex = 0;
  private stage!: Phaser.GameObjects.Container;
  private fighters: Fighter[] = [];
  private done = false;
  private skipping = false;
  private sped = false;
  private ended = false;
  private waiting = false;
  private closing = false;
  private offInput?: () => void;
  private idleTick = 0;
  private rows: Row[] = [];
  private playlist: { caption: string; req: CutawayRequest }[] = [];

  constructor() {
    super(SceneKey.Cutaway);
  }

  create(data?: Partial<CutawayRequest>): void {
    // QA only (src/platform/qa.ts): for a screenshot every row already queued is typed out whole, so how far the text had got when the
    // harness looked never shows; thawing puts each row back where its timer had it.
    onQaSettleScene(this, () => {
      for (const r of this.rows) r.settle();
      return () => {
        for (const r of this.rows) r.restore();
      };
    });
    this.scene.bringToTop();
    this.cameras.main.setBackgroundColor(0x101028);
    this.demo = !(data && data.left && data.right && data.outcome && data.ability);
    this.done = false;
    this.offInput = input.onPress((a) => this.onPress(a));
    const onTap = () => this.onTap();
    this.input.on(Phaser.Input.Events.POINTER_DOWN, onTap);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.offInput?.();
      this.offInput = undefined;
      this.input.off(Phaser.Input.Events.POINTER_DOWN, onTap);
    });
    if (this.demo) {
      this.playlist = demoCutaways();
      this.demoIndex = 0;
      this.play(this.playlist[0].req);
    } else this.play(data as CutawayRequest);
  }

  // ---------------------------------------------------------------- input / lifecycle

  private onPress(a: Action) {
    if (this.done || this.closing) return;
    if (this.waiting) {
      if (a === 'confirm' || a === 'cancel') this.close();
      return;
    }
    if (a === 'cancel') this.skip();
    else if (a === 'confirm') {
      if (this.demo) this.nextDemo();
      else if (!this.sped) {
        this.sped = true;
        this.setSpeed(2);
      }
    }
  }

  private onTap() {
    if (this.done || this.closing) return;
    if (this.waiting) this.close();
    else this.skip();
  }

  private setSpeed(s: number) {
    this.time.timeScale = s;
    this.tweens.timeScale = s;
  }

  /** Fast-forward everything to the end state. */
  private skip() {
    if (this.skipping) return;
    this.skipping = true;
    this.cameras.main.resetFX();
    this.setSpeed(40);
  }

  private nextDemo() {
    this.demoIndex = (this.demoIndex + 1) % this.playlist.length;
    this.play(this.playlist[this.demoIndex].req);
  }

  /** The result is fully shown: wait for a press (or auto-close if the player turned that on). */
  private settle() {
    if (this.ended) return;
    this.ended = true;
    this.setSpeed(1);
    this.skipping = false;
    if (settings.get().autoMessages) {
      this.time.delayedCall(AUTO_CLOSE_MS, () => this.close());
      return;
    }
    this.waiting = true;
    // Blinking down-arrow at the end of the message line.
    const g = this.add2(this.add.graphics());
    g.fillStyle(0x080820).fillRect(-1, -1, 7, 2).fillRect(0, 1, 5, 1).fillRect(1, 2, 3, 1).fillRect(2, 3, 1, 1);
    g.fillStyle(UiColor.gold).fillRect(0, 0, 5, 1).fillRect(1, 1, 3, 1).fillRect(2, 2, 1, 1);
    g.setPosition(BOX.x + BOX.w - 11, BOX.y + BOX.h - 8);
    let on = true;
    this.time.addEvent({ delay: 280, loop: true, callback: () => g.setVisible((on = !on)) });
  }

  private close() {
    if (this.closing || this.done) return;
    this.closing = true;
    this.waiting = false;
    if (this.demo) {
      this.time.delayedCall(80, () => this.nextDemo());
      return;
    }
    this.cameras.main.fadeOut(140, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => {
      if (this.done) return;
      this.done = true;
      this.game.events.emit(CUTAWAY_DONE);
      this.scene.stop();
    });
  }

  // ---------------------------------------------------------------- stage

  private reset() {
    this.time.removeAllEvents();
    this.tweens.killAll();
    this.setSpeed(1);
    this.skipping = false;
    this.sped = false;
    this.ended = false;
    this.waiting = false;
    this.closing = false;
    this.cameras.main.resetFX();
    this.stage?.destroy();
    this.stage = this.add.container(0, 0);
    this.fighters = [];
  }

  private add2<T extends Phaser.GameObjects.GameObject>(o: T): T {
    this.stage.add(o);
    return o;
  }

  private buildStage(r: CutawayRequest, solo: Side | null) {
    this.add2(this.add.image(0, 0, r.backdrop.key).setOrigin(0));
    this.add2(this.add.image(0, 112, r.backdrop.ground).setOrigin(0));
    this.add2(this.add.rectangle(0, 160, NATIVE_WIDTH, 64, 0x101028).setOrigin(0));

    for (const side of ['left', 'right'] as Side[]) {
      const c = side === 'left' ? r.left : r.right;
      // A single figure stands on the side it faces from (heroes left, monsters right).
      if (solo && side !== solo) continue;
      const home = HOME[side];
      // A figure on the other side from its own (an ally being healed stands opposite its healer) is mirrored to face in.
      const turned = (side === 'left') !== (c.side === 'hero');
      const body = turned ? { ...c.body, x: BATTLE_SPRITE_SIZE - c.body.x } : c.body;
      const shadow = this.add2(this.add.image(home + body.x, GROUND_Y - 1, CUT_SHADOW_KEY).setOrigin(0.5, 0.5));
      const spr = this.add2(this.add.sprite(home, SPR_Y, c.battleKey, battleFrameIndex('idle0')).setOrigin(0).setFlipX(turned));
      if (c.hpBefore <= 0) spr.setAlpha(0.35);
      this.fighters.push({ side, c, spr, shadow, home, idle: true, body });
    }

    // Stats panels.
    for (const f of this.fighters) {
      const x = f.side === 'left' ? 4 : 130;
      this.add2(new UiWindow(this, x, 141, 122, 34));
      this.add2(addText(this, x + 7, 147, f.c.name, { color: UiColor.gold }));
      this.add2(addText(this, x + 7, 159, 'HP', { color: UiColor.gray }));
      f.bar = this.add2(new StatBar(this, x + 23, 161, 56, f.c.hpBefore, f.c.maxHp));
      f.hpText = this.add2(addText(this, x + 115, 159, '', { align: 'right' }));
      this.setHp(f, f.c.hpBefore);
    }
  }

  private setHp(f: Fighter, v: number) {
    const hp = Math.max(0, Math.round(v));
    f.hpText?.setText(`${hp}/${f.c.maxHp}`).setColor(hp / f.c.maxHp <= 0.25 ? UiColor.red : UiColor.white);
    f.bar?.setValue(hp, false);
  }

  // ---------------------------------------------------------------- the show

  private play(r: CutawayRequest) {
    this.reset();
    this.req = r;
    const same = r.left.name === r.right.name && r.left.battleKey === r.right.battleKey;
    const solo: Side | null = same ? (r.left.side === 'hero' ? 'left' : 'right') : null;
    this.buildStage(r, solo);
    if (!this.skipping) this.cameras.main.fadeIn(160, 0, 0, 0);

    const attacker = solo ? this.fighters[0] : this.fighters.find((f) => f.side === r.attackerSide)!;
    const defender = solo ? this.fighters[0] : this.fighters.find((f) => f.side !== r.attackerSide)!;

    // The message box (the only text channel), plus the demo's caption.
    this.add2(new UiWindow(this, BOX.x, BOX.y, BOX.w, BOX.h));
    this.rows = [];
    if (this.demo) {
      const d = this.playlist[this.demoIndex];
      this.add2(addText(this, 4, 4, `${this.demoIndex + 1}/${this.playlist.length} ${d.caption}`, { color: UiColor.gold }));
      this.add2(addText(this, 4, 14, 'A next  B skip', { color: UiColor.gray }));
    }

    // Idle breathing for anyone not acting.
    this.idleTick = 0;
    this.time.addEvent({
      delay: 320,
      loop: true,
      callback: () => {
        this.idleTick ^= 1;
        for (const f of this.fighters) if (f.idle) f.spr.setFrame(battleFrameIndex(this.idleTick ? 'idle1' : 'idle0'));
      },
    });

    const o = r.outcome;
    const kind = r.ability.kind;
    let impact: number;
    if (kind === 'attack') impact = this.scriptAttack(attacker, defender);
    else impact = this.scriptCast(attacker, defender, kind === 'support');

    // Text, in order: who acts, the roll (after the impact), the outcome in words, a KO.
    let t = this.say(0, [{ text: `${attacker.c.name} uses ${r.ability.name}!` }]);
    if (o.rollText) t = this.say(Math.max(t, impact + 60), [{ text: o.rollText }]);
    const res = this.outcomeLine(r, defender);
    t = this.say(Math.max(t + 60, impact + 200), res.segs, res.icon);

    // KO: the defender flashes and fades out, sinking a little, and the box says so.
    let koEnd = 0;
    if (defender.c.hpAfter <= 0 && defender.c.hpBefore > 0 && kind !== 'support') {
      const koAt = Math.max(impact + 520, t - 150);
      koEnd = koAt + 820;
      this.at(koAt, () => {
        defender.idle = false;
        defender.spr.setFrame(battleFrameIndex('hurt'));
        this.flash(defender.spr, 3, 50);
        this.tweens.add({ targets: [defender.spr, defender.shadow], alpha: 0, delay: 320, duration: 460 });
        this.tweens.add({ targets: defender.spr, y: SPR_Y + 5, delay: 320, duration: 460, ease: 'Quad.easeIn' });
      });
      t = this.say(Math.max(t + 120, koAt + 380), [{ text: `${defender.c.name} is knocked out!` }]);
    }

    // Closing line, Shining Force style: experience earned, the amount in gold.
    if (o.xp) t = this.say(t + 120, xpSegs(o.xp));

    // Everything has landed (bar, text, KO fade, attacker home): hold the result.
    const recovered = kind === 'attack' ? 1240 : 1160;
    this.at(Math.max(t + 120, koEnd, recovered), () => this.settle());
  }

  // ---------------------------------------------------------------- the message box

  /** The outcome sentence. Headline words keep their colour: gold for a crit, blue for a save. */
  private outcomeLine(r: CutawayRequest, d: Fighter): { segs: Seg[]; icon?: string } {
    const o = r.outcome;
    const name = d.c.name;
    const cond = o.condition ? conditionText(o.condition) : null;
    if (r.ability.kind === 'support') {
      const gain = d.c.hpAfter - d.c.hpBefore;
      if (d.c.hpBefore <= 0 && d.c.hpAfter > 0) return { segs: [{ text: `${name} is revived with ${d.c.hpAfter} HP!`, color: UiColor.green }] };
      if (gain > 0) return { segs: [{ text: `${name} recovers ${gain} HP.`, color: UiColor.green }] };
      if (o.manaRestored) return { segs: [{ text: `${name} recovers ${o.manaRestored} MP.`, color: UiColor.blue }] };
      if (cond) return { segs: [{ text: `${name} is ${cond.text}.` }], icon: cond.icon };
      if (o.conditionsRemoved?.length) return { segs: [{ text: o.conditionsRemoved.map((condition) => textOf('battle.cond-removed', { name, condition })).join(' ') }] };
      if (o.zoneText) return { segs: [{ text: o.zoneText }] };
      return { segs: [{ text: 'It has no effect.' }] };
    }
    if (o.missed) {
      const rest = o.resultText.replace(/^MISS!?/i, '').trim();
      return { segs: [{ text: rest ? `MISS! ${rest}` : 'MISS!' }] };
    }
    const spell = r.ability.kind === 'spell';
    const head: Seg = spell
      ? o.saved
        ? { text: 'Saved!', color: UiColor.blue }
        : { text: 'Failed!' }
      : o.crit
        ? { text: 'CRITICAL HIT!', color: UiColor.gold }
        : { text: 'HIT!' };
    const applied = cond ? ` and is ${cond.text}` : '';
    const rest = o.damage > 0 ? ` ${name} takes ${o.damage} damage${applied}.` : cond ? ` ${name} is ${cond.text}.` : ' No damage.';
    return { segs: [head, { text: rest }], icon: cond?.icon };
  }

  /**
   * Queue a message: word-wrapped into rows, each row typed out in turn (scrolling the box when
   * it is full). Returns the time the last row finishes, so the next message can follow it.
   */
  private say(at: number, segs: Seg[], icon?: string): number {
    const rows = wrapSegs(segs, icon ? BOX_CHARS - 2 : BOX_CHARS);
    let t = at;
    rows.forEach((row, i) => {
      const icn = i === rows.length - 1 ? icon : undefined;
      this.at(t, () => this.typeRow(row, icn));
      t += row.reduce((n, sg) => n + sg.text.length, 0) * CHAR_MS + 50;
    });
    return t;
  }

  private typeRow(row: Seg[], icon?: string) {
    if (this.rows.length >= ROWS) {
      const old = this.rows.shift()!;
      for (const o of [...old.texts, ...old.extra]) o.destroy();
      for (const r of this.rows) for (const o of [...r.texts, ...r.extra]) (o as unknown as { y: number }).y -= ROW_H;
    }
    const y = ROW_Y + this.rows.length * ROW_H;
    let x = ROW_X;
    const texts = row.map((sg) => {
      const pt = this.add2(addText(this, x, y, '', { color: sg.color ?? UiColor.white }));
      x += sg.text.length * 6;
      return pt;
    });
    const total = row.reduce((n, sg) => n + sg.text.length, 0);
    let shown = 0;
    const reveal = (upTo = shown) => {
      let left = upTo;
      row.forEach((sg, i) => {
        const n = Math.max(0, Math.min(sg.text.length, left));
        texts[i].setText(sg.text.slice(0, n));
        left -= sg.text.length;
      });
    };
    const entry: Row = { texts, extra: [], settle: () => reveal(total), restore: () => reveal() };
    this.rows.push(entry);
    if (total > 0)
      this.time.addEvent({
        delay: CHAR_MS,
        repeat: total - 1,
        callback: () => {
          shown++;
          reveal();
          if (shown >= total && icon) entry.extra.push(this.add2(this.add.image(x + 2, y, icon).setOrigin(0)));
        },
      });
  }

  /** Melee: windup, lunge, swing, slash on the defender. Returns the impact time. */
  private scriptAttack(a: Fighter, d: Fighter): number {
    const o = this.req.outcome;
    const away = d.side === 'left' ? -1 : 1;
    const IMPACT = 610;
    this.at(300, () => {
      a.idle = false;
      this.frame(a, 'attack0');
    });
    this.at(470, () => {
      this.stage.bringToTop(a.spr);
      this.tweens.add({ targets: a.spr, x: STRIKE[a.side], duration: 120, ease: 'Cubic.easeIn' });
      this.tweens.add({ targets: a.shadow, x: STRIKE[a.side] + a.body.x, duration: 120, ease: 'Cubic.easeIn' });
    });
    this.at(560, () => this.frame(a, 'attack1'));
    this.at(IMPACT + 30, () => this.frame(a, 'attack2'));
    if (this.req.ability.fx) this.fx(this.req.ability.fx.key, d, IMPACT - 20, 55, this.req.ability.fx.size);
    if (o.missed) this.dodge(d, away, IMPACT - 80);
    else this.hit(d, IMPACT, o.crit, false);
    // recover
    this.at(1000, () => {
      this.frame(a, 'idle0');
      this.tweens.add({ targets: a.spr, x: a.home, duration: 230, ease: 'Quad.easeOut' });
      this.tweens.add({ targets: a.shadow, x: a.home + a.body.x, duration: 230, ease: 'Quad.easeOut', onComplete: () => (a.idle = true) });
    });
    return IMPACT;
  }

  /** Spells and support: cast, FX on the target, then the effect. Returns the impact time. */
  private scriptCast(a: Fighter, d: Fighter, support: boolean): number {
    const r = this.req;
    const o = r.outcome;
    const IMPACT = 830;
    this.at(280, () => {
      a.idle = false;
      this.frame(a, 'cast0');
    });
    this.at(600, () => this.frame(a, 'cast1'));
    if (support) {
      if (r.ability.fx) {
        // the ability's own effect in place of the plain aura (Spirit Guardians' circling spirits)
        this.fx(r.ability.fx.key, d, 660, 90, r.ability.fx.size);
      } else {
        this.fx(FX_AURA_KEY, d, 660, 90, 32);
        this.fx(FX_AURA_KEY, d, 1020, 90, 32);
      }
      const gain = d.c.hpAfter - d.c.hpBefore;
      this.at(IMPACT, () => {
        if (gain > 0) {
          this.drain(d, d.c.hpBefore, d.c.hpAfter, 480);
          if (d.c.hpBefore <= 0) this.tweens.add({ targets: d.spr, alpha: 1, duration: 300 });
        }
        this.flash(d.spr, 1, 70);
      });
    } else {
      if (r.ability.fx) this.fx(r.ability.fx.key, d, 700, 70, r.ability.fx.size);
      if (o.missed) this.dodge(d, d.side === 'left' ? -1 : 1, IMPACT - 80);
      else this.hit(d, IMPACT, o.crit, !!o.saved);
    }
    this.at(1150, () => {
      this.frame(a, 'idle0');
      a.idle = true;
    });
    return IMPACT;
  }

  // ---------------------------------------------------------------- beats

  private hit(d: Fighter, t: number, crit: boolean, saved: boolean) {
    const away = d.side === 'left' ? -1 : 1;
    this.at(t, () => {
      d.idle = false;
      if (saved) {
        // braces: holds the stance, a short push and a single flash
        this.frame(d, 'idle0');
        this.flash(d.spr, 1, 60);
        this.shake(d, [away * 2, away, 0]);
      } else {
        this.frame(d, 'hurt');
        this.flash(d.spr, crit ? 3 : 2, 45);
        this.shake(d, crit ? [away * 4, -away * 2, away * 3, -away, away * 2, 0] : [away * 2, -away, away * 2, -away, 0]);
        if (crit && !this.skipping) {
          this.cameras.main.shake(260, 0.014);
          this.cameras.main.flash(120, 255, 255, 255);
        }
      }
      this.drain(d, d.c.hpBefore, d.c.hpAfter, 520, 50);
    });
    if (d.c.hpAfter > 0)
      this.at(t + 480, () => {
        this.frame(d, 'idle0');
        d.idle = true;
      });
  }

  /** Miss: the defender sidesteps away, blinking, then steps back in. */
  private dodge(d: Fighter, away: number, t: number) {
    this.at(t, () => {
      d.idle = false;
      this.tweens.add({ targets: [d.spr], x: d.home + away * 20, duration: 110, ease: 'Quad.easeOut' });
      this.tweens.add({ targets: [d.shadow], x: d.home + d.body.x + away * 20, duration: 110, ease: 'Quad.easeOut' });
      for (let i = 0; i < 4; i++) this.at(i * 55, () => d.spr.setAlpha(i % 2 ? 1 : 0.25));
    });
    this.at(t + 470, () => {
      this.tweens.add({ targets: [d.spr], x: d.home, duration: 200, ease: 'Quad.easeInOut' });
      this.tweens.add({ targets: [d.shadow], x: d.home + d.body.x, duration: 200, ease: 'Quad.easeInOut', onComplete: () => (d.idle = true) });
    });
  }

  private frame(f: Fighter, fr: BattleFrame) {
    f.spr.setFrame(battleFrameIndex(fr));
  }

  /** Schedule ms from now (from the start when called while building the script). */
  private at(ms: number, fn: () => void) {
    this.time.delayedCall(ms, fn);
  }

  private fx(key: string, d: Fighter, t: number, frameMs: number, sizeOverride?: number) {
    const size = sizeOverride ?? 32;
    this.at(t, () => {
      const cx = d.spr.x + d.body.x;
      const cy = SPR_Y + d.body.y;
      const s = this.add2(this.add.sprite(Math.round(cx - size / 2), Math.round(cy - size / 2), key, 0).setOrigin(0));
      for (let i = 1; i < 4; i++) this.at(i * frameMs, () => s.setFrame(i));
      this.at(4 * frameMs, () => s.destroy());
    });
  }

  private flash(spr: Phaser.GameObjects.Sprite, times: number, ms: number) {
    for (let i = 0; i < times; i++) {
      this.time.delayedCall(i * ms * 2, () => spr.setTint(0xffffff).setTintMode(Phaser.TintModes.FILL));
      this.time.delayedCall(i * ms * 2 + ms, () => spr.clearTint().setTintMode(Phaser.TintModes.MULTIPLY));
    }
  }

  private shake(f: Fighter, offsets: number[]) {
    const base = f.spr.x;
    offsets.forEach((o, i) => this.time.delayedCall(i * 35, () => f.spr.setX(base + o)));
    this.time.delayedCall(offsets.length * 35, () => f.spr.setX(base));
  }

  private drain(f: Fighter, from: number, to: number, ms: number, delay = 0) {
    if (from === to) return;
    const p = { v: from };
    this.tweens.add({ targets: p, v: to, duration: ms, delay, ease: 'Linear', onUpdate: () => this.setHp(f, p.v), onComplete: () => this.setHp(f, to) });
  }
}

/** "Wren: +5 hit +4 MP XP" -> every "+5 hit" gain in gold. */
function xpSegs(xp: string): Seg[] {
  const segs: Seg[] = [];
  let at = 0;
  for (const m of xp.matchAll(/\+\d+ [A-Za-z-]+/g)) {
    if (m.index > at) segs.push({ text: xp.slice(at, m.index) });
    segs.push({ text: m[0], color: UiColor.gold });
    at = m.index + m[0].length;
  }
  if (at < xp.length) segs.push({ text: xp.slice(at) });
  return segs.length ? segs : [{ text: xp }];
}

/** { name: "Slowed", turns: 2 } -> { text: "Slowed (2 turns)", icon }. */
function conditionText(c: NonNullable<CutawayRequest['outcome']['condition']>): { text: string; icon?: string } {
  const text = c.turns > 0 && !isUntilBroken(c.turns) ? `${c.name} (${c.turns} ${c.turns === 1 ? 'turn' : 'turns'})` : c.name; // until broken: no count
  return { text, icon: c.iconKey || undefined };
}

/** Word-wrap coloured segments into rows of at most `width` characters, keeping each char's colour. */
function wrapSegs(segs: Seg[], width: number): Seg[][] {
  const chars: { ch: string; color?: number }[] = [];
  for (const sg of segs) for (const ch of sg.text) chars.push({ ch, color: sg.color });
  const rows: { ch: string; color?: number }[][] = [];
  let i = 0;
  while (i < chars.length) {
    while (i < chars.length && chars[i].ch === ' ') i++;
    if (i >= chars.length) break;
    let end = Math.min(chars.length, i + width);
    if (end < chars.length) {
      let brk = end;
      while (brk > i && chars[brk].ch !== ' ') brk--;
      if (brk > i) end = brk;
    }
    rows.push(chars.slice(i, end));
    i = end;
  }
  return rows.map((row) => {
    const out: Seg[] = [];
    for (const c of row) {
      const last = out[out.length - 1];
      if (last && last.color === c.color) last.text += c.ch;
      else out.push({ text: c.ch, color: c.color });
    }
    return out;
  });
}
