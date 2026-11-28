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
