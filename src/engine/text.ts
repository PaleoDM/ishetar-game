/**
 * PLAYER-FACING TEXT FROM CONTENT (Q-22). The front door's words (the title, Miss Tibbets, the hero choice, the opening, the shrine, a
 * menu's labels) live in the campaign's `text.json`, keyed by their id in the story script (`tibbets.intro.1`, `town.rowena.1`), so
 * the PM can apply the user's edits by id and the story-script tool round-trips them. A dialogue or narration line may hold
 * `@<id>` instead of words; it reads the entry. `{hero}` is the chosen hero's name and `{n}` a slot number.
 *
 * A campaign with no `text.json` (the slice) gets the small generic FALLBACK below, so its title and save screen still read.
 */
import { campaign } from '../campaign';
import { session, type Session } from './session';

export const FALLBACK: Record<string, string | string[]> = {
  'title.prompt': 'Press Start',
  'title.credit': '',
  'tibbets.intro.1': 'Welcome in.',
  'tibbets.ask': 'Pick a slot to begin.',
  'tibbets.continue': 'Which tale shall we continue?',
  'tibbets.slot-menu': ['Continue', 'Export', 'Delete'],
  'tibbets.delete-ask': 'Delete Slot {n}? This cannot be undone.',
  'tibbets.deleted': 'Slot {n} is empty again.',
  'tibbets.new-ask': 'Begin a new adventure in slot {n}?',
  'tibbets.new-ask.choices': ['Begin', 'Not yet'],
  'tibbets.import-where': 'I can read it. Which slot should I copy it into?',
  'tibbets.import-replace': 'Slot {n} already holds a save. Replace it?',
  'tibbets.imported': 'Done. Slot {n} holds your save.',
  'tibbets.export-fail': "I couldn't read that slot, so I can't copy it out.",
  'tibbets.load-fail': "I can't open that slot. It is damaged.",
  'tibbets.hero-ask': 'Which of our heroes are you?',
  'herochoice.labels': [],
  'tibbets.picked': '{hero} shall be our protagonist!',
  'town.shrine.overwrite': "Overwrite {hero}'s tale in Slot {n}?",
  'town.shrine.saved': '*Your progress has been recorded by the bards.*',
  'town.shrine.save-fail': '*The bards seem distracted. Your progress could not be recorded.*',
  'menu.field': ['Party', 'Inventory', 'Guide', 'Settings', 'Close'],
};

export interface TextVars {
  n?: number;
  hero?: string;
}

const entry = (id: string): string | string[] | undefined => campaign().text?.[id] ?? FALLBACK[id];

/** The chosen hero's name, or "adventurer" before one is chosen. */
export function heroNameOf(s: Pick<Session, 'leader' | 'party'> = session): string {
  const id = s.leader || s.party[0]?.id;
  return (id && campaign().heroes[id]?.name) || 'adventurer';
}

/** Fill `{hero}` and `{n}`. */
export function fillVars(text: string, v: TextVars = {}): string {
  let out = text;
  if (out.includes('{hero}')) out = out.split('{hero}').join(v.hero ?? heroNameOf());
  if (out.includes('{n}') && v.n !== undefined) out = out.split('{n}').join(String(v.n));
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
