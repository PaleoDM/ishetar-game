import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { attachKeyboard, input, isDirection, type Action } from './input';

type Handler = (e: { code: string; repeat?: boolean; preventDefault: () => void }) => void;

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubGlobal('window', {
    setTimeout: globalThis.setTimeout.bind(globalThis),
    clearTimeout: globalThis.clearTimeout.bind(globalThis),
    setInterval: globalThis.setInterval.bind(globalThis),
    clearInterval: globalThis.clearInterval.bind(globalThis),
  });
});
afterEach(() => {
  input.releaseAll();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function record(): { log: [Action, boolean][]; off: () => void } {
  const log: [Action, boolean][] = [];
  return { log, off: input.onPress((a, r) => log.push([a, r])) };
}

describe('input hub', () => {
  it('emits a press once and tracks it as held', () => {
    const { log, off } = record();
    input.press('confirm');
    input.press('confirm');
    expect(log).toEqual([['confirm', false]]);
    expect(input.isHeld('confirm')).toBe(true);
    input.release('confirm');
    expect(input.isHeld('confirm')).toBe(false);
    off();
  });

  it('auto-repeats a held direction after the delay, and stops on release', () => {
    const { log, off } = record();
    input.press('down');
    vi.advanceTimersByTime(279);
    expect(log).toHaveLength(1);
    vi.advanceTimersByTime(1 + 110 * 2);
    expect(log.map((l) => l[1])).toEqual([false, true, true]);
    input.release('down');
    vi.advanceTimersByTime(1000);
    expect(log).toHaveLength(3);
    off();
  });

  it('does not auto-repeat buttons', () => {
    const { log, off } = record();
    input.press('confirm');
    vi.advanceTimersByTime(2000);
    expect(log).toHaveLength(1);
    input.release('confirm');
    off();
  });

  it('heldDirection is the most recently pressed direction still held', () => {
    expect(input.heldDirection()).toBeNull();
    input.press('left');
    input.press('up');
    expect(input.heldDirection()).toBe('up');
    input.release('up');
    expect(input.heldDirection()).toBe('left');
    input.release('left');
    expect(input.heldDirection()).toBeNull();
  });

  it('releaseAll lets go of everything and cancels repeats', () => {
    const { log, off } = record();
    input.press('right');
    input.press('cancel');
    input.releaseAll();
    expect(input.isHeld('right')).toBe(false);
    expect(input.isHeld('cancel')).toBe(false);
    vi.advanceTimersByTime(2000);
    expect(log).toHaveLength(2);
    off();
  });

  it('stops notifying a listener once it unsubscribes', () => {
    const { log, off } = record();
    off();
    input.press('menu');
    input.release('menu');
    expect(log).toHaveLength(0);
  });

  it('knows which actions are directions', () => {
    expect(['up', 'down', 'left', 'right'].every((d) => isDirection(d as Action))).toBe(true);
    expect((['confirm', 'cancel', 'menu'] as Action[]).some(isDirection)).toBe(false);
  });
});

describe('attachKeyboard', () => {
  it('maps keys to actions, ignores key repeat and releases on blur', () => {
    const handlers: Record<string, Handler> = {};
    vi.stubGlobal('window', {
      setTimeout: globalThis.setTimeout.bind(globalThis),
      clearTimeout: globalThis.clearTimeout.bind(globalThis),
      setInterval: globalThis.setInterval.bind(globalThis),
      clearInterval: globalThis.clearInterval.bind(globalThis),
      addEventListener: (type: string, fn: Handler) => {
        handlers[type] = fn;
      },
    });
    attachKeyboard();
    const { log, off } = record();
    const key = (code: string, repeat = false) => handlers.keydown({ code, repeat, preventDefault: () => undefined });
    const hot: string[] = [];
    const offHot = input.onHotkey((h) => hot.push(h));
    key('ArrowUp');
    key('ArrowUp', true);
    key('Enter');
    key('KeyP'); // unmapped
    expect(log.map((l) => l[0])).toEqual(['up', 'confirm']);
    // W, M, I, A, S, D and Q are the battle's hotkeys, not directions or the menu (D-232); Escape is cancel and the menu
    for (const c of ['KeyW', 'KeyM', 'KeyI', 'KeyA', 'KeyS', 'KeyD', 'KeyQ']) key(c);
    key('KeyW', true); // a held key does not repeat a hotkey
    expect(hot).toEqual(['wait', 'move', 'item', 'ability1', 'ability2', 'ability3', 'menuToggle']);
    expect(log.map((l) => l[0])).toEqual(['up', 'confirm']);
    key('Escape');
    expect(log.map((l) => l[0])).toEqual(['up', 'confirm', 'cancel']);
    handlers.keyup({ code: 'Enter', preventDefault: () => undefined });
    expect(input.isHeld('confirm')).toBe(false);
    (handlers.blur as unknown as () => void)();
    expect(input.isHeld('up')).toBe(false);
    off();
    offHot();
  });
});
