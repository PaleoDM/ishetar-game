/**
 * Pure layout for the UI pieces' text (the 6x8 pixel font: a character is 6 px wide, a line 10 px tall): tables, the ability card
 * and the guide's blocks become positioned runs of text that a view draws with the UI kit. No Phaser here, so a layout can be
 * measured and tested before anything is drawn.
 */
import { FONT_CELL_H, FONT_CELL_W } from '../../art/keys';
import { wrapText } from '../../ui/wrap';
import type { GuideBlock } from '../guide';
import type { AbilityCardModel, CardRow } from './abilityText';

export type RunTone = 'white' | 'gray' | 'gold' | 'dim' | 'blue' | 'orange';

export interface TextRun {
  x: number;
  y: number;
  text: string;
  tone: RunTone;
  align?: 'left' | 'right';
}

/** A drawn mark that isn't text: a bullet, a rule under a table header. */
export interface MarkRun {
  x: number;
  y: number;
  w: number;
  h: number;
  tone: RunTone;
}

export interface Layout {
  runs: TextRun[];
  marks: MarkRun[];
  height: number;
}

export const CH = FONT_CELL_W;
/** A line: the 8 px glyph cell plus the font's 2 px line spacing (art/font.ts FONT_LINE_H; that module needs Phaser, this one doesn't). */
export const LINE = FONT_CELL_H + 2;
/** Width in px of `n` characters as drawn (the last column of the last glyph is spacing). */
export const textW = (s: string): number => (s.length ? s.length * CH - 1 : 0);
const lines = (s: string, w: number): string[] => wrapText(s, w).split('\n');

const NUMERIC = /^([-+]?\d+(\.\d+)?%?|-|\d+d\d+([+-]\d+)?)$/;

export interface TableOptions {
  /** Gap between columns in px. */
  gap?: number;
  /** Tone of the first column's cells. */
  firstTone?: RunTone;
  /** Row pitch in px (the line height by default). */
  pitch?: number;
}

/**
 * A table: every column but the last as wide as its widest cell (capped so the last keeps room for its own widest cell, up to a
 * third of the width); the last takes the rest and wraps. A column of numbers is right-aligned. The header is gray over a thin rule.
 */
export function layoutTable(x: number, y: number, w: number, header: string[] | null, rows: string[][], o: TableOptions = {}): Layout {
  const gap = o.gap ?? 8;
  const pitch = o.pitch ?? LINE;
  const n = Math.max(header?.length ?? 0, ...rows.map((r) => r.length));
  const all = header ? [header, ...rows] : rows;
  const widths: number[] = [];
  let used = 0;
  // The last column keeps room for its widest cell, or a third of the table when that is less (it wraps).
  const keep = Math.min(Math.floor(w / 3), Math.max(CH * 3, ...all.map((r) => textW(r[n - 1] ?? ''))));
  for (let i = 0; i < n - 1; i++) {
    const cap = Math.max(CH * 3, Math.floor(w - used - gap * (n - 1 - i) - keep));
    widths[i] = Math.min(cap, Math.max(...all.map((r) => textW(r[i] ?? ''))));
    used += widths[i] + gap;
  }
  const numeric = Array.from({ length: n }, (_, i) => i > 0 && rows.length > 0 && rows.every((r) => NUMERIC.test((r[i] ?? '').trim())));
  // The last column takes the rest and wraps, unless it is a column of numbers: then it is as wide as its widest cell.
  widths[n - 1] = numeric[n - 1] ? Math.min(w - used, Math.max(...all.map((r) => textW(r[n - 1] ?? '')))) : Math.max(CH * 3, w - used);
  // Rows that wrap get a little air between them, so a two-line row reads as one.
  const air = rows.some((r) => r.some((cell, i) => !numeric[i] && lines(cell, widths[i]).length > 1)) ? 3 : 0;
  const runs: TextRun[] = [];
  const marks: MarkRun[] = [];
  let cy = y;
  const put = (row: string[], tone: (i: number) => RunTone) => {
    let cx = x;
    let tall = 1;
    for (let i = 0; i < n; i++) {
      const cell = row[i] ?? '';
      const parts = numeric[i] ? [cell] : lines(cell, widths[i]);
      parts.forEach((t, k) => runs.push(numeric[i] ? { x: cx + widths[i], y: cy + k * pitch, text: t, tone: tone(i), align: 'right' } : { x: cx, y: cy + k * pitch, text: t, tone: tone(i) }));
      tall = Math.max(tall, parts.length);
      cx += widths[i] + gap;
    }
    cy += tall * pitch;
  };
  if (header) {
    put(header, () => 'gray');
    marks.push({ x, y: cy - 1, w, h: 1, tone: 'dim' });
    cy += 2;
  }
  rows.forEach((r, k) => {
    if (k > 0) cy += air;
    put(r, (i) => (i === 0 ? (o.firstTone ?? 'white') : 'white'));
  });
  return { runs, marks, height: cy - y };
}

