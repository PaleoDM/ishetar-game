/**
 * Test-only hooks for the screenshot gate (Q-28). Nothing here runs in play: the page only calls `window.__qa.settle()` from the
 * QA harness, just before it takes a screenshot, and `window.__qa.thaw()` right after it.
 *
 * `settle()` brings every timing-dependent visual to one fixed state, so a shot cannot depend on how many timer ticks have passed:
 *   - modules that animate on a timer (idle frames, the cursor bob, tile shimmer, the "more" arrow, typed text, a portrait's mouth)
 *     register a settler with `onQaSettle`; it puts them in their rest state and may return a function that undoes it;
 *   - every looping tween is rewound to its start;
 *   - every active scene's clock and tween manager is paused, so the frame the harness renders next holds still.
 * `thaw()` runs the undo functions and resumes the clocks, so the script goes on exactly as it would without the shot.
 */
import type Phaser from 'phaser';

type Undo = void | (() => void);
type Settler = () => Undo;

const settlers = new Set<Settler>();
let undo: (() => void)[] = [];

/** Register a settler. It runs when the harness settles the page; the returned function unregisters it. */
export function onQaSettle(fn: Settler): () => void {
  settlers.add(fn);
  return () => settlers.delete(fn);
}

/** Register a settler that lives as long as `scene` does. */
export function onQaSettleScene(scene: Phaser.Scene, fn: Settler): void {
  const off = onQaSettle(fn);
  scene.events.once('shutdown', off);
  scene.events.once('destroy', off);
}

export function qaSettle(game: Phaser.Game): void {
  qaThaw();
  for (const fn of [...settlers]) {
    const u = fn();
    if (u) undo.push(u);
  }
  for (const scene of game.scene.getScenes(true)) {
    for (const tw of scene.tweens.getTweens()) if (tw.isInfinite) tw.seek(0);
    const time = scene.time;
    const tweens = scene.tweens;
    const wasTime = time.paused;
    const wasTweens = tweens.paused;
    time.paused = true;
    tweens.paused = true;
    undo.push(() => {
      time.paused = wasTime;
      tweens.paused = wasTweens;
    });
  }
}

export function qaThaw(): void {
  const list = undo;
  undo = [];
  for (const u of list.reverse()) u();
}

/** Called once at boot; adds the two entry points the harness calls. */
export function installQaHooks(game: Phaser.Game): void {
  Object.assign(window as unknown as Record<string, unknown>, { __qa: { settle: () => qaSettle(game), thaw: () => qaThaw() } });
}
