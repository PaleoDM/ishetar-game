import { dialogueProblem } from '../lib/dialogueCheck.mjs';

// A headless-browser session driven by a fake clock. Phaser's loop runs on requestAnimationFrame and its tweens
// and timers on the page clock, so with Playwright's clock installed at time 0 and advanced by hand the game
// renders the same frames every run: no fixed real-time sleeps, no flaky tween phases. Waiting is on game
// state (an expression that becomes true), never on a delay.
export class Session {
  constructor(page, errors) {
    this.page = page;
    this.errors = errors;
    this.shots = [];
  }

  /** Advance the page clock by `ms` of game time. */
  async advance(ms) {
    for (let left = ms; left > 0; left -= 1000) await this.page.clock.runFor(Math.min(1000, left));
  }

  /** Real-time wait until the Phaser game object exists (no game time passes meanwhile, so animation phase is the same every run). */
  async booted(timeout = 60000) {
    try {
      await this.page.waitForFunction(() => typeof window.game?.scene?.isActive === 'function', null, { timeout });
    } catch {
      throw new Error(`the game never started (no window.game after ${timeout} ms). Page errors: ${this.errors.slice(0, 3).join(' | ') || 'none'}`);
    }
  }

  /** Step game time until `expr` (JS source, evaluated in the page) is truthy. Fails after `timeout` ms of game time. */
  async until(expr, { timeout = 15000, step = 50, what = expr } = {}) {
    for (let t = 0; t <= timeout; t += step) {
      const ok = await this.page.evaluate(`(() => { try { return !!(${expr}); } catch { return false; } })()`);
      if (ok) return t;
      if (this.errors.length) throw new Error(`page error while waiting for ${what}: ${this.errors[0]}`);
      await this.advance(step);
    }
    throw new Error(`timed out after ${timeout} ms of game time waiting for ${what}`);
  }

  /** Press and release a key in game time. */
  async key(k, { hold = 60, after = 160 } = {}) {
    await this.page.keyboard.down(k);
    await this.advance(hold);
    await this.page.keyboard.up(k);
    await this.advance(after);
  }

  /** Run JS in the page. */
  eval(expr, arg) {
    return this.page.evaluate(expr, arg);
  }

  /** Take a named screenshot (PNG buffer). Compared with its baseline later by the runner. */
  async shot(name, opts = {}) {
    // Bring every timing-dependent visual to one fixed state first (src/platform/qa.ts: idle frames, cursor bob, tile shimmer, typed
    // text, the "more" arrow, a portrait's mouth; the scene clocks are paused), let two frames paint it, capture, then put time back.
    // A shot therefore never depends on how many timer ticks the page had run. `settle: false` takes the page as it is.
    const settle = opts.settle !== false && (await this.page.evaluate(() => typeof window.__qa?.settle === 'function'));
    if (settle) {
      await this.page.evaluate(() => window.__qa.settle());
      await this.page.clock.runFor(40);
    }
    // D-194: a dialogue shot fails when the box is hiding its speaker (or the scene's focus).
    const dialogue = await this.page.evaluate(() => window.__dialogue ?? null);
    const hidden = dialogue ? dialogueProblem(dialogue, name) : null;
    if (hidden) {
      await this.page.screenshot({ animations: 'disabled', caret: 'initial' }).then((b) => this.shots.push({ name: `${name}--HIDES-SPEAKER`, buf: b })).catch(() => {});
      throw new Error(hidden);
    }
    let buf;
    try {
      buf = await this.page.screenshot({ animations: 'disabled', caret: 'initial' });
    } finally {
      if (settle) await this.page.evaluate(() => window.__qa.thaw());
    }
    this.shots.push({ name, buf, tolerance: opts.tolerance, mask: opts.mask });
    return buf;
  }
}

/** Shorthand waits used by screens.json: "scene:Field", "battle:menu", or a raw expression. */
export function waitExpr(w) {
  if (typeof w === 'object') return w.expr;
  const m = /^scene:(\w+)$/.exec(w);
  if (m) return `window.game?.scene?.isActive?.('${m[1]}')`;
  if (w === 'battle:menu') return `window.__battle?.mode === 'menu'`;
  if (w === 'battle:hero-menu') return `window.__battle?.mode === 'menu' && window.__battle.state?.turn?.unitId === 'wren'`;
  if (w === 'battle:ready') return `window.__battle?.state?.turn || window.__battle?.mode === 'menu'`;
  return w;
}
