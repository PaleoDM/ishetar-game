/**
 * Dialogue lines from content -> the UI kit's lines: a speaker id becomes its name and portrait
 * texture, a label becomes the name. Every line then goes through the one box (D-060).
 */
import { campaign, type DialogueLine } from '../../campaign';
import { portraitKey } from '../art';
import { heroArtId, session, type Session } from '../session';
import { expandRef, fillVars, heroNameOf } from '../text';

export interface UiLine {
  /** The raw speaker id (an npc or a hero), so the scene can find the speaker on screen (D-194). */
  who?: string;
  speaker?: string;
  portrait?: string;
  text: string;
}

/** The token that names the hero the player chose (D-136): "Oh {hero}, nice to see you!". Filled by engine/text.ts. */
export const HERO_TOKEN = '{hero}';

/** A line's words: an `@<id>` reference is read from text.json, then `{hero}` is filled (before a hero is chosen it reads "adventurer"). */
export function fillTokens(text: string, s: Pick<Session, 'leader' | 'party'> = session): string {
  return fillVars(expandRef(text), { hero: heroNameOf(s) });
}

export function resolveLine(l: DialogueLine): UiLine {
  const c = campaign();
  const out: UiLine = { text: fillTokens(l.text) };
  if (l.speaker) {
    out.who = l.speaker;
    const npc = c.npcs[l.speaker];
    const hero = c.heroes[l.speaker];
    out.speaker = npc?.name ?? hero?.name ?? l.speaker;
    const art = npc ? npc.portrait : hero ? heroArtId(l.speaker) : undefined;
    const key = art ? portraitKey(art) : undefined;
    if (key) out.portrait = key;
  } else if (l.label) out.speaker = l.label;
  if (l.portrait) {
    const key = portraitKey(l.portrait);
    if (key) out.portrait = key;
  }
  return out;
}

export const resolveLines = (lines: DialogueLine[]): UiLine[] => lines.map(resolveLine);
