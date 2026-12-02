/**
 * A HERO'S STATUS PAGE (playtest note 3), drawn in Shining Force II's way: windows, not prose. The model is `heroStatus`.
 * Native px (256 x 224):
 *
 *   +--------+ +-------------------------------+
 *   |portrait| | NAME                    Class |   portrait 48x64, the approved one (the catalog's `portrait`)
 *   | 48x64  | | one-line role                 |
 *   |        | | Level   1     Attack      +5  |   two columns of stats
 *   |<      >| | HP     10     Defense     14  |   small arrows: left and right turn to the next hero
 *   +--------+ +-------------------------------+
 *   +------------------------------------------+
 *   | Lv Ability            Mana Rng  Effect   |   one row per ability in the learnset; not learned yet: dim
 *   |>1  Sacred Flame       Free 2    1d6 dmg  |
 *   |                                          |
 *   | Special  Stand still to act 2 times      |   traits and an unusual way of moving, when the hero has any
 *   |                             A: details   |
 *   +------------------------------------------+
 *
 * A opens the shared ability card (playtest note 4) for the row under the cursor, as a window next to that row (below it when it
 * fits, else above it); up and down then turn through the cards; A or B closes it. Input is the caller's (guideMenu).
 */
import Phaser from 'phaser';
import { UiKey } from '../../art/keys';
import { C } from '../../art/palette';
import { PixelText, UI_DEPTH, UiColor, UiWindow } from '../../ui';
import { campaign } from '../../campaign';
import { portraitKey } from '../art';
import { heroArtId } from '../session';
import { AbilityCard } from './AbilityCard';
import { abilityCard } from './abilityText';
import type { HeroStatusModel } from './heroStatus';
import { CH, LINE, layoutTable, textW } from './layout';
import { drawLayout } from './draw';
import { words } from './words';

const X = 4;
const W = 248;
const TOP = 4;
const BOTTOM = 220;
const HEAD_H = 78;
const PORTRAIT_W = 60;
const PAD = UiWindow.PAD;

/** Cut a cell to `n` characters, marking the cut with a full stop. */
const clipTo = (s: string, n: number): string => (s.length <= n ? s : `${s.slice(0, Math.max(1, n - 1))}.`);

export class StatusPage extends Phaser.GameObjects.Container {
  private parts: Phaser.GameObjects.GameObject[] = [];
  private rowTexts: PixelText[][] = [];
  private cols: { x: number; align: 'left' | 'right'; chars: number }[] = [];
  private card: AbilityCard;
  private cursor: Phaser.GameObjects.Sprite;
  private moreUp!: Phaser.GameObjects.Graphics;
  private moreDown!: Phaser.GameObjects.Graphics;
  private model: HeroStatusModel | null = null;
  private index = 0;
  private top = 0;
  private rows = 0;
  private listY = 0;
  private cardOpen = false;
  private bob: Phaser.Time.TimerEvent;

  constructor(scene: Phaser.Scene, depth = UI_DEPTH + 10) {
    super(scene, 0, 0);
    this.setScrollFactor(0).setDepth(depth);
    scene.add.existing(this);
    this.card = new AbilityCard(scene, X, 0, W, depth + 3);
    this.card.setVisible(false);
    this.cursor = scene.add.sprite(0, 0, UiKey.cursor, 0).setOrigin(0).setScrollFactor(0).setDepth(depth + 2);
    let f = 0;
    this.bob = scene.time.addEvent({ delay: 260, loop: true, callback: () => this.cursor.setFrame((f ^= 1)) });
    this.once(Phaser.GameObjects.Events.DESTROY, () => {
      this.bob.remove();
      this.card.destroy();
      this.cursor.destroy();
    });
  }

  get selected(): number {
    return this.index;
  }

  get abilityCount(): number {
    return this.model?.abilities.length ?? 0;
  }

  /** Is the ability card open? */
  get isCardOpen(): boolean {
    return this.cardOpen;
  }

