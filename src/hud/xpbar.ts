/**
 * LIVE XP (D-079): when a hero earns XP the panel's XP bar fills from where it was to where it is now, instead of
 * jumping. This is the pure part: what to animate between two published states of one party card. A level-up
 * fills the bar to full, then restarts it from empty up to the carried-over XP.
 */
export interface XpState {
  level: number;
  xp: number;
}

export interface XpPlan {
  /** Where the bar starts (XP). */
  from: number;
  /** Where it ends (XP). */
  to: number;
  /** True when the hero levelled up: fill `from` to full, then restart at 0 and fill to `to`. */
  levelUp: boolean;
}

/** `prev` is what the card showed before (undefined for a card that was not there), `next` what it shows now. */
export function planXpBar(prev: XpState | undefined, next: XpState): XpPlan {
  if (!prev || next.level < prev.level) return { from: next.xp, to: next.xp, levelUp: false };
  if (next.level > prev.level) return { from: prev.xp, to: next.xp, levelUp: true };
  // Same level: XP only goes up within a level. Anything else (a reload, a different battle) just shows the number.
  return next.xp >= prev.xp ? { from: prev.xp, to: next.xp, levelUp: false } : { from: next.xp, to: next.xp, levelUp: false };
}

/**
 * The XP a card's bar is measured against: what the publisher said (`xpMax`), else the level's own cost. A card never falls back to a
 * guessed number, so it cannot read "0/100" at level 1 for a frame (level 2 costs 50, every later level 100).
 */
export const xpMaxOf = (m: { level: number; xpMax?: number }, xpToNext: (level: number) => number): number => m.xpMax ?? xpToNext(m.level);
