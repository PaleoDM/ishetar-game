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
  /** Who the camera centres on for this line (a hero, unit, enemy tag or prop), when it is not the speaker. */
  focus?: string;
  text: string;
}

/** The token that names the hero the player chose (D-136): "Oh {hero}, nice to see you!". Filled by engine/text.ts. */
export const HERO_TOKEN = '{hero}';

/** A line's words: an `@<id>` reference is read from text.json, then `{hero}` is filled (before a hero is chosen it reads "adventurer"). */
export function fillTokens(text: string, s: Pick<Session, 'leader' | 'party'> = session): string {
  return fillVars(expandRef(text), { hero: heroNameOf(s) });
}

/**
 * Whether dialogue may show this art's portrait (D-193, D-198, note 25). A campaign with an approved-portraits list shows only those;
 * everyone else talks with no portrait, so a stand-in can't come back. A campaign without the list shows every portrait it has.
 */
export function portraitApproved(artId: string, c = campaign()): boolean {
  return !c.approvedPortraits || c.approvedPortraits.includes(artId);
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
    // A hero's approval is the hero's own art (a story `setHeroArt` costume shows the same hero), an NPC's is the portrait art itself.
    const approved = npc ? !!art && portraitApproved(art) : hero ? portraitApproved(hero.art) : false;
    const key = art && approved ? portraitKey(art) : undefined;
    if (key) out.portrait = key;
  } else if (l.label) out.speaker = l.label;
  if (l.focus) out.focus = l.focus;
  if (l.portrait) {
    const key = portraitApproved(l.portrait) ? portraitKey(l.portrait) : undefined;
    if (key) out.portrait = key;
  }
  return out;
}

export const resolveLines = (lines: DialogueLine[]): UiLine[] => lines.map(resolveLine);
