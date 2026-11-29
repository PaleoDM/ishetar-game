/**
 * PLAYER-FACING TEXT FROM CONTENT (Q-22). The front door's words (the title, Miss Tibbets, the hero choice, the opening, the shrine, a
 * menu's labels) live in the campaign's `text.json`, keyed by their id in the story script (`tibbets.intro.1`, `town.rowena.1`), so
 * the PM can apply the user's edits by id and the story-script tool round-trips them. A dialogue or narration line may hold
 * `@<id>` instead of words; it reads the entry. `{hero}` is the chosen hero's name and `{n}` a slot number.
 * The battle's own words (`battle.*`) and the field's system lines are in the same file, filled with `{name}`-style placeholders. A literal in `src/`
 * that a player reads fails `npm run check:text`.
 */
import { campaign } from '../campaign';
import { session, type Session } from './session';

/** The values a string's `{name}` placeholders take. `{hero}` falls back to the chosen hero's name. */
export type TextVars = Record<string, string | number | undefined>;

const entry = (id: string): string | string[] | undefined => campaign().text?.[id];

/** The chosen hero's name, or "adventurer" before one is chosen. */
export function heroNameOf(s: Pick<Session, 'leader' | 'party'> = session): string {
  const id = s.leader || s.party[0]?.id;
  return (id && campaign().heroes[id]?.name) || 'adventurer';
}

/** Fill `{hero}` and any other `{name}` the vars carry. A placeholder with no value is left as it is, so a gap shows. */
export function fillVars(text: string, v: TextVars = {}): string {
  let out = text;
  if (out.includes('{hero}')) out = out.split('{hero}').join(String(v.hero ?? heroNameOf()));
  for (const [k, val] of Object.entries(v)) if (k !== 'hero' && val !== undefined && out.includes(`{${k}}`)) out = out.split(`{${k}}`).join(String(val));
  return out;
}

/** A string by its story-script id, with its placeholders filled. An unknown id reads as itself, so a gap shows. */
export function textOf(id: string, v: TextVars = {}): string {
  const e = entry(id);
  return fillVars(Array.isArray(e) ? e.join(' ') : (e ?? id), v);
}

/** A list of strings (a menu's labels) by id. */
export function listOf(id: string): string[] {
  const e = entry(id);
  return Array.isArray(e) ? e : e ? [e] : [];
}

/** Expand a line's `@<id>` reference. Any other text is returned unchanged. */
export function expandRef(text: string): string {
  if (!text.startsWith('@')) return text;
  const e = campaign().text?.[text.slice(1)];
  return typeof e === 'string' ? e : text;
}
