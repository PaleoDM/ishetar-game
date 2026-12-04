import Phaser from 'phaser';
import { NATIVE_WIDTH } from '../config';
import { PORTRAIT_FACE } from '../art/keys';
import { StatBar, UiColor, addText, addWindow } from '../ui';
import { onQaSettleScene } from '../platform/qa';
import { xpToNext } from '../campaign';
import { planXpBar, xpMaxOf, type XpState } from './xpbar';
import { queueFit, stripQueue, twoRowStrip } from './strip';
import { PARTY_SLOTS, hudBus, seatCards, type HudCondition, type HudPartyMember, type HudState, type HudTurnEntry } from './bus';

/**
 * COMPANION PANEL: header (location, or turn order in battle) over a 3 x 2 grid of party cards.
 * A 256 x H native-px game of its own. H is 112 on desktop and fills the space above the controls
 * on phones (96..320), so the layout is computed from `scale.height` on one fixed grid:
 *
 *   4 px outer margin, 4 px gaps, 3 columns of 80 px cards.
 *   Header: 20 px (compact) / 24 px (roomy) / 48 px (battle: the turn strip's two rows, on phones and on desktop whenever the
 *   panel fits them over two rows of cards, D-233; a shorter panel falls back to one row of faces).
 *   Cards fill the remaining height (capped); any extra is shared equally between the gaps.
 *
 * Roomy card (height >= 72): 32 px portrait + name / level / conditions, a divider, then labelled
 * HP, MP and XP rows, each a value line over a full-width bar. The block is centred vertically.
 * Compact card: 16 px portrait + name / level on one line, then HP and MP rows (bar + numbers).
 * XP is on every card of the panel or on none (the user, 2026-12-02, D-252). Without it, a hero earning less for being ahead
 * of the party (D-249) shows it on the level, "Lv3-" in orange, on every kind of card.
 */

const M = 4; // outer margin
const G = 4; // gap
const COLS = 3;
const CARD_W = Math.floor((NATIVE_WIDTH - 2 * M - (COLS - 1) * G) / COLS); // 80
const CARD_MAX_H = 112;

// The roomy card's measures (see roomyCard).
const CARD_ROW = 16; // value line (8) + 3 + bar (5)
const CARD_COMFORT = 12; // minimum breathing room left over, top + bottom combined
const CARD_COND = 11;

/** The height the roomy card's name, conditions and HP / MP rows take, without XP. */
const roomyNeed = (m: HudPartyMember, conds: boolean): number => LINE + 5 + (m.maxMana > 0 ? 2 : 1) * CARD_ROW - 3 + (conds ? CARD_COND : 0);

/**
 * XP shows on every card of the panel or on none (D-252): only when every card has comfortable room for it. In battle the room
 * for a row of conditions is kept whether or not anyone has one yet, so XP doesn't come and go as conditions do.
 */
function panelShowsXp(h: number, party: HudPartyMember[], battle: boolean): boolean {
  return party.every((m) => m.xp === undefined || roomyNeed(m, battle || (!m.knockedOut && m.conditions.length > 0)) + CARD_ROW + CARD_COMFORT <= h);
}
const PAD = 6; // inner padding of a card
const LINE = 8; // font cell height
const SIDE_COLOR = { hero: 0x3a68d8, monster: 0xc84848 } as const;
/** The roomy battle header: the turn strip's two rows (see buildStrip). */
const STRIP_H = 48;
/** A face chip: a 16 px face in an 18 px frame. Chips sit 21 px apart, a 3 px gap, so the faces don't look crammed (D-233). */
const CHIP = 18;
const QUEUE_PITCH = 21;
/** The shortest party card (the compact one): the two-row strip goes in only with room for two rows of these under it. */
const MIN_CARD_H = 38;

interface PanelData {
  mode: HudState['mode'];
  title: string;
  subtitle?: string;
  round?: number;
  order: HudTurnEntry[];
  party: HudPartyMember[];
  labels?: HudState['labels'];
}

