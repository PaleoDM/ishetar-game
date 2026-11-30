import Phaser from 'phaser';
import { NATIVE_WIDTH } from '../config';
import { PORTRAIT_FACE } from '../art/keys';
import { StatBar, UiColor, addText, addWindow } from '../ui';
import { onQaSettleScene } from '../platform/qa';
import { planXpBar, type XpState } from './xpbar';
import { PARTY_SLOTS, hudBus, type HudCondition, type HudPartyMember, type HudState, type HudTurnEntry } from './bus';

/**
 * COMPANION PANEL: header (location, or turn order in battle) over a 3 x 2 grid of party cards.
 * A 256 x H native-px game of its own. H is 112 on desktop and fills the space above the controls
 * on phones (96..320), so the layout is computed from `scale.height` on one fixed grid:
 *
 *   4 px outer margin, 4 px gaps, 3 columns of 80 px cards.
 *   Header: 20 px (compact) / 24 px (roomy) / 36 px (roomy battle, chips carry names).
 *   Cards fill the remaining height (capped); any extra is shared equally between the gaps.
 *
 * Roomy card (height >= 72): 32 px portrait + name / level / conditions, a divider, then labelled
 * HP, MP and XP rows, each a value line over a full-width bar. The block is centred vertically.
 * Compact card: 16 px portrait + name / level on one line, then HP and MP rows (bar + numbers).
 */

const M = 4; // outer margin
const G = 4; // gap
const COLS = 3;
const CARD_W = Math.floor((NATIVE_WIDTH - 2 * M - (COLS - 1) * G) / COLS); // 80
const CARD_MAX_H = 112;
const PAD = 6; // inner padding of a card
const LINE = 8; // font cell height
const SIDE_COLOR = { hero: 0x3a68d8, monster: 0xc84848 } as const;

interface PanelData {
  mode: HudState['mode'];
  title: string;
  subtitle?: string;
  round?: number;
  order: HudTurnEntry[];
  party: HudPartyMember[];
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
    if (s.mode === 'battle') return { mode: s.mode, title: s.title, round: s.round, order: s.turnOrder ?? [], party };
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
    const H = this.scale.height;
    if (d.mode === 'other') return this.buildIdle(d, H);
    const battle = d.mode === 'battle' && d.order.length > 0;
    const roomy = H >= 2 * 72 + 24 + 2 * M + G;
    const headerH = !roomy ? 20 : battle ? 36 : 24;
    this.buildHeader(d, headerH, battle, roomy);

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
    for (let i = 0; i < PARTY_SLOTS; i++) {
      const col = i % COLS;
      const row = Math.floor(i / COLS);
      const x = M + col * (CARD_W + G);
      const y = top + row * (cardH + gap);
      const member = d.party[i];
      if (member) this.buildCard(x, y, cardH, member, d.mode === 'battle');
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
      const filled = Math.min(d.party.length, PARTY_SLOTS - 1);
      this.put(addText(this, NATIVE_WIDTH - M - PAD - 2, textY, `PARTY ${filled}/${PARTY_SLOTS - 1}`, { color: UiColor.gray, align: 'right' }));
      return;
    }

    // Battle: round label, then the turn order as portrait chips (first to last).
    const chipY = M + (roomy ? 4 : 2);
    this.put(addText(this, M + PAD, roomy ? chipY + 4 : textY, `R${d.round ?? 1}`, { color: UiColor.gold }));
    const pitch = 22;
    const x0 = M + PAD + 22;
    const maxChips = Math.floor((NATIVE_WIDTH - M - PAD - x0) / pitch);
    d.order.slice(0, maxChips).forEach((e, i) => {
      const x = x0 + i * pitch;
      const faded = e.knockedOut ? 0.45 : e.done && !e.active ? 0.45 : 1;
      const back = this.put(this.add.rectangle(x - 1, chipY - 1, 18, 18, e.knockedOut ? 0x484858 : SIDE_COLOR[e.side]).setOrigin(0).setDepth(1001));
      const face = this.put(this.portrait(x, chipY, e.portraitKey, 1001, 1));
      back.setAlpha(faded);
      face.setAlpha(faded);
      if (e.knockedOut && 'setTint' in face) face.setTint(0x707080);
      // A later slot of a unit that acts more than once a round (extra-turn trait): a gold bar under its chip.
      if (e.extra) this.put(this.add.rectangle(x - 1, chipY + 17, 18, 2, UiColor.gold).setOrigin(0).setDepth(1002).setAlpha(faded));
      if (e.active) this.pulsers.push(this.put(this.add.rectangle(x - 2, chipY - 2, 20, 20).setOrigin(0).setStrokeStyle(1, UiColor.gold).setDepth(1002)));
      if (roomy) {
        const color = e.active ? UiColor.gold : e.knockedOut ? UiColor.dim : UiColor.gray;
        this.put(addText(this, x + 8, chipY + 19, e.extra ? `${e.name.slice(0, 2)}2` : e.name.slice(0, 3), { align: 'center', color }));
      }
    });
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

