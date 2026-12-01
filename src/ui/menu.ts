import Phaser from 'phaser';
import { onQaSettle } from '../platform/qa';
import { input, type Action } from '../platform/input';
import { UiKey } from '../art/keys';
import { fitMenuWidth } from './menuWidth';
import { audio } from '../audio';
import { C } from '../art/palette';
import { PixelText, UI_DEPTH, UiColor } from './text';
import { UiWindow } from './window';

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
  /** Left / right on the highlighted row (value pickers, e.g. settings). Held keys don't repeat it. */
  onSide?: (index: number, direction: -1 | 1) => void;
  /** Called whenever the highlighted index changes (for help text / previews). */
  onHighlight?: (index: number) => void;
  startIndex?: number;
  /**
   * Show at most this many rows and scroll the list under the cursor (small arrows at the window's right edge say
   * there is more). Omit to show every row.
   */
  maxVisible?: number;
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
  /** Index of the first visible row (always 0 unless `maxVisible` is smaller than the list). */
  private top = 0;
  private readonly visibleRows: number;
  private rows: PixelText[] = [];
  private details: PixelText[] = [];
  private moreUp: Phaser.GameObjects.Graphics;
  private moreDown: Phaser.GameObjects.Graphics;
  private cursor: Phaser.GameObjects.Sprite;
  private bob: Phaser.Time.TimerEvent;
  private enabled = true;
  private unsubscribe: () => void;
  readonly win: UiWindow;

  constructor(scene: Phaser.Scene, x: number, y: number, private items: MenuItem[], private opts: MenuOptions) {
    super(scene, x, y);
    const width = fitMenuWidth(items, opts.width ?? 96, UiWindow.PAD);
    this.visibleRows = Math.max(1, Math.min(items.length, opts.maxVisible ?? items.length));
    const height = this.visibleRows * Menu.ROW_H + UiWindow.PAD * 2;
    this.win = new UiWindow(scene, 0, 0, width, height);
    this.add(this.win);
    for (let i = 0; i < this.visibleRows; i++) {
      const ty = UiWindow.PAD + i * Menu.ROW_H + ROW_TEXT_DY;
      const row = new PixelText(scene, UiWindow.PAD + 8, ty, '');
      const d = new PixelText(scene, width - UiWindow.PAD, ty, '', { align: 'right' });
      this.rows.push(row);
      this.details.push(d);
      this.add([row, d]);
    }
    // Scroll arrows sit in the window's padding, clear of the rows' text.
    const arrow = (up: boolean, y: number) => {
      const g = scene.add.graphics();
      g.fillStyle(C.winInk);
      if (up) g.fillRect(1, 0, 3, 3).fillRect(0, 1, 5, 2).fillRect(2, -1, 1, 1);
      else g.fillRect(1, 0, 3, 3).fillRect(0, 0, 5, 2).fillRect(2, 3, 1, 1);
      g.fillStyle(UiColor.gold);
      if (up) g.fillRect(2, 0, 1, 1).fillRect(1, 1, 3, 1).fillRect(0, 2, 5, 1);
      else g.fillRect(0, 0, 5, 1).fillRect(1, 1, 3, 1).fillRect(2, 2, 1, 1);
      g.setPosition(width - UiWindow.PAD - 5, y).setVisible(false);
      this.add(g);
      return g;
    };
    this.moreUp = arrow(true, 2);
    this.moreDown = arrow(false, height - 5);
    this.cursor = scene.add.sprite(UiWindow.PAD - 3, 0, UiKey.cursor, 0).setOrigin(0);
    this.add(this.cursor);
    let bobFrame = 0;
    this.bob = scene.time.addEvent({
      delay: 260,
      loop: true,
      callback: () => this.cursor.setFrame((bobFrame ^= 1)),
    });
    const offQa = onQaSettle(() => {
      this.cursor.setFrame((bobFrame = 0));
    });
    this.once(Phaser.GameObjects.Events.DESTROY, offQa);
    this.index = Math.min(opts.startIndex ?? 0, items.length - 1);
    this.top = Math.max(0, Math.min(this.index - this.visibleRows + 1, items.length - this.visibleRows));
    this.moveCursor(0);
    this.setScrollFactor(0).setDepth(UI_DEPTH + 10);
    scene.add.existing(this);
    this.unsubscribe = input.onPress((a, repeat) => this.handle(a, repeat));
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

  private handle(a: Action, repeat = false) {
    if (!this.enabled || !this.visible) return;
    if ((a === 'left' || a === 'right') && !repeat) this.opts.onSide?.(this.index, a === 'left' ? -1 : 1);
    else if (a === 'up' || a === 'down') {
      if (this.items.length > 1) audio.playSfx('menuMove');
      this.moveCursor(a === 'up' ? -1 : 1);
    } else if (a === 'confirm') {
      if (!this.items[this.index].disabled) {
        audio.playSfx('confirm');
        this.opts.onSelect(this.index);
      }
    } else if (a === 'cancel' && this.opts.onCancel) {
      audio.playSfx('cancel');
      this.opts.onCancel();
    }
  }

  private moveCursor(delta: number) {
    const n = this.items.length;
    this.index = (this.index + delta + n) % n;
    if (this.index < this.top) this.top = this.index;
    else if (this.index >= this.top + this.visibleRows) this.top = this.index - this.visibleRows + 1;
    this.paint();
    this.cursor.setY(UiWindow.PAD + (this.index - this.top) * Menu.ROW_H + ROW_TEXT_DY - 1);
    this.opts.onHighlight?.(this.index);
  }

  /** Write the visible window of the list into the row texts. */
  private paint() {
    for (let i = 0; i < this.visibleRows; i++) {
      const item = this.items[this.top + i];
      if (!item) continue;
      this.rows[i].setText(item.label).setColor(item.disabled ? UiColor.dim : UiColor.white);
      this.details[i].setText(item.detail ?? '').setColor(item.disabled ? UiColor.dim : UiColor.gray);
    }
    this.moreUp.setVisible(this.top > 0);
    this.moreDown.setVisible(this.top + this.visibleRows < this.items.length);
  }
}
