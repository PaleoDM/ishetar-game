/**
 * THE ABILITY CARD (playtest note 4): one window, drawn from `abilityCard`'s model, used everywhere an ability is shown (Sombra's
 * Relearn, the guide's hero pages, the battle's ability menu). It sizes itself to its content: `show()` returns the height.
 * Where the list above it already names the ability (the battle menu, a status page) the card leaves its title out.
 */
import Phaser from 'phaser';
import { PixelText, UI_DEPTH, UiColor, UiWindow } from '../../ui';
import type { AbilityCardModel } from './abilityText';
import { drawLayout } from './draw';
import { LINE, layoutCard, textW, type CardLayoutOptions, type Layout, type RunTone } from './layout';
import { wrapText } from '../../ui/wrap';

const PAD = UiWindow.PAD;

export interface CardShowOptions extends CardLayoutOptions {
  /** Keep the window at least this tall, so a list of cards doesn't jump. */
  minH?: number;
  /** A short label pinned to the top-right corner (whose card this is), on the title line. */
  tag?: string;
  /** A line under the table in orange: what choosing it would do here ("Slot 1 is always the free attack."). */
  footer?: string;
}

/** The layout of a card with its footer, `w` px wide inside the padding. */
function cardLayout(m: AbilityCardModel, w: number, o: CardShowOptions): Layout {
  const l = layoutCard(m, w, o);
  if (!o.footer) return l;
  let y = l.height + 4;
  const runs = [...l.runs];
  for (const t of wrapText(o.footer, w).split('\n')) {
    runs.push({ x: 0, y, text: t, tone: 'orange' });
    y += LINE;
  }
  return { runs, marks: l.marks, height: y - 2 };
}

/** The window height a card needs at width `w` (for laying out around it before it is drawn). */
export const cardHeight = (m: AbilityCardModel, w: number, o: CardShowOptions = {}): number => cardLayout(m, w - PAD * 2, o).height + PAD * 2 + 1;

export class AbilityCard extends Phaser.GameObjects.Container {
  private win: UiWindow | null = null;
  private parts: Phaser.GameObjects.GameObject[] = [];
  private h = 0;

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    readonly w: number,
    depth = UI_DEPTH + 5,
  ) {
    super(scene, x, y);
    this.setScrollFactor(0).setDepth(depth);
    scene.add.existing(this);
  }

  get cardHeight(): number {
    return this.h;
  }

  private reset(): void {
    for (const p of this.parts) p.destroy();
    this.parts = [];
    this.win?.destroy();
    this.win = null;
  }

  private frame(h: number, tag?: string): void {
    this.h = h;
    this.win = new UiWindow(this.scene, 0, 0, this.w, h);
    this.add(this.win);
    if (tag) {
      const t = new PixelText(this.scene, this.w - PAD, PAD, tag, { align: 'right', color: UiColor.gray });
      this.add(t);
      this.parts.push(t);
    }
    this.setVisible(true);
  }

  /** Show a card (null hides it). Returns the height. */
  show(m: AbilityCardModel | null, o: CardShowOptions = {}): number {
    this.reset();
    if (!m) {
      this.h = 0;
      this.setVisible(false);
      return 0;
    }
    // A tag shares the title line, so the title is cut short of it.
    const inner = this.w - PAD * 2;
    const model = o.tag && o.title !== false ? { ...m, name: clip(m.name, inner - textW(o.tag) - 6) } : m;
    const l = cardLayout(model, inner, o);
    this.frame(Math.max(o.minH ?? 0, l.height + PAD * 2 + 1), o.title !== false ? o.tag : undefined);
    this.parts.push(...drawLayout(this.scene, this, l, PAD, PAD));
    return this.h;
  }

  /** The same window with a few lines of plain text in it (a row that isn't an ability: "Empty slot.", "Done"). */
  showMessage(lines: { text: string; tone?: RunTone }[], o: { minH?: number; tag?: string } = {}): number {
    this.reset();
    const inner = this.w - PAD * 2 - (o.tag ? textW(o.tag) + 6 : 0);
    const runs = lines.flatMap((l) => wrapText(l.text, inner).split('\n').map((text) => ({ text, tone: l.tone ?? ('gray' as RunTone) })));
    const layout: Layout = { runs: runs.map((r, i) => ({ x: 0, y: i * LINE, text: r.text, tone: r.tone })), marks: [], height: runs.length * LINE - 2 };
    this.frame(Math.max(o.minH ?? 0, layout.height + PAD * 2 + 1), o.tag);
    this.parts.push(...drawLayout(this.scene, this, layout, PAD, PAD));
    return this.h;
  }
}

const clip = (s: string, px: number): string => {
  const n = Math.max(1, Math.floor((px + 1) / 6));
  return s.length <= n ? s : `${s.slice(0, n - 1)}.`;
};
