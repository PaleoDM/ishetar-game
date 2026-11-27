import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../config';
import { input, type Action } from '../platform/input';
import { FONT_CELL_H, FONT_CELL_W, FONT_KEY, UiKey } from '../art/keys';
import { FONT_LINE_H, generateFont } from '../art/font';
import { WIN_BANDS, WIN_BORDER } from '../art/uiArt';
import { C } from '../art/palette';
import { bayer, Canvas } from '../art/pixel';
import { wrapText } from './wrap';

export { wrapText };

/**
 * UI KIT. Scenes build all UI from these pieces: PixelText, UiWindow, Menu, showDialogue,
 * askDialogue, StatBar, floatText and fadeTo. Text is the code-generated pixel font and windows
 * are 9-sliced, both from src/art.
 *
 * All coordinates are native pixels (NATIVE_WIDTH x NATIVE_HEIGHT, 256x224). All UI objects default to scrollFactor 0
 * (they stay fixed on screen when the camera moves) and depth 1000+.
 */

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

/** Banded SNES-style window fill (flat bands, a checker row at each seam), cached per size. */
function windowFill(scene: Phaser.Scene, w: number, h: number): string {
  const key = `ui-winfill-${w}x${h}`;
  if (scene.textures.exists(key)) return key;
  const c = new Canvas(w, h);
  const n = Math.max(2, Math.min(WIN_BANDS.length, Math.round(h / 7)));
  const bands = Array.from({ length: n }, (_, i) => WIN_BANDS[Math.round((i * (WIN_BANDS.length - 1)) / Math.max(1, n - 1))]);
  for (let y = 0; y < h; y++) {
    const v = ((y + 0.5) / h) * n;
    const i = Math.min(n - 1, Math.floor(v));
    const f = v - i;
    for (let x = 0; x < w; x++) {
      const seam = i < n - 1 && f > 1 - 1.5 / (h / n) && bayer(x, y) < 0.5;
      c.pixel(x, y, seam ? bands[i + 1] : bands[i]);
    }
  }
  scene.textures.addCanvas(key, c.commit());
  return key;
}

/** A framed window. Content should be placed at (x + UiWindow.PAD, y + UiWindow.PAD). */
export class UiWindow extends Phaser.GameObjects.Container {
  static readonly PAD = 6;
  readonly w: number;
  readonly h: number;

  constructor(scene: Phaser.Scene, x: number, y: number, w: number, h: number) {
    super(scene, x, y);
    this.w = w;
    this.h = h;
    if (w >= 16 && h >= 16 && scene.textures.exists(UiKey.window)) {
      const frame = scene.add.nineslice(0, 0, UiKey.window, undefined, w, h, 8, 8, 8, 8).setOrigin(0);
      const fill = scene.add.image(WIN_BORDER, WIN_BORDER, windowFill(scene, w - WIN_BORDER * 2, h - WIN_BORDER * 2)).setOrigin(0);
      this.add([frame, fill]);
    } else {
      const bg = scene.add.rectangle(0, 0, w, h, C.win2).setOrigin(0).setStrokeStyle(1, C.winLt);
      this.add(bg);
    }
    this.setScrollFactor(0).setDepth(UI_DEPTH);
    scene.add.existing(this);
  }
}

export function addWindow(scene: Phaser.Scene, x: number, y: number, w: number, h: number): UiWindow {
  return new UiWindow(scene, x, y, w, h);
}

export interface MenuItem {
  label: string;
  /** Right-aligned extra text, e.g. a Mana cost. */
  detail?: string;
  disabled?: boolean;
}

export interface MenuOptions {
  /** Window width in px; height is computed from the item count. */
  width?: number;
  /** Called with the chosen index (never for disabled items). */
  onSelect: (index: number) => void;
  /** Called on B / cancel. Omit to make the menu uncancellable. */
  onCancel?: () => void;
  /** Called whenever the highlighted index changes (for help text / previews). */
  onHighlight?: (index: number) => void;
  startIndex?: number;
}

/** Text sits 2px lower inside each row so the list is optically centred in its window. */
const ROW_TEXT_DY = 2;

/**
 * A vertical list in a window with a cursor. Driven by the shared input hub
 * (up/down move, confirm selects, cancel cancels). Destroying it unsubscribes.
 */
