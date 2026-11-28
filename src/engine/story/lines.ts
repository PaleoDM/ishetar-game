/**
 * Dialogue lines from content -> the UI kit's lines: a speaker id becomes its name and portrait
 * texture, a label becomes the name. Every line then goes through the one box (D-060).
 */
import { campaign, type DialogueLine } from '../../campaign';
import { portraitKey } from '../art';
import { heroArtId } from '../session';

export interface UiLine {
  speaker?: string;
  portrait?: string;
  text: string;
}

export function resolveLine(l: DialogueLine): UiLine {
  const c = campaign();
  const out: UiLine = { text: l.text };
  if (l.speaker) {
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