export interface CardLayoutOptions {
  /** Show the ability's name as the card's first line (default true). */
  title?: boolean;
}

/** Card rows shown side by side when they fit: type beside cost, range beside the target or area. */
const PAIRS: [CardRow['key'], CardRow['key']][] = [
  ['type', 'cost'],
  ['range', 'target'],
];

/**
 * The ability card's text, `w` px wide: the name (gold, unless `title: false`), the prose (one line, wrapped if it must), then the
 * table: labels in one gray column, values beside them. Type and Cost share a line, and so do Range and the Target or Area, when
 * both halves fit; otherwise each gets its own line. Long values wrap under themselves.
 */
export function layoutCard(m: AbilityCardModel, w: number, o: CardLayoutOptions = {}): Layout {
  const runs: TextRun[] = [];
  const marks: MarkRun[] = [];
  let y = 0;
  if (o.title !== false) {
    runs.push({ x: 0, y, text: m.name, tone: 'gold' });
    y += LINE;
  }
  if (m.prose) {
    for (const t of lines(m.prose, w)) {
      runs.push({ x: 0, y, text: t, tone: 'gray' });
      y += LINE;
    }
  }
  y += 2;
  const byKey = new Map(m.rows.map((r) => [r.key, r]));
  const GAP = 5;
  const COL = 8;
  const labelW = Math.max(0, ...m.rows.map((r) => textW(r.label)));
  const valX = labelW + GAP;
  const pairs = PAIRS.map(([a, b]) => [byKey.get(a), byKey.get(b)] as const).filter((p): p is readonly [CardRow, CardRow] => !!p[0] && !!p[1]);
  const leftValW = Math.max(0, ...pairs.map(([l]) => textW(l.value)));
  const rightX = valX + leftValW + COL;
  const rightLabelW = Math.max(0, ...pairs.map(([, r]) => textW(r.label)));
  const rightValX = rightX + rightLabelW + GAP;
  const paired = new Set<CardRow['key']>();
  const pairAt = new Map<CardRow['key'], CardRow>();
  for (const [l, r] of pairs) {
    if (rightValX + textW(r.value) > w) continue; // doesn't fit side by side: both get their own lines
    paired.add(l.key).add(r.key);
    pairAt.set(l.key, r);
  }
  for (const r of m.rows) {
    if (paired.has(r.key) && !pairAt.has(r.key)) continue; // a right half: drawn with its left half
    runs.push({ x: 0, y, text: r.label, tone: 'gray' });
    const right = pairAt.get(r.key);
    if (right) {
      runs.push({ x: valX, y, text: r.value, tone: 'white' });
      runs.push({ x: rightX, y, text: right.label, tone: 'gray' });
      runs.push({ x: rightValX, y, text: right.value, tone: 'white' });
      y += LINE;
      continue;
    }
    for (const t of lines(r.value, w - valX)) {
      runs.push({ x: valX, y, text: t, tone: 'white' });
      y += LINE;
    }
  }
  return { runs, marks, height: y - 2 };
}

/** One guide block laid out `w` px wide, at its own origin (a screen stacks them; `guidePages.ts` splits long tables by rows). */
export function layoutBlock(b: GuideBlock, w: number): Layout {
  switch (b.kind) {
    case 'gap':
      return { runs: [], marks: [], height: 4 };
    case 'heading':
      return { runs: [{ x: 0, y: 0, text: b.text, tone: 'gold' }], marks: [], height: LINE + 1 };
    case 'text': {
      const ls = lines(b.text, w);
      return { runs: ls.map((t, i) => ({ x: 0, y: i * LINE, text: t, tone: 'white' as const })), marks: [], height: ls.length * LINE + 2 };
    }
    case 'bullet': {
      const indent = 9;
      const ls = lines(b.text, w - indent);
      return { runs: ls.map((t, i) => ({ x: indent, y: i * LINE, text: t, tone: 'white' as const })), marks: [{ x: 2, y: 3, w: 3, h: 3, tone: 'gold' }], height: ls.length * LINE + 2 };
    }
    case 'table': {
      const t = layoutTable(0, 0, w, b.header, b.rows, { firstTone: 'gold' });
      return { ...t, height: t.height + 3 };
    }
  }
}