export class Menu extends Phaser.GameObjects.Container {
  static readonly ROW_H = 12;
  private index: number;
  private rows: PixelText[] = [];
  private details: PixelText[] = [];
  private cursor: Phaser.GameObjects.Sprite;
  private bob: Phaser.Time.TimerEvent;
  private enabled = true;
  private unsubscribe: () => void;
  readonly win: UiWindow;

  constructor(scene: Phaser.Scene, x: number, y: number, private items: MenuItem[], private opts: MenuOptions) {
    super(scene, x, y);
    const width = opts.width ?? 96;
    const height = items.length * Menu.ROW_H + UiWindow.PAD * 2;
    this.win = new UiWindow(scene, 0, 0, width, height);
    this.add(this.win);
    items.forEach((item, i) => {
      const ty = UiWindow.PAD + i * Menu.ROW_H + ROW_TEXT_DY;
      const row = new PixelText(scene, UiWindow.PAD + 8, ty, item.label, { color: item.disabled ? UiColor.dim : UiColor.white });
      this.rows.push(row);
      this.add(row);
      if (item.detail) {
        const d = new PixelText(scene, width - UiWindow.PAD, ty, item.detail, { align: 'right', color: item.disabled ? UiColor.dim : UiColor.gray });
        this.details.push(d);
        this.add(d);
      }
    });
    this.cursor = scene.add.sprite(UiWindow.PAD - 3, 0, UiKey.cursor, 0).setOrigin(0);
    this.add(this.cursor);
    let bobFrame = 0;
    this.bob = scene.time.addEvent({
      delay: 260,
      loop: true,
      callback: () => this.cursor.setFrame((bobFrame ^= 1)),
    });
    this.index = Math.min(opts.startIndex ?? 0, items.length - 1);
    this.moveCursor(0);
    this.setScrollFactor(0).setDepth(UI_DEPTH + 10);
    scene.add.existing(this);
    this.unsubscribe = input.onPress((a) => this.handle(a));
    this.once(Phaser.GameObjects.Events.DESTROY, () => {
      this.unsubscribe();
      this.bob.remove();
    });
  }

  get menuHeight(): number {
    return this.win.h;
  }

  /** Enable or disable input handling (e.g. while a sub-menu is open). */
  setEnabled(value: boolean): this {
    this.enabled = value;
    this.cursor.setVisible(value);
    return this;
  }

  get selectedIndex(): number {
    return this.index;
  }

  private handle(a: Action) {
    if (!this.enabled || !this.visible) return;
    if (a === 'up') this.moveCursor(-1);
    else if (a === 'down') this.moveCursor(1);
    else if (a === 'confirm') {
      if (!this.items[this.index].disabled) this.opts.onSelect(this.index);
    } else if (a === 'cancel') this.opts.onCancel?.();
  }

  private moveCursor(delta: number) {
    const n = this.items.length;
    this.index = (this.index + delta + n) % n;
    this.cursor.setY(UiWindow.PAD + this.index * Menu.ROW_H + ROW_TEXT_DY - 1);
    this.opts.onHighlight?.(this.index);
  }
}

export interface DialogueLine {
  speaker?: string;
  /** A portrait texture key from art/keys.ts PortraitKey (32x32 *Large keys). */
  portrait?: string;
  text: string;
}

/**
 * Bottom-of-screen dialogue box with typewriter text. A/confirm finishes the line,
 * then advances. Resolves when the last line is dismissed, then destroys itself.
 * Long lines are word-wrapped to the box and split into extra pages automatically.
 */
export function showDialogue(scene: Phaser.Scene, lines: DialogueLine[]): Promise<void> {
  return runDialogue(scene, lines).then(() => undefined);
}

/**
 * Ask a question in the dialogue box (D-060: questions go through the one text box too).
 * The question types out in the box; on its last page a small choice menu opens just above the
 * box's right corner. Resolves with the chosen index. B / cancel picks the last choice ("No").
 */
export function askDialogue(scene: Phaser.Scene, line: DialogueLine | string, choices: string[] = ['Yes', 'No']): Promise<number> {
  const l = typeof line === 'string' ? { text: line } : line;
  return runDialogue(scene, [l], choices.length ? choices : ['OK']);
}

const DLG_W = NATIVE_WIDTH - 8;
const DLG_H = 52;

