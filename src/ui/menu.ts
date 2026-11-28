import Phaser from 'phaser';
import { input, type Action } from '../platform/input';
import { UiKey } from '../art/keys';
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
    else if (a === 'up') this.moveCursor(-1);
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
