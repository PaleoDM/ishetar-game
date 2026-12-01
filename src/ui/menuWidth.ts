import { FONT_CELL_W } from '../art/keys';
import { NATIVE_WIDTH } from '../config';

/**
 * A menu's window is never narrower than its longest entry: the cursor, the label, and a right-aligned detail with a gap before it.
 * A width the caller asks for is a minimum. It never goes past the screen. (The guide's "HP, Healing and Knock-out" used to spill
 * past a fixed 160 px window.) Pure, so it can be tested without a browser.
 */
export function fitMenuWidth(items: { label: string; detail?: string }[], width: number, pad: number): number {
  const label = Math.max(0, ...items.map((i) => i.label.length));
  const detail = Math.max(0, ...items.map((i) => (i.detail ?? '').length));
  const need = pad + 8 + label * FONT_CELL_W + (detail ? 10 + detail * FONT_CELL_W : 0) + pad;
  return Math.min(NATIVE_WIDTH - 4, Math.max(width, need));
}