function runDialogue(scene: Phaser.Scene, lines: DialogueLine[], choices?: string[]): Promise<number> {
  return new Promise((resolve) => {
    const W = DLG_W;
    const H = DLG_H;
    const boxY = NATIVE_HEIGHT - H - 4;
    const box = new UiWindow(scene, 4, boxY, W, H);
    box.setDepth(UI_DEPTH + 20);

    // Portrait frame: dark outer line, light bevel, then the 32x32 face.
    const pFrame = scene.add.graphics();
    pFrame.fillStyle(C.winInk).fillRect(6, 8, 36, 36);
    pFrame.fillStyle(C.winLt).fillRect(7, 9, 34, 34);
    pFrame.fillStyle(C.winMid).fillRect(8, 10, 33, 33);
    pFrame.fillStyle(C.winDeep).fillRect(8, 10, 32, 32);
    box.add(pFrame);

    const name = new PixelText(scene, 0, 7, '', { color: UiColor.gold });
    const body = new PixelText(scene, 0, 19, '');
    box.add([name, body]);

    // Blinking "more" arrow.
    const more = scene.add.graphics();
    more.fillStyle(C.winInk).fillRect(-1, -1, 7, 2).fillRect(0, 1, 5, 1).fillRect(1, 2, 3, 1).fillRect(2, 3, 1, 1);
    more.fillStyle(UiColor.gold).fillRect(0, 0, 5, 1).fillRect(1, 1, 3, 1).fillRect(2, 2, 1, 1);
    more.setPosition(W - 13, H - 11);
    box.add(more);

    let portrait: Phaser.GameObjects.Image | undefined;
    type Page = { speaker?: string; portrait?: string; text: string };
    const pages: Page[] = [];
    for (const line of lines) {
      const hasPortrait = !!(line.portrait && scene.textures.exists(line.portrait));
      const tx = hasPortrait ? 48 : 8;
      const maxLines = line.speaker ? 3 : 4;
      const wrapped = wrapText(line.text, W - tx - 8).split('\n');
      for (let i = 0; i < wrapped.length; i += maxLines) {
        pages.push({ speaker: line.speaker, portrait: hasPortrait ? line.portrait : undefined, text: wrapped.slice(i, i + maxLines).join('\n') });
      }
    }
    if (pages.length === 0) pages.push({ text: '' });

    let i = 0;
    let shown = 0;
    let full = '';
    let blink = 0;
    let menu: Menu | undefined;
    let finished = false;
    const onLastPage = () => i === pages.length - 1;

    const finish = (result: number) => {
      if (finished) return;
      finished = true;
      off();
      timer.remove();
      menu?.destroy();
      box.destroy();
      resolve(result);
    };
    // Question mode: once the last page is fully shown, the choices open above the box corner.
    const openChoices = () => {
      if (!choices || menu || finished) return;
      const width = Math.max(...choices.map((c) => c.length)) * FONT_CELL_W + 26;
      const height = choices.length * Menu.ROW_H + UiWindow.PAD * 2;
      menu = new Menu(scene, 4 + W - width, boxY - height, choices.map((label) => ({ label })), {
        width,
        onSelect: (k) => finish(k),
        onCancel: () => finish(choices.length - 1),
      });
      menu.setDepth(UI_DEPTH + 25);
    };

    const timer = scene.time.addEvent({
      delay: 22,
      loop: true,
      callback: () => {
        if (shown < full.length) {
          shown++;
          // newlines and spaces are free so the rhythm follows the letters
          while (shown < full.length && (full[shown - 1] === '\n' || full[shown - 1] === ' ')) shown++;
          body.setText(full.slice(0, shown));
          if (shown >= full.length && choices && onLastPage()) openChoices();
        }
        blink = (blink + 1) % 24;
        more.setVisible(shown >= full.length && blink < 14 && !(choices && onLastPage()));
      },
    });
    const render = () => {
      const page = pages[i];
      portrait?.destroy();
      portrait = undefined;
      let tx = 8;
      if (page.portrait) {
        portrait = scene.add.image(8, 10, page.portrait).setOrigin(0);
        box.add(portrait);
        tx = 48;
      }
      pFrame.setVisible(!!page.portrait);
      name.setX(tx).setText(page.speaker ?? '');
      body.setX(tx).setY(page.speaker ? 19 : 8);
      full = page.text;
      shown = 0;
      body.setText('');
      more.setVisible(false);
      if (full.length === 0 && choices && onLastPage()) openChoices();
    };
    const off = input.onPress((a) => {
      if (menu || finished) return; // the choice menu owns input once it is open
      if (a !== 'confirm' && a !== 'cancel') return;
      if (shown < full.length) {
        shown = full.length;
        body.setText(full);
        if (choices && onLastPage()) openChoices();
        return;
      }
      if (choices && onLastPage()) {
        openChoices();
        return;
      }
      i++;
      if (i >= pages.length) finish(-1);
      else render();
    });
    render();
  });
}

