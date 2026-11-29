// The gate's "the box never hides the speaker" check (D-194). The dialogue box leaves a record of what it covers in the page
// (`window.__dialogue`, src/ui/dialogue.ts: the box, its portrait frame, and the speaker's or the scene's focus sprite, all in native screen
// pixels). A dialogue screenshot fails when that record shows the focus sprite mostly covered.

/** Largest share of the focus sprite the box may cover before a shot fails. A speck of overlap from a sprite's empty corner is fine. */
export const MAX_HIDDEN = 0.05;

const overlap = (a, b) => Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));

/** What share (0 to 1) of the focus sprite the covers hide. 0 when there is no focus. */
export function hiddenShare(info) {
  if (!info?.focus || !(info.focus.w > 0) || !(info.focus.h > 0)) return 0;
  const hidden = (info.covers ?? []).reduce((n, c) => n + overlap(info.focus, c), 0);
  return Math.min(1, hidden / (info.focus.w * info.focus.h));
}

/** An error message for a dialogue record that hides its speaker, or null. */
export function dialogueProblem(info, shotName) {
  const share = hiddenShare(info);
  if (share <= MAX_HIDDEN) return null;
  return `shot "${shotName}": the dialogue box (${info.pos}) hides ${Math.round(share * 100)}% of ${info.speaker ?? 'the scene focus'}'s sprite; it should flip to the other side (D-194)`;
}
