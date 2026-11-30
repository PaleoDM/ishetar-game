import type { HudTurnEntry } from './bus';

/**
 * The turn strip's reading of a round's order (D-045, playtest note 13): who acts now, who's next, and the rest of the round after
 * them. Units that have acted this round, or are down, have left it; before the first turn of a round there is no "now". Pure.
 */
export function stripQueue(order: HudTurnEntry[]): { now: HudTurnEntry | undefined; next: HudTurnEntry | undefined; rest: HudTurnEntry[] } {
  const queue = order.filter((e) => e.active || (!e.done && !e.knockedOut));
  const now = queue[0]?.active ? queue[0] : undefined;
  const after = now ? queue.slice(1) : queue;
  return { now, next: after[0], rest: after.slice(1) };
}
