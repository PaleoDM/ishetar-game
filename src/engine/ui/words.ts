/**
 * The UI pieces' words (playtest notes 3, 4, 7 and 13): every label a card, a status page or a guide table shows is a `text.json`
 * entry, read from the campaign it is given rather than the active one, so the models stay pure and testable. A missing entry
 * reads as its id, so a gap shows on screen instead of hiding.
 */
import type { Campaign, DiceSpec } from '../../campaign';
import { fillVars, type TextVars } from '../text';

/** One `text.json` entry of campaign `c`, its `{name}` placeholders filled. */
export function words(c: Pick<Campaign, 'text'>, id: string, v: TextVars = {}): string {
  const e = c.text?.[id];
  return fillVars(Array.isArray(e) ? e.join(' ') : (e ?? id), v);
}

/** True when campaign `c` has this entry (so a caller can fall back to another one). */
export const hasWords = (c: Pick<Campaign, 'text'>, id: string): boolean => c.text?.[id] !== undefined;

const isDice = (v: unknown): v is DiceSpec => !!v && typeof v === 'object' && 'count' in v && 'sides' in v && 'fixed' in v;

/**
 * Dice the way a player reads them: "2d6", "1d4+2", "5". (The rules' `formatDice` writes the fixed part first for the
 * content files; the screen uses the tabletop order.) A plain number passes through, so a duration can be a number or dice.
 */
export function showDice(v: DiceSpec | number | string): string {
  if (typeof v === 'number' || typeof v === 'string') return String(v);
  if (!isDice(v)) return String(v);
  if (v.count <= 0) return String(v.fixed);
  const die = `${v.count}d${v.sides}`;
  return v.fixed > 0 ? `${die}+${v.fixed}` : v.fixed < 0 ? `${die}${v.fixed}` : die;
}

/** A value that may be dice: the dice shown, anything else as text. */
export const showValue = (v: unknown): string => (isDice(v) ? showDice(v) : String(v));

/** "+3", "0", "-1": a modifier. */
export const signed = (n: number): string => (n > 0 ? `+${n}` : String(n));

/**
 * Join a list the way a card reads it: "a; b" (`semi`), "a, b" (`comma`) or "a or b" (`or`). The separator words are text.json
 * entries without their spaces (`card.sep.*`), so the story-script tool round-trips them; the spacing is added here.
 */
export function joinWords(c: Pick<Campaign, 'text'>, parts: string[], how: 'semi' | 'comma' | 'or' | 'and'): string {
  const sep = words(c, `card.sep.${how}`);
  return parts.join(how === 'or' || how === 'and' ? ` ${sep} ` : `${sep} `);
}