interface Hit {
  x: number;
  y: number;
  w: number;
  h: number;
  id: string;
  flash: Phaser.GameObjects.Rectangle;
}

type Adder = <T extends Phaser.GameObjects.GameObject>(o: T) => T;

export class HudScene extends Phaser.Scene {
  /** What each party card's XP bar last showed (by unit id), so the next publish can animate from it. */
  private xpShown = new Map<string, XpState>();
  /** What the previous build showed: the bars animate from this. */
  private xpPrev = new Map<string, XpState>();
  private objs: Phaser.GameObjects.GameObject[] = [];
  private pulsers: Phaser.GameObjects.GameObject[] = [];
  private hits: Hit[] = [];
  private sig = '';
  private unsub: (() => void) | null = null;
  private qaFrozen = false;
  /** The round the strip showed last, so a new one can flash. */
  private lastRound: number | undefined;

  constructor() {
    super('Hud');
  }

  create(): void {
    this.cameras.main.setBackgroundColor(0x0e0c1a);
    this.unsub = hudBus.subscribe(() => this.refresh());
    // The party provider has no change notification, so outside battle the panel re-reads it.
    this.time.addEvent({ delay: 250, loop: true, callback: () => this.refresh() });
    const onResize = () => this.refresh(true);
    this.scale.on(Phaser.Scale.Events.RESIZE, onResize);
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => this.onTap(p));
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.unsub?.();
      this.scale.off(Phaser.Scale.Events.RESIZE, onResize);
      this.input.off('pointerdown');
    });
    // QA only (src/platform/qa.ts): this panel is a second game, so the harness settles it here: the gold pulse held at full, the clock paused.
    onQaSettleScene(this, () => {
      this.qaFrozen = true;
      for (const p of this.pulsers) (p as Phaser.GameObjects.Rectangle).setAlpha(1);
      this.time.paused = true;
      this.tweens.paused = true;
      return () => {
        this.qaFrozen = false;
        this.time.paused = false;
        this.tweens.paused = false;
      };
    });
    this.refresh(true);
  }

  update(time: number): void {
    if (this.qaFrozen) return;
    const a = 0.55 + 0.45 * Math.sin(time / 260);
    for (const p of this.pulsers) (p as Phaser.GameObjects.Rectangle).setAlpha(a);
  }

  // ---------------------------------------------------------------- data

  private current(): PanelData {
    const s = hudBus.get();
    const party = s.mode === 'other' ? [] : hudBus.currentParty().slice(0, PARTY_SLOTS);
    if (s.mode === 'other') return { mode: s.mode, title: s.title, subtitle: s.subtitle, order: [], party: [] };
    if (s.mode === 'battle') return { mode: s.mode, title: s.title, round: s.round, order: s.turnOrder ?? [], party, labels: s.labels };
    return { mode: s.mode, title: s.title, order: [], party };
  }

  private refresh(force = false): void {
    const d = this.current();
    const sig = `${this.scale.height}|${JSON.stringify(d)}`;
    if (!force && sig === this.sig) return;
    this.sig = sig;
    this.build(d);
  }

  // ---------------------------------------------------------------- layout

  private clear(): void {
    this.objs.forEach((o) => o.destroy());
    this.objs = [];
    this.pulsers = [];
    this.hits = [];
  }

  private put<T extends Phaser.GameObjects.GameObject>(o: T): T {
    this.objs.push(o);
    return o;
  }

  private build(d: PanelData): void {
    this.clear();
    if (d.mode !== 'battle') this.lastRound = undefined;
    const H = this.scale.height;
    if (d.mode === 'other') return this.buildIdle(d, H);
    const battle = d.mode === 'battle' && d.order.length > 0;
    const roomy = H >= 2 * 72 + 24 + 2 * M + G;
    const twoRows = battle && twoRowStrip(H, { strip: STRIP_H, minCard: MIN_CARD_H, margin: M, gap: G });
    const headerH = battle ? (twoRows ? STRIP_H : 20) : roomy ? 24 : 20;
    this.buildHeader(d, headerH, battle, twoRows);

    // Cards fill what's left; any height beyond the cap is shared equally between the gaps.
    const free = H - (M + headerH + G) - M;
    const cardH = Math.min(CARD_MAX_H, Math.floor((free - G) / 2));
    const spare = free - G - 2 * cardH;
    const gap = G + Math.floor(spare / 3);
    const top = M + headerH + gap;

    // Remember what this build shows: the next one animates from it. Cleared outside battle, so a new battle never animates.
    const before = this.xpShown;
    this.xpShown = new Map(d.mode === 'battle' ? d.party.map((p) => [p.id, { level: p.level, xp: p.xp ?? 0 }] as const) : []);
    this.xpPrev = before;
    const showXp = panelShowsXp(cardH, d.party, d.mode === 'battle');
    const seats = seatCards(d.party);
    for (let i = 0; i < PARTY_SLOTS; i++) {
      const col = i % COLS;
      const row = Math.floor(i / COLS);
      const x = M + col * (CARD_W + G);
      const y = top + row * (cardH + gap);
      const member = seats.seats[i];
      if (member) this.buildCard(x, y, cardH, member, d.mode === 'battle', showXp);
      // Slots 1-5 are the party; slot 6 is the rotating guest seat (open when no guest travels with you).
      else this.buildEmpty(x, y, cardH, i === PARTY_SLOTS - 1 ? 'GUEST' : 'EMPTY');
    }
  }

  /** Title and save-select screens: no party yet, so one quiet card with the title (and a hint) and nothing else. */
  private buildIdle(d: PanelData, H: number): void {
    const w = NATIVE_WIDTH - 2 * M;
    const h = Math.min(H - 2 * M, d.subtitle ? 44 : 32);
    const y = Math.floor((H - h) / 2);
    this.put(addWindow(this, M, y, w, h));
    const lines = d.subtitle ? 2 : 1;
    const top = y + Math.floor((h - (lines * LINE + (lines - 1) * 5)) / 2);
    this.put(addText(this, NATIVE_WIDTH / 2, top, d.title, { align: 'center', color: UiColor.gold }));
    if (d.subtitle) this.put(addText(this, NATIVE_WIDTH / 2, top + LINE + 5, d.subtitle, { align: 'center', color: UiColor.gray }));
  }

  private buildHeader(d: PanelData, h: number, battle: boolean, roomy: boolean): void {
    this.put(addWindow(this, M, M, NATIVE_WIDTH - 2 * M, h));
    const textY = M + Math.floor((h - LINE) / 2);

    if (!battle) {
      this.put(addText(this, M + PAD + 2, textY, d.title, { color: UiColor.gold }));
      // Five party seats plus the guest seat; the count is the party proper.
      const filled = seatCards(d.party).roster;
      this.put(addText(this, NATIVE_WIDTH - M - PAD - 2, textY, `PARTY ${filled}/${PARTY_SLOTS - 1}`, { color: UiColor.gray, align: 'right' }));
      return;
    }

    this.buildStrip(d, roomy, h);
  }

  /**
   * THE TURN STRIP (D-045, playtest note 13): who acts now, who's next, and the rest of the round in order, each as the unit's own
   * face cut from its map sprite. Units that have acted this round, or are down, leave the strip, so it reads from now to the round's
   * end; a dim "R2" closes the queue (the next round is rolled afresh). A new round refills it and flashes the round box.
   *
   *   two rows (48 px; phones, and desktop when it fits, D-233):
   *                            [ROUND]  [face] Lyra          [face] Imp B
   *                            [  1  ]         NOW                  NEXT
   *                            [f] [f] [f] [f] [f] [f] [f] [f] [f] [f]  R2
   *   one row (20 px, only a panel too short for two rows): R1 [now] [next] [f] [f] [f] [f] +2  (faces only: the gold pulse is
   *                            NOW and the gold corner is NEXT; the names were too cramped to read, D-233)
   *
   * Tapping a chip looks at that unit on the map, like tapping a party card.
   */
  private buildStrip(d: PanelData, roomy: boolean, h: number): void {
    const L = d.labels ?? { round: 'ROUND', now: 'NOW', next: 'NEXT', nextRound: 'R{n}' };
    const { now, next, rest: after } = stripQueue(d.order);
    const round = d.round ?? 1;
    const flash = this.lastRound !== undefined && this.lastRound !== round;
    this.lastRound = round;
    const endMark = L.nextRound.split('{n}').join(String(round + 1));
    // NOW and NEXT: the unit's face, its name, and what it is (the same in every layout, note 53). `chipY` is the face's top.
    const named = (x: number, chipY: number, e: HudTurnEntry, caption: string, isNow: boolean, width: number, tight = false) => {
      this.chip(x, chipY, e, isNow, !isNow);
      const name = e.concealed ? '???' : e.name;
      this.put(addText(this, x + CHIP + 4, chipY + (tight ? 0 : 1), fitName(name, width), { color: isNow ? UiColor.gold : UiColor.white }).setDepth(1002));
      this.put(addText(this, x + CHIP + 4, chipY + (tight ? 9 : 10), caption, { color: isNow ? UiColor.gold : UiColor.gray }).setDepth(1002));
    };
    if (!roomy) {
      // one row, faces only (a panel too short for the two rows)
      const y = M + Math.floor((h - CHIP) / 2) + 1;
      const rx = M + PAD;
      this.put(addText(this, rx, M + Math.floor((h - LINE) / 2), L.nextRound.split('{n}').join(String(round)), { color: UiColor.gold }));
      if (flash) this.flashBox(rx - 2, M + 2, 16, h - 4);
      const row = [now, next, ...after].filter((e): e is HudTurnEntry => !!e);
      const x0 = rx + 18;
      const max = queueFit(x0, { width: NATIVE_WIDTH, margin: M, pad: PAD, endRoom: 14, pitch: QUEUE_PITCH });
      row.slice(0, max).forEach((e, i) => this.chip(x0 + i * QUEUE_PITCH, y, e, e === now, e === next));
      const more = row.length - max;
      const ex = x0 + Math.min(max, row.length) * QUEUE_PITCH + 4;
      if (more <= 0) this.put(this.add.rectangle(ex - 3, y + 2, 1, CHIP - 4, UiColor.dim).setOrigin(0).setDepth(1002));
      this.put(addText(this, ex, M + Math.floor((h - LINE) / 2), more > 0 ? `+${more}` : endMark, { color: more > 0 ? UiColor.gray : UiColor.dim }));
      return;
    }
    // roomy: the round box, NOW and NEXT with their names, then the rest of the round
    const top = M + 4;
    const boxX = M + PAD - 1;
    const boxW = 34;
    this.put(this.add.rectangle(boxX, top, boxW, CHIP, 0x101848).setOrigin(0).setStrokeStyle(1, 0x5a5870).setDepth(1001));
    this.put(addText(this, boxX + boxW / 2, top + 1, L.round, { align: 'center', color: UiColor.gray }).setDepth(1002));
    this.put(addText(this, boxX + boxW / 2, top + 10, String(round), { align: 'center', color: UiColor.gold }).setDepth(1002));
    if (flash) this.flashBox(boxX, top, boxW, CHIP);
    const nowX = boxX + boxW + 6;
    const nextX = 148;
    if (now) named(nowX, top, now, L.now, true, nextX - nowX - CHIP - 10);
    if (next) named(nextX, top, next, L.next, false, NATIVE_WIDTH - M - PAD - nextX - CHIP - 4);
    // the rest of the round, in order
    const rowY = top + CHIP + 4;
    const x0 = M + PAD - 1;
    const max = queueFit(x0, { width: NATIVE_WIDTH, margin: M, pad: PAD, endRoom: 14, pitch: QUEUE_PITCH });
    after.slice(0, max).forEach((e, i) => this.chip(x0 + i * QUEUE_PITCH, rowY, e, false, false));
    const more = after.length - max;
    const ex = x0 + Math.min(max, after.length) * QUEUE_PITCH + 3;
    if (more > 0) this.put(addText(this, ex, rowY + 5, `+${more}`, { color: UiColor.gray }).setDepth(1002));
    else {
      // the round ends here: a thin rule and the next round's mark
      this.put(this.add.rectangle(ex - 2, rowY + 2, 1, CHIP - 4, UiColor.dim).setOrigin(0).setDepth(1002));
      this.put(addText(this, ex + 2, rowY + 5, endMark, { color: UiColor.dim }).setDepth(1002));
    }
  }

  /** A face chip: the unit's face in a frame of its side's colour; gold and pulsing when it acts now, a gold corner when it's next. */
  private chip(x: number, y: number, e: HudTurnEntry, isNow: boolean, isNext: boolean): void {
    const frame = e.concealed ? 0x484858 : SIDE_COLOR[e.side];
    this.put(this.add.rectangle(x, y, CHIP, CHIP, 0x101020).setOrigin(0).setStrokeStyle(1, frame).setDepth(1001));
    if (e.concealed) this.put(addText(this, x + CHIP / 2, y + 5, '?', { align: 'center', color: UiColor.gray }).setDepth(1002));
    else this.put(this.face(x + 1, y + 1, e).setDepth(1002));
    // A later slot of a unit that acts more than once a round (extra-turn trait): a gold bar under its chip.
    if (e.extra) this.put(this.add.rectangle(x, y + CHIP - 2, CHIP, 2, UiColor.gold).setOrigin(0).setDepth(1003));
    if (isNow) this.pulsers.push(this.put(this.add.rectangle(x - 1, y - 1, CHIP + 2, CHIP + 2).setOrigin(0).setStrokeStyle(1, UiColor.gold).setDepth(1003)));
    else if (isNext) this.put(this.add.rectangle(x - 1, y - 1, CHIP + 2, CHIP + 2).setOrigin(0).setStrokeStyle(1, 0x9a8040).setDepth(1003));
    const flash = this.put(this.add.rectangle(x, y, CHIP, CHIP, 0xffffff, 0.45).setOrigin(0).setDepth(1005).setVisible(false));
    this.hits.push({ x, y, w: CHIP, h: CHIP, id: e.id, flash });
  }

  /** The unit's own face: a 16 px window of its map sprite's first frame, around the top of the figure (falls back to its mini). */
  private face(x: number, y: number, e: HudTurnEntry): Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle {
    const key = e.spriteKey;
    const box = key ? faceBox(this, key) : null;
    if (key && box) return this.add.image(x - box.x, y - box.y, key, 0).setOrigin(0).setCrop(box.x, box.y, 16, 16);
    return this.portrait(x, y, e.portraitKey, 1002, 1);
  }

  /** The round box lights up for a moment when a new round starts (a visual cue, not text: D-060). */
  private flashBox(x: number, y: number, w: number, h: number): void {
    const r = this.put(this.add.rectangle(x, y, w, h, UiColor.gold, 0.8).setOrigin(0).setDepth(1004));
    if (this.qaFrozen) return void r.setAlpha(0);
    this.tweens.add({ targets: r, alpha: 0, duration: 900, ease: 'Quad.easeIn' });
  }

  /** A 32 px window of the large (48x64) portrait around the face if one exists for this face, else the 16 px mini at 2x. */
  private portrait(x: number, y: number, key: string, depth: number, size: 1 | 2): Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle {
    if (size === 2 && this.textures.exists(`${key}-lg`)) {
      const f = PORTRAIT_FACE;
      return this.add.image(x - f.x, y - f.y, `${key}-lg`).setOrigin(0).setCrop(f.x, f.y, f.w, f.h).setDepth(depth);
    }
    if (this.textures.exists(key)) return this.add.image(x, y, key).setOrigin(0).setScale(size).setDepth(depth);
    return this.add.rectangle(x, y, 16 * size, 16 * size, 0x6070a0).setOrigin(0).setDepth(depth);
  }

  private buildEmpty(x: number, y: number, h: number, label: string): void {
    this.put(addWindow(this, x, y, CARD_W, h)).setAlpha(0.35);
    this.put(addText(this, x + CARD_W / 2, y + Math.floor((h - LINE) / 2), label, { align: 'center', color: UiColor.dim, shadow: false }));
  }

  private buildCard(x: number, y: number, h: number, m: HudPartyMember, battle: boolean, showXp: boolean): void {
    this.put(addWindow(this, x, y, CARD_W, h));
    const c = this.put(this.add.container(x, y).setDepth(1003));
    const add: Adder = (o) => {
      c.add(o);
      return o;
    };
    if (!this.roomyCard(add, h, m, showXp)) this.compactCard(add, h, m);
    if (m.knockedOut) c.setAlpha(0.6);

    if (battle && m.active) {
      this.pulsers.push(this.put(this.add.rectangle(x - 1, y - 1, CARD_W + 2, h + 2).setOrigin(0).setStrokeStyle(1, UiColor.gold).setDepth(1004)));
    }
    const flash = this.put(this.add.rectangle(x, y, CARD_W, h, 0xffffff, 0.45).setOrigin(0).setDepth(1005).setVisible(false));
    this.hits.push({ x, y, w: CARD_W, h, id: m.id, flash });
  }

  /**
   * Tall card (phones): name + level on a full-width row, conditions (when any), then HP and MP
   * rows (label + value line over a full-width bar), plus XP when the panel shows it (`showXp`, D-252).
   * No portrait. Centred vertically. Returns false if it doesn't fit (caller uses compact).
   */
  private roomyCard(add: Adder, h: number, m: HudPartyMember, showXp: boolean): boolean {
    const ko = m.knockedOut;
    const inner = CARD_W - 2 * PAD; // 68
    const right = CARD_W - PAD;
    const ROW = CARD_ROW;
    const NAME = LINE + 5;

    const rows: { label: string; cur: number; max: number; color: number; text: string; tone?: number }[] = [
      { label: 'HP', cur: ko ? 0 : m.hp, max: m.maxHp, color: UiColor.green, text: `${ko ? 0 : m.hp}/${m.maxHp}` },
    ];
    if (m.maxMana > 0) rows.push({ label: 'MP', cur: ko ? 0 : m.mana, max: m.maxMana, color: UiColor.blue, text: `${ko ? 0 : m.mana}/${m.maxMana}` });
    const hasConds = !ko && m.conditions.length > 0;

    let need = roomyNeed(m, hasConds);
    if (need > h - 6) return false;
    // XP is on every card of the panel or on none (D-252); the panel has checked there's comfortable room on all of them.
    const xpRow = showXp && m.xp !== undefined;
    if (xpRow) {
      // The XP can pass the level's cost during a fight (the level-up comes after it, D-208): the bar stops full. "XP+" marks a hero earning the catch-up bonus (D-207).
      const max = xpMaxOf(m, xpToNext);
      const shown = m.atCap ? max : Math.min(m.xp ?? 0, max);
      // Catching up shows in green on the row itself, label and numbers, so it reads at a glance (4c). At the top level it reads MAX (D-237).
      if (m.atCap) rows.push({ label: 'XP', cur: max, max, color: UiColor.gold, text: 'MAX' });
      // "XP-" in orange: this hero is ahead of the party and earning less until the others catch up (D-249).
      else rows.push({ label: m.ahead ? 'XP-' : 'XP', cur: shown, max, color: UiColor.gold, text: `${shown}/${max}`, ...(m.ahead ? { tone: UiColor.orange } : {}) });
      need += ROW;
    }
    let y = Math.floor((h - need) / 2);

    // Name + level. Names are designed for up to 6 letters (36 px); longer ones are cut neatly.
    // With no XP row, a hero earning less for being ahead (D-249) shows it on the level, as the compact card does.
    const lessOnLevel = !xpRow && !!m.ahead;
    const level = ko ? 'KO' : lessOnLevel ? `Lv${m.level}-` : `Lv ${m.level}`; // "Lv3-" as on the compact card, so a 6-letter name still fits
    add(addText(this, PAD, y, fitName(m.name, inner - level.length * 6 - 4), { color: ko ? UiColor.gray : UiColor.white }));
    add(addText(this, right, y, level, { align: 'right', color: ko ? UiColor.red : lessOnLevel ? UiColor.orange : UiColor.gold }));
    y += NAME;

    if (hasConds) {
      m.conditions.slice(0, 3).forEach((c, i) => this.conditionChip(add, PAD + i * 22, y, c));
      y += CARD_COND;
    }

    // Stat rows.
    for (const r of rows) {
      add(addText(this, PAD, y, r.label, { color: r.tone ?? UiColor.gray }));
      add(addText(this, right, y, r.text, { align: 'right', color: ko ? UiColor.dim : (r.tone ?? UiColor.white) }));
      if (r.label.startsWith('XP')) add(this.xpBar(PAD + 1, y + LINE + 3, inner - 2, m, r.max, r.color));
      else add(new StatBar(this, PAD + 1, y + LINE + 3, inner - 2, r.cur, r.max, r.color));
      y += ROW;
    }
    return true;
  }

  /**
   * The XP bar fills from what this card showed last time to what the hero has now (live XP, D-079); a level-up fills it
   * to full, then restarts it. The numbers beside it are always the new ones, and nothing is added to the text box.
   */
  private xpBar(x: number, y: number, w: number, m: HudPartyMember, max: number, color: number): StatBar {
    const plan = planXpBar(this.xpPrev.get(m.id), { level: m.level, xp: Math.min(m.xp ?? 0, max) });
    const bar = new StatBar(this, x, y, w, plan.from, max, color);
    if (plan.levelUp) {
      bar.setValue(max);
      this.time.delayedCall(340, () => {
        if (!bar.active) return;
        bar.setValue(0, false);
        bar.setValue(plan.to);
      });
    } else if (plan.to !== plan.from) bar.setValue(plan.to);
    return bar;
  }

  private conditionChip(add: Adder, x: number, y: number, cond: HudCondition): void {
    if (cond.iconKey && this.textures.exists(cond.iconKey)) add(this.add.image(x, y, cond.iconKey).setOrigin(0));
    else add(addText(this, x, y, cond.id.slice(0, 1).toUpperCase(), { color: UiColor.orange }));
    if (!cond.untilBroken) add(addText(this, x + 10, y, String(cond.turns), { color: UiColor.gray })); // until broken: no counter
  }

  /** Short card (desktop strip): name + level on one row, then HP and MP as bar + numbers. No portrait. */
  private compactCard(add: Adder, h: number, m: HudPartyMember): void {
    const ko = m.knockedOut;
    const right = CARD_W - PAD + 1;
    const rows = m.maxMana > 0 ? 3 : 2;
    const step = 11;
    let y = Math.max(4, Math.floor((h - (rows - 1) * step - LINE) / 2));
    // The short card has no XP row, so a hero earning less for being ahead (D-249) shows it on the level: "Lv3-" in orange.
    const level = ko ? 'KO' : `Lv${m.level}${m.ahead ? '-' : ''}`;
    add(addText(this, PAD, y, fitName(m.name, right - PAD - level.length * 6 - 4), { color: ko ? UiColor.gray : UiColor.white }));
    add(addText(this, right, y, level, { align: 'right', color: ko ? UiColor.red : m.ahead ? UiColor.orange : UiColor.gold }));
    const bar = (label: string, cur: number, max: number, color: number, yy: number) => {
      add(addText(this, PAD, yy, label, { color: UiColor.gray }));
      add(new StatBar(this, PAD + 15, yy + 2, 21, ko ? 0 : cur, max, color)); // leaves 2 px before a 30 px "99/99"
      add(addText(this, right, yy, `${ko ? 0 : cur}/${max}`, { align: 'right', color: ko ? UiColor.dim : UiColor.white }));
    };
    y += step;
    bar('HP', m.hp, m.maxHp, UiColor.green, y);
    if (m.maxMana > 0) {
      y += step;
      bar('MP', m.mana, m.maxMana, UiColor.blue, y);
    }
  }

  // ---------------------------------------------------------------- input

  private onTap(p: Phaser.Input.Pointer): void {
    const hit = this.hits.find((h) => p.x >= h.x && p.x < h.x + h.w && p.y >= h.y && p.y < h.y + h.h);
    if (!hit) return;
    hit.flash.setVisible(true).setAlpha(0.45);
    this.tweens.add({ targets: hit.flash, alpha: 0, duration: 140, onComplete: () => hit.flash.active && hit.flash.setVisible(false) });
    hudBus.emitCardTap(hit.id);
  }
}

