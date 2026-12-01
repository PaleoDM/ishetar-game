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

/** What the compact (one-row) turn strip's measurements come to, in px. */
export interface CompactStripSpec {
  /** The panel's width, its outer margin and the header's inner padding. */
  width: number;
  margin: number;
  pad: number;
  /** A face chip's size and the pitch of the chips in the queue. */
  chip: number;
  pitch: number;
  /** Where the row starts (after the round mark), and the room kept at its right end for the "+n" or next-round mark. */
  startX: number;
  endRoom: number;
  /** How many characters a NOW or NEXT name may have, and a character's width. */
  nameChars: number;
  charW: number;
}

export interface CompactStripLayout {
  nowX: number;
  nextX: number;
  /** The room for a name, in px. */
  nameW: number;
  /** Where the rest of the round's chips start, and how many fit. */
  queueX: number;
  maxQueue: number;
}

/**
 * The compact turn strip (desktop and wide browsers, a 20 px header) reads like the roomy one: NOW and NEXT each with their name and a caption
 * beside their face, then the rest of the round (note 53: this layout used to drop the names). Pure, so the fit can be tested.
 */
export function compactStripLayout(s: CompactStripSpec): CompactStripLayout {
  const nameW = s.nameChars * s.charW;
  const block = s.chip + 4 + nameW + 4;
  const nowX = s.startX;
  const nextX = nowX + block;
  const queueX = nextX + block;
  const maxQueue = Math.max(0, Math.floor((s.width - s.margin - s.pad - s.endRoom - queueX) / s.pitch));
  return { nowX, nextX, nameW, queueX, maxQueue };
}