  /** Draw a hero's page with the cursor on ability `at` and the card closed. */
  show(m: HeroStatusModel, at = 0): this {
    for (const p of this.parts) p.destroy();
    this.parts = [];
    this.rowTexts = [];
    this.model = m;
    this.cardOpen = false;
    const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
      this.add(o);
      this.parts.push(o);
      return o;
    };
    const c = campaign();

    // ---- portrait, with the arrows that say left and right turn the page to the next hero
    add(new UiWindow(this.scene, X, TOP, PORTRAIT_W, HEAD_H));
    const pk = portraitKey(heroArtId(m.id));
    if (pk && this.scene.textures.exists(pk)) add(this.scene.add.image(X + 6, TOP + 7, pk).setOrigin(0));
    const arrow = (x: number, dir: -1 | 1) => {
      const g = this.scene.add.graphics();
      const y = TOP + HEAD_H / 2;
      g.fillStyle(C.winInk);
      for (let i = 0; i < 4; i++) g.fillRect(x + (dir < 0 ? 3 - i : i) + 1, y - i + 1, 1, i * 2 + 1);
      g.fillStyle(UiColor.gold);
      for (let i = 0; i < 4; i++) g.fillRect(x + (dir < 0 ? 3 - i : i), y - i, 1, i * 2 + 1);
      return add(g);
    };
    arrow(X + 1, -1);
    arrow(X + PORTRAIT_W - 6, 1);

    // ---- name, class, role, stats
    const ix = X + PORTRAIT_W + 2;
    const iw = W - PORTRAIT_W - 2;
    add(new UiWindow(this.scene, ix, TOP, iw, HEAD_H));
    const tx = ix + PAD + 2;
    const right = ix + iw - PAD - 2;
    add(new PixelText(this.scene, tx, TOP + 7, m.name, { color: UiColor.gold }));
    add(new PixelText(this.scene, right, TOP + 7, m.className, { align: 'right' }));
    // The role line; from the Party menu, the hero's XP in its place (orange while earning less for being ahead, D-249).
    if (m.xp) add(new PixelText(this.scene, tx, TOP + 18, m.xp.text, { color: m.xp.less ? UiColor.orange : UiColor.white }));
    else add(new PixelText(this.scene, tx, TOP + 18, clipTo(m.role, Math.floor((right - tx + 1) / CH)), { color: UiColor.gray }));
    add(this.scene.add.rectangle(tx, TOP + 29, right - tx, 1, UiColor.dim).setOrigin(0));
    const colW = Math.floor((right - tx - 8) / 2);
    const stats = (list: HeroStatusModel['left'], x0: number) =>
      list.forEach((s, i) => {
        add(new PixelText(this.scene, x0, TOP + 33 + i * LINE, s.label, { color: UiColor.gray }));
        add(new PixelText(this.scene, x0 + colW, TOP + 33 + i * LINE, s.value, { align: 'right' }));
      });
    stats(m.left, tx);
    stats(m.right, tx + colW + 8);

