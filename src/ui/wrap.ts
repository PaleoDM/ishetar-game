import { FONT_CELL_W } from '../art/keys';

/** Greedy word wrap for the fixed-width font. Long words are hard-broken. */
export function wrapText(text: string, maxWidth: number): string {
  const perLine = Math.max(1, Math.floor((maxWidth + 1) / FONT_CELL_W));
  const out: string[] = [];
  for (const para of text.split('\n')) {
    let line = '';
    for (let word of para.split(' ')) {
      while (word.length > perLine) {
        if (line) {
          out.push(line);
          line = '';
        }
        out.push(word.slice(0, perLine));
        word = word.slice(perLine);
      }
      if (!line) line = word;
      else if (line.length + 1 + word.length <= perLine) line += ' ' + word;
      else {
        out.push(line);
        line = word;
      }
    }
    out.push(line);
  }
  return out.join('\n');
}