  private buildCard(x: number, y: number, h: number, m: HudPartyMember, battle: boolean): void {
    this.put(addWindow(this, x, y, CARD_W, h));
    const c = this.put(this.add.container(x, y).setDepth(1003));
    const add: Adder = (o) => {
      c.add(o);
      return o;
    };
    if (!this.roomyCard(add, h, m)) this.compactCard(add, h, m);
    if (m.knockedOut) c.setAlpha(0.6);

    if (battle && m.active) {
      this.pulsers.push(this.put(this.add.rectangle(x - 1, y - 1, CARD_W + 2, h + 2).setOrigin(0).setStrokeStyle(1, UiColor.gold).setDepth(1004)));
    }
    const flash = this.put(this.add.rectangle(x, y, CARD_W, h, 0xffffff, 0.45).setOrigin(0).setDepth(1005).setVisible(false));
    this.hits.push({ x, y, w: CARD_W, h, id: m.id, flash });
  }

  /**
   * Tall card (phones): name + level on a full-width row, conditions (when any), then HP and MP
   * rows (label + value line over a full-width bar), plus XP only when there's comfortable room.
   * No portrait. Centred vertically. Returns false if it doesn't fit (caller uses compact).
   */
  private roomyCard(add: Adder, h: number, m: HudPartyMember): boolean {
    const ko = m.knockedOut;
    const inner = CARD_W - 2 * PAD; // 68
    const right = CARD_W - PAD;
    const ROW = 16; // value line (8) + 3 + bar (5)
    const COMFORT = 12; // minimum breathing room left over, top + bottom combined
    const NAME = LINE + 5;
    const COND = 11;

    const rows: { label: string; cur: number; max: number; color: number; text: string }[] = [
      { label: 'HP', cur: ko ? 0 : m.hp, max: m.maxHp, color: UiColor.green, text: `${ko ? 0 : m.hp}/${m.maxHp}` },
    ];
    if (m.maxMana > 0) rows.push({ label: 'MP', cur: ko ? 0 : m.mana, max: m.maxMana, color: UiColor.blue, text: `${ko ? 0 : m.mana}/${m.maxMana}` });
    const hasConds = !ko && m.conditions.length > 0;

    let need = NAME + rows.length * ROW - 3 + (hasConds ? COND : 0);
    if (need > h - 6) return false;
    // XP is optional: shown only when the card has comfortable room for it.
    const showXp = m.xp !== undefined && need + ROW + COMFORT <= h;
    if (showXp) {
      // The XP can pass the level's cost during a fight (the level-up comes after it, D-208): the bar stops full. "XP+" marks a hero earning the catch-up bonus (D-207).
      const max = m.xpMax ?? 100;
      const shown = Math.min(m.xp ?? 0, max);
      rows.push({ label: m.catchUp ? 'XP+' : 'XP', cur: shown, max, color: UiColor.gold, text: `${shown}/${max}` });
      need += ROW;
    }
    let y = Math.floor((h - need) / 2);

    // Name + level. Names are designed for up to 6 letters (36 px); longer ones are cut neatly.
    const level = ko ? 'KO' : `Lv ${m.level}`;
    add(addText(this, PAD, y, fitName(m.name, inner - level.length * 6 - 4), { color: ko ? UiColor.gray : UiColor.white }));
    add(addText(this, right, y, level, { align: 'right', color: ko ? UiColor.red : UiColor.gold }));
    y += NAME;

    if (hasConds) {
      m.conditions.slice(0, 3).forEach((c, i) => this.conditionChip(add, PAD + i * 22, y, c, c.turns));
      y += COND;
    }

    // Stat rows.
    for (const r of rows) {
      add(addText(this, PAD, y, r.label, { color: UiColor.gray }));
      add(addText(this, right, y, r.text, { align: 'right', color: ko ? UiColor.dim : UiColor.white }));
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

  private conditionChip(add: Adder, x: number, y: number, cond: HudCondition, turns: number): void {
    if (cond.iconKey && this.textures.exists(cond.iconKey)) add(this.add.image(x, y, cond.iconKey).setOrigin(0));
    else add(addText(this, x, y, cond.id.slice(0, 1).toUpperCase(), { color: UiColor.orange }));
    add(addText(this, x + 10, y, String(turns), { color: UiColor.gray }));
  }

  /** Short card (desktop strip): name + level on one row, then HP and MP as bar + numbers. No portrait. */
  private compactCard(add: Adder, h: number, m: HudPartyMember): void {
    const ko = m.knockedOut;
    const right = CARD_W - PAD + 1;
    const rows = m.maxMana > 0 ? 3 : 2;
    const step = 11;
    let y = Math.max(4, Math.floor((h - (rows - 1) * step - LINE) / 2));
    const level = ko ? 'KO' : `Lv${m.level}`;
    add(addText(this, PAD, y, fitName(m.name, right - PAD - level.length * 6 - 4), { color: ko ? UiColor.gray : UiColor.white }));
    add(addText(this, right, y, level, { align: 'right', color: ko ? UiColor.red : UiColor.gold }));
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
