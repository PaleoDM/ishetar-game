import Phaser from 'phaser';
import { PixelText, UI_DEPTH, UiColor, type TextOptions } from './text';
import { UiWindow } from './window';

export interface InfoLine {
  text: string;
  color?: number;
  /** Extra blank pixels above this line (a paragraph gap). */
  gap?: number;
}

/**
 * A framed read-out under a menu: a few lines of wrapped text that a menu's highlight rewrites (an item's name,
 * what it does, its cost). It never takes input. Lines wrap to the window and run off the bottom if there are too
 * many, so size the window for the longest text it will show.
 */
export class InfoPanel extends Phaser.GameObjects.Container {
  static readonly LINE_GAP = 1;
  readonly win: UiWindow;
  private texts: PixelText[] = [];
  private readonly textWidth: number;

  /** `tag` is a short label pinned to the top-right corner (whose read-out this is); it takes no room from the lines. */
  constructor(scene: Phaser.Scene, x: number, y: number, width: number, height: number, tag = '', depth = UI_DEPTH + 5) {
    super(scene, x, y);
    this.textWidth = width - UiWindow.PAD * 2;
    this.win = new UiWindow(scene, 0, 0, width, height);
    this.add(this.win);
    if (tag) this.add(new PixelText(scene, width - UiWindow.PAD, UiWindow.PAD, tag, { align: 'right', color: UiColor.gray }));
    this.setScrollFactor(0).setDepth(depth);
    scene.add.existing(this);
  }

  /** Replace what the panel says. */
  show(lines: InfoLine[]): this {
    for (const t of this.texts) t.destroy();
    this.texts = [];
    let y = UiWindow.PAD;
    const opts = (color?: number): TextOptions => ({ color: color ?? UiColor.white, maxWidth: this.textWidth });
    for (const l of lines) {
      y += l.gap ?? 0;
      const t = new PixelText(this.scene, UiWindow.PAD, y, l.text, opts(l.color));
      this.texts.push(t);
      this.add(t);
      y += t.textHeight + InfoPanel.LINE_GAP;
    }
    return this;
  }
}
