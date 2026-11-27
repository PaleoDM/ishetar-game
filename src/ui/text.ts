import Phaser from 'phaser';
import { FONT_CELL_H, FONT_CELL_W, FONT_KEY } from '../art/keys';
import { FONT_LINE_H, generateFont } from '../art/font';
import { C } from '../art/palette';
import { wrapText } from './wrap';

export const UI_DEPTH = 1000;

/** Palette for text and UI accents. */
export const UiColor = {
  white: 0xf8f8f8,
  gray: 0x9a98b0,
  dim: 0x5a5870,
  gold: 0xf8d860,
  red: 0xf86060,
  green: 0x78e070,
  blue: 0x70b0f8,
  orange: 0xf8a040,
} as const;

export interface TextOptions {
  color?: number;
  /** 1px dark drop shadow, on by default. */
  shadow?: boolean;
  align?: 'left' | 'center' | 'right';
  /** Wrap width in native px. Lines break on spaces. */
  maxWidth?: number;
}

const SHADOW_COLOR = C.winInk;

function ensureFont(scene: Phaser.Scene) {
  if (!scene.cache.bitmapFont.exists(FONT_KEY)) generateFont(scene);
}

/** Pixel-font text. Origin is top-left (or top-center / top-right per align). */
export class PixelText extends Phaser.GameObjects.Container {
  private label: Phaser.GameObjects.BitmapText;
  private shadowLabel?: Phaser.GameObjects.BitmapText;
  private opts: TextOptions;
  private lines: string[] = [''];

  constructor(scene: Phaser.Scene, x: number, y: number, text: string, opts: TextOptions = {}) {
    super(scene, x, y);
    ensureFont(scene);
    this.opts = opts;
    if (opts.shadow !== false) {
      this.shadowLabel = scene.add.bitmapText(1, 1, FONT_KEY, '');
      this.shadowLabel.setTint(SHADOW_COLOR);
      this.add(this.shadowLabel);
    }
    this.label = scene.add.bitmapText(0, 0, FONT_KEY, '');
    this.add(this.label);
    const align = opts.align === 'center' ? 1 : opts.align === 'right' ? 2 : 0;
    this.label.align = align;
    if (this.shadowLabel) this.shadowLabel.align = align;
    this.setText(text);
    this.applyColor(opts.color ?? UiColor.white);
    this.setScrollFactor(0).setDepth(UI_DEPTH);
    scene.add.existing(this);
  }

  setText(text: string): this {
    const t = this.opts.maxWidth ? wrapText(text, this.opts.maxWidth) : text;
    this.lines = t.split('\n');
    this.label.setText(t);
    this.shadowLabel?.setText(t);
    this.applyAlign();
    return this;
  }

  setColor(color: number): this {
    this.applyColor(color);
    return this;
  }

  get textWidth(): number {
    const n = Math.max(0, ...this.lines.map((l) => l.length));
    return n === 0 ? 0 : n * FONT_CELL_W - 1;
  }

  get textHeight(): number {
    return (this.lines.length - 1) * FONT_LINE_H + FONT_CELL_H;
  }

  private applyColor(color: number) {
    this.label.setTint(color);
  }

  /** Whole-pixel offsets instead of fractional origins, so glyphs never land between pixels. */
  private applyAlign() {
    const w = this.textWidth;
    const ox = this.opts.align === 'center' ? -Math.floor(w / 2) : this.opts.align === 'right' ? -w : 0;
    this.label.setPosition(ox, 0);
    this.shadowLabel?.setPosition(ox + 1, 1);
  }
}

export function addText(scene: Phaser.Scene, x: number, y: number, text: string, opts?: TextOptions): PixelText {
  return new PixelText(scene, x, y, text, opts);
}
