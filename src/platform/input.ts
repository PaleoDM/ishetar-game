/**
 * Unified input (D-058). Keyboard and the on-screen pad both feed the same seven actions.
 *
 * Two ways to read input:
 *  - input.onPress(fn): discrete presses, for menus and confirm/cancel. Directions auto-repeat
 *    while held (after REPEAT_DELAY_MS, every REPEAT_RATE_MS) so menus can be scrolled.
 *  - input.heldDirection(): the most recently pressed direction still held, for walking.
 *
 * Grid taps in battle are NOT routed here; scenes read Phaser pointer events directly.
 */

export type Direction = 'up' | 'down' | 'left' | 'right';
export type Action = Direction | 'confirm' | 'cancel' | 'menu';
export type PressListener = (action: Action, isRepeat: boolean) => void;

const DIRECTIONS: readonly Direction[] = ['up', 'down', 'left', 'right'];
const REPEAT_DELAY_MS = 280;
const REPEAT_RATE_MS = 110;

// The arrow keys move; Escape cancels and opens menus (D-232: the user's keys, as in the original game, replacing D-058's WASD
// and M). The letters W, M, I, A, S, D and Q are the battle's hotkeys (HOTKEYS), not directions.
const KEY_MAP: Record<string, Action> = {
  ArrowUp: 'up',
  ArrowDown: 'down',
  ArrowLeft: 'left',
  ArrowRight: 'right',
  Enter: 'confirm', KeyZ: 'confirm', Space: 'confirm',
  Escape: 'cancel', KeyX: 'cancel', Backspace: 'cancel',
  Tab: 'menu', ShiftRight: 'menu',
};

/** The battle's keyboard hotkeys, the original game's (D-232): Wait, Move, Item, the first three abilities, and show or hide the menu. */
export type Hotkey = 'wait' | 'move' | 'item' | 'ability1' | 'ability2' | 'ability3' | 'menuToggle';
export const HOTKEYS: Readonly<Record<string, Hotkey>> = { KeyW: 'wait', KeyM: 'move', KeyI: 'item', KeyA: 'ability1', KeyS: 'ability2', KeyD: 'ability3', KeyQ: 'menuToggle' };
/** The letter each hotkey shows beside its menu entry on a keyboard device. */
export const HOTKEY_LETTER: Readonly<Record<Hotkey, string>> = { wait: 'W', move: 'M', item: 'I', ability1: 'A', ability2: 'S', ability3: 'D', menuToggle: 'Q' };

class InputHub {
  private held = new Set<Action>();
  private dirOrder: Direction[] = [];
  private listeners = new Set<PressListener>();
  private hotListeners = new Set<(h: Hotkey) => void>();

  /** Subscribe to the battle hotkeys (keyboard only). Returns an unsubscribe function. */
  onHotkey(fn: (h: Hotkey) => void): () => void {
    this.hotListeners.add(fn);
    return () => this.hotListeners.delete(fn);
  }

  hotkey(h: Hotkey): void {
    for (const fn of [...this.hotListeners]) fn(h);
  }
  private repeatTimers = new Map<Action, { delay: number; rate?: number }>();

  /** Subscribe to presses. Returns an unsubscribe function — call it in scene shutdown. */
  onPress(fn: PressListener): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  isHeld(action: Action): boolean {
    return this.held.has(action);
  }

  /** Most recently pressed direction that is still held, or null. */
  heldDirection(): Direction | null {
    for (let i = this.dirOrder.length - 1; i >= 0; i--) {
      if (this.held.has(this.dirOrder[i])) return this.dirOrder[i];
    }
    return null;
  }

  /** Release everything (e.g. on scene change or window blur). */
  releaseAll(): void {
    for (const a of [...this.held]) this.release(a);
  }

  press(action: Action): void {
    if (this.held.has(action)) return;
    this.held.add(action);
    if (isDirection(action)) {
      this.dirOrder = this.dirOrder.filter((d) => d !== action);
      this.dirOrder.push(action);
      const delay = window.setTimeout(() => {
        const rate = window.setInterval(() => this.emit(action, true), REPEAT_RATE_MS);
        const t = this.repeatTimers.get(action);
        if (t) t.rate = rate;
      }, REPEAT_DELAY_MS);
      this.repeatTimers.set(action, { delay });
    }
    this.emit(action, false);
  }

  release(action: Action): void {
    if (!this.held.delete(action)) return;
    const t = this.repeatTimers.get(action);
    if (t) {
      window.clearTimeout(t.delay);
      if (t.rate !== undefined) window.clearInterval(t.rate);
      this.repeatTimers.delete(action);
    }
  }

  private emit(action: Action, isRepeat: boolean): void {
    for (const fn of [...this.listeners]) fn(action, isRepeat);
  }
}

export function isDirection(a: Action): a is Direction {
  return (DIRECTIONS as readonly string[]).includes(a);
}

export const input = new InputHub();

export function attachKeyboard(): void {
  window.addEventListener('keydown', (e) => {
    const hot = HOTKEYS[e.code];
    if (hot && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      if (!e.repeat) input.hotkey(hot);
      return;
    }
    const action = KEY_MAP[e.code];
    if (!action) return;
    e.preventDefault();
    if (!e.repeat) input.press(action);
  });
  window.addEventListener('keyup', (e) => {
    const action = KEY_MAP[e.code];
    if (action) input.release(action);
  });
  window.addEventListener('blur', () => input.releaseAll());
}

/** Wires the HTML pad in index.html: one D-pad surface (thumb can slide) plus A, B, START. */
export function attachTouchPad(): void {
  const dpad = document.getElementById('dpad');
  if (dpad) {
    let current: Direction | null = null;
    const setDir = (d: Direction | null) => {
      if (d === current) return;
      if (current) input.release(current);
      current = d;
      if (d) {
        input.press(d);
        navigator.vibrate?.(8);
      }
      dpad.dataset.dir = d ?? '';
    };
    const dirFromEvent = (e: PointerEvent): Direction | null => {
      const r = dpad.getBoundingClientRect();
      const dx = e.clientX - (r.left + r.width / 2);
      const dy = e.clientY - (r.top + r.height / 2);
      if (Math.hypot(dx, dy) < r.width * 0.12) return null; // dead zone
      return Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : dy > 0 ? 'down' : 'up';
    };
    dpad.addEventListener('pointerdown', (e) => {
      dpad.setPointerCapture(e.pointerId);
      setDir(dirFromEvent(e));
      e.preventDefault();
    });
    dpad.addEventListener('pointermove', (e) => {
      if (dpad.hasPointerCapture(e.pointerId)) setDir(dirFromEvent(e));
    });
    const end = () => setDir(null);
    dpad.addEventListener('pointerup', end);
    dpad.addEventListener('pointercancel', end);
  }

  document.querySelectorAll<HTMLElement>('[data-act]').forEach((el) => {
    const action = el.dataset.act as Action;
    el.addEventListener('pointerdown', (e) => {
      el.setPointerCapture(e.pointerId);
      el.classList.add('pressed');
      input.press(action);
      navigator.vibrate?.(10);
      e.preventDefault();
    });
    const end = () => {
      el.classList.remove('pressed');
      input.release(action);
    };
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
  });

  // Block iOS double-tap zoom and long-press menus anywhere on the shell.
  document.addEventListener('dblclick', (e) => e.preventDefault(), { passive: false });
  document.addEventListener('contextmenu', (e) => e.preventDefault());
}