/** Fits a name into `px` pixels of the 6 px-wide font, cutting it with a trailing '.' if needed. */
function fitName(name: string, px: number): string {
  const max = Math.max(1, Math.floor(px / 6));
  return name.length <= max ? name : `${name.slice(0, max - 1)}.`;
}

/** Where a unit's face sits in its map sprite's first frame: the 16 px square at the top of the figure, centred on its head. Cached. */
const faces = new Map<string, { x: number; y: number } | null>();
function faceBox(scene: Phaser.Scene, key: string): { x: number; y: number } | null {
  if (faces.has(key)) return faces.get(key) ?? null;
  let box: { x: number; y: number } | null = null;
  if (scene.textures.exists(key)) {
    const frame = scene.textures.getFrame(key, 0);
    const src = frame?.source.image as CanvasImageSource | undefined;
    if (frame && src) {
      const w = frame.cutWidth;
      const h = frame.cutHeight;
      const cv = document.createElement('canvas');
      cv.width = w;
      cv.height = h;
      const g = cv.getContext('2d');
      if (g) {
        g.drawImage(src, frame.cutX, frame.cutY, w, h, 0, 0, w, h);
        const px = g.getImageData(0, 0, w, h).data;
        const solid = (xx: number, yy: number) => px[(yy * w + xx) * 4 + 3] > 0;
        let top = -1;
        for (let yy = 0; yy < h && top < 0; yy++) for (let xx = 0; xx < w; xx++) if (solid(xx, yy)) { top = yy; break; }
        if (top >= 0) {
          // the head: the middle of what's solid in the figure's top 8 rows
          let lo = w;
          let hi = -1;
          for (let yy = top; yy < Math.min(h, top + 8); yy++) for (let xx = 0; xx < w; xx++) if (solid(xx, yy)) { lo = Math.min(lo, xx); hi = Math.max(hi, xx); }
          const cx = Math.round((lo + hi + 1) / 2);
          box = { x: Math.max(0, Math.min(w - 16, cx - 8)), y: Math.max(0, Math.min(h - 16, top - 1)) };
        }
      }
    }
  }
  faces.set(key, box);
  return box;
}
