/**
 * Hrothgar's guide pages as screens (playtest note 7): an authored screen's blocks (bullets, headings, tables, prose) laid out in the
 * guide window, and split onto more screens when they don't fit, a long table by rows with its header repeated. Pure: the view
 * (`guideMenu.ts`) draws what this returns.
 */
import type { GuideBlock, GuideSection } from '../guide';
import { layoutBlock, layoutTable, type Layout } from './layout';

/** One drawn screen: each block's layout and its top. */
export interface PlacedScreen {
  blocks: { layout: Layout; y: number }[];
}

type Table = Extract<GuideBlock, { kind: 'table' }>;

/** Split a section's authored screens into screens that fit `h` px at width `w`. */
export function paginate(sec: GuideSection, w: number, h: number): PlacedScreen[] {
  const out: PlacedScreen[] = [];
  for (const authored of sec.screens) {
    let cur: PlacedScreen = { blocks: [] };
    let y = 0;
    const flush = () => {
      if (cur.blocks.length) out.push(cur);
      cur = { blocks: [] };
      y = 0;
    };
    const place = (l: Layout) => {
      cur.blocks.push({ layout: l, y });
      y += l.height;
    };
    for (const b of authored.blocks) {
      if (b.kind === 'gap' && y === 0) continue; // a gap never starts a screen
      const l = layoutBlock(b, w);
      if (y + l.height <= h) {
        place(l);
        continue;
      }
      if (b.kind !== 'table') {
        flush();
        if (b.kind !== 'gap') place(l);
        continue;
      }
      // A table that doesn't fit: as many rows as fit here (with the header), the rest on the next screens.
      let rows = (b as Table).rows.slice();
      while (rows.length) {
        let n = rows.length;
        const fits = (k: number) => layoutTable(0, 0, w, b.header, rows.slice(0, k), { firstTone: 'gold' }).height + 3 <= h - y;
        while (n > 0 && !fits(n)) n--;
        if (n === 0) {
          if (y === 0) n = 1; // a single row taller than a screen still goes somewhere
          else {
            flush();
            continue;
          }
        }
        place(layoutBlock({ ...b, rows: rows.slice(0, n) }, w));
        rows = rows.slice(n);
        if (rows.length) flush();
      }
    }
    flush();
  }
  return out;
}