const mix = (a: number, b: number, t: number) => {
  const ch = (s: number) => Math.round((((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) / 8) * 8;
  return (Math.min(248, ch(16)) << 16) | (Math.min(248, ch(8)) << 8) | Math.min(248, ch(0));
};

/** A horizontal stat bar (HP, Mana). */
export class StatBar extends Phaser.GameObjects.Container {
  private fill: Phaser.GameObjects.Rectangle;
  private hi: Phaser.GameObjects.Rectangle;
  private lo: Phaser.GameObjects.Rectangle;
  private max: number;
  private shown = 0;
  private tween?: Phaser.Tweens.Tween;

  constructor(scene: Phaser.Scene, x: number, y: number, private barW: number, value: number, max: number, private color: number = UiColor.green) {
    super(scene, x, y);
    this.max = max;
    // Frame: dark outline, recessed track with a shadowed top row.
    const frame = scene.add.rectangle(-1, -1, barW + 2, 6, C.winInk).setOrigin(0);
    const track = scene.add.rectangle(0, 0, barW, 4, 0x282840).setOrigin(0);
    const trackTop = scene.add.rectangle(0, 0, barW, 1, 0x101020).setOrigin(0);
    this.fill = scene.add.rectangle(0, 0, barW, 4, color).setOrigin(0);
    this.hi = scene.add.rectangle(0, 0, barW, 1, color).setOrigin(0);
    this.lo = scene.add.rectangle(0, 3, barW, 1, color).setOrigin(0);
    this.add([frame, track, trackTop, this.fill, this.hi, this.lo]);
    this.setValue(value, false);
    this.setScrollFactor(0).setDepth(UI_DEPTH);
    scene.add.existing(this);
  }

  setValue(value: number, animate = true, max = this.max): this {
    this.max = max;
    const w = Math.max(0, Math.round((this.barW * Math.max(0, value)) / Math.max(1, max)));
    const base = value / max <= 0.25 && this.color === UiColor.green ? UiColor.red : this.color;
    this.fill.setFillStyle(base);
    this.hi.setFillStyle(mix(base, 0xffffff, 0.45));
    this.lo.setFillStyle(mix(base, 0x000000, 0.35));
    this.tween?.stop();
    if (animate) {
      const proxy = { w: this.shown };
      this.tween = this.scene.tweens.add({ targets: proxy, w, duration: 300, onUpdate: () => this.applyWidth(proxy.w) });
    } else this.applyWidth(w);
    return this;
  }

  private applyWidth(w: number) {
    this.shown = w;
    const px = Math.round(w);
    for (const r of [this.fill, this.hi, this.lo]) {
      r.setVisible(px > 0);
      r.setSize(Math.max(1, px), r === this.fill ? 4 : 1);
    }
  }
}

/**
 * A number that pops up and floats away (damage, healing, XP). World-space by default.
 * Kept for the slice's old scenes; nothing new may use it (D-060: every result goes through the one text box).
 */
export function floatText(scene: Phaser.Scene, x: number, y: number, text: string, color: number = UiColor.white, screenSpace = false): void {
  const t = new PixelText(scene, x, y, text, { color, align: 'center' });
  if (!screenSpace) t.setScrollFactor(1);
  t.setDepth(UI_DEPTH + 30);
  scene.tweens.add({ targets: t, y: y - 14, alpha: 0, duration: 900, ease: 'Cubic.easeOut', onComplete: () => t.destroy() });
}

/** Full-screen fade helper for scene transitions. */
export function fadeTo(scene: Phaser.Scene, next: string, data?: object, ms = 250): void {
  scene.cameras.main.fadeOut(ms, 0, 0, 0);
  scene.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => scene.scene.start(next, data));
}
