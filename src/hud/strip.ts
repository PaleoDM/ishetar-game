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

/**
 * The turn strip's two rows (D-233, the user: "the mobile version is just strictly better"): the round box with NOW and NEXT and
 * their names on top, every other face in order below. Desktop uses it too whenever the panel has room for it over two rows of
 * party cards; only a panel too short for that falls back to one row of faces, with no names. Pure, so the fit can be tested.
 */
export function twoRowStrip(panelH: number, s: { strip: number; minCard: number; margin: number; gap: number }): boolean {
  return panelH >= s.strip + 2 * s.minCard + 2 * s.margin + 2 * s.gap;
}

/** How many face chips fit in a row from `fromX`, at this pitch, leaving `endRoom` px at the end for the "+n" or next-round mark. */
export function queueFit(fromX: number, s: { width: number; margin: number; pad: number; endRoom: number; pitch: number }): number {
  return Math.max(0, Math.floor((s.width - s.margin - s.pad - s.endRoom - fromX) / s.pitch));
}