    // ---- the ability list: header, rows, the hero's specials and the hint, in one window down to the bottom
    const listTop = TOP + HEAD_H;
    add(new UiWindow(this.scene, X, listTop, W, BOTTOM - listTop));
    const lx = X + PAD + 8;
    const lw = W - PAD * 2 - 8;
    const head = [words(c, 'status.col.level'), words(c, 'status.col.ability'), m.pool || words(c, 'status.col.cost'), words(c, 'status.col.range'), words(c, 'status.col.effect')];
    const table = layoutTable(lx, listTop + PAD, lw, head, m.abilities.map((a) => [String(a.level), a.name, a.costShort, a.range, a.effect]), { gap: 5 });
    const headRuns = table.runs.filter((r) => r.y === listTop + PAD);
    this.parts.push(...drawLayout(this.scene, this, { runs: headRuns, marks: table.marks, height: 0 }));
    this.listY = listTop + PAD + LINE + 2;
    // Each row is drawn per visible slot (so a long list scrolls), in the header's columns; a cell is clipped to its column.
    this.cols = headRuns.map((r, i) => {
      const next = headRuns[i + 1];
      const left = r.align === 'right' ? r.x - CH * 2 : r.x;
      const end = next ? (next.align === 'right' ? next.x - CH * 2 : next.x) - 5 : lx + lw;
      return { x: r.x, align: r.align ?? 'left', chars: Math.max(1, Math.floor((end - left + 1) / CH)) };
    });
    const hintY = BOTTOM - PAD - LINE + 1;
    const specialsTop = hintY - 2 - m.special.length * LINE;
    this.rows = Math.max(1, Math.min(m.abilities.length, Math.floor((specialsTop - 4 - this.listY) / LINE)));
    for (let i = 0; i < this.rows; i++) this.rowTexts.push(this.cols.map((col) => add(new PixelText(this.scene, col.x, this.listY + i * LINE, '', { align: col.align }))));
    const label = words(c, 'status.special');
    m.special.forEach((s, i) => {
      const y = specialsTop + i * LINE;
      add(new PixelText(this.scene, lx, y, label, { color: UiColor.gold }));
      const sx = lx + textW(label) + 6;
      add(new PixelText(this.scene, sx, y, clipTo(s, Math.floor((lx + lw - sx + 1) / CH))));
    });
    if (m.abilities.length) add(new PixelText(this.scene, X + W - PAD - 2, hintY, words(c, 'status.hint'), { align: 'right', color: UiColor.gray }));
    const scroll = (up: boolean, y: number) => {
      const g = this.scene.add.graphics();
      g.fillStyle(UiColor.gold);
      if (up) g.fillRect(2, 0, 1, 1).fillRect(1, 1, 3, 1).fillRect(0, 2, 5, 1);
      else g.fillRect(0, 0, 5, 1).fillRect(1, 1, 3, 1).fillRect(2, 2, 1, 1);
      g.setPosition(X + W - PAD - 5, y);
      return add(g);
    };
    this.moreUp = scroll(true, this.listY - 1);
    this.moreDown = scroll(false, this.listY + this.rows * LINE - 4);
    this.index = Math.max(0, Math.min(at, m.abilities.length - 1));
    this.top = Math.max(0, Math.min(this.index - this.rows + 1, m.abilities.length - this.rows));
    this.paint();
    return this;
  }

  /** Move the cursor by `delta` rows (wrapping); an open card follows it. */
  move(delta: number): void {
    const n = this.abilityCount;
    if (!n) return;
    this.index = (this.index + delta + n) % n;
    if (this.index < this.top) this.top = this.index;
    else if (this.index >= this.top + this.rows) this.top = this.index - this.rows + 1;
    this.paint();
  }

  /** Open or close the ability card for the row under the cursor. */
  toggleCard(open = !this.cardOpen): void {
    this.cardOpen = open && this.abilityCount > 0;
    this.paint();
  }

  private paint(): void {
    const m = this.model;
    if (!m) return;
    for (let i = 0; i < this.rows; i++) {
      const a = m.abilities[this.top + i];
      const cells = a ? [String(a.level), a.name, a.costShort, a.range, a.effect] : [];
      this.rowTexts[i].forEach((t, k) => t.setText(clipTo(cells[k] ?? '', this.cols[k]?.chars ?? 99)).setColor(!a ? UiColor.white : a.learned ? (k === 0 ? UiColor.gray : UiColor.white) : UiColor.dim));
    }
    this.moreUp.setVisible(this.top > 0);
    this.moreDown.setVisible(this.top + this.rows < m.abilities.length);
    const a = m.abilities[this.index];
    const rowY = this.listY + (this.index - this.top) * LINE;
    this.cursor.setPosition(X + PAD - 3, rowY - 1).setVisible(!!a);
    if (!this.cardOpen || !a) {
      this.card.show(null);
      return;
    }
    // The card sits just under the cursor's row when it fits, else just above it.
    // (no "learned at" row here: the list's Lv column says it, right beside the card)
    const c = campaign();
    const h = this.card.show(abilityCard(c.abilities[a.id], c, { pool: m.pool, level: m.level, stats: m.stats }));
    this.card.setY(rowY + LINE + h <= BOTTOM ? rowY + LINE : Math.max(TOP, rowY - 2 - h));
  }
}
