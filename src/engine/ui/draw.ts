/**
 * Draws a pure `Layout` (layout.ts) with the UI kit: each text run as pixel-font text, each mark as a small filled rectangle,
 * into a container at an offset. The tones map onto the kit's palette.
 */
import type Phaser from 'phaser';
import { PixelText, UiColor } from '../../ui';
import type { Layout, RunTone } from './layout';

export const TONE: Record<RunTone, number> = {
  white: UiColor.white,
  gray: UiColor.gray,
  gold: UiColor.gold,
  dim: UiColor.dim,
  blue: UiColor.blue,
  orange: UiColor.orange,
};

/** Add a layout's runs and marks to `into` at (ox, oy). Returns the objects made, so a caller can recolour or remove them. */
export function drawLayout(scene: Phaser.Scene, into: Phaser.GameObjects.Container, l: Layout, ox = 0, oy = 0, recolor?: (tone: RunTone) => RunTone): Phaser.GameObjects.GameObject[] {
  const made: Phaser.GameObjects.GameObject[] = [];
  for (const m of l.marks) {
    const r = scene.add.rectangle(ox + m.x, oy + m.y, m.w, m.h, TONE[recolor ? recolor(m.tone) : m.tone]).setOrigin(0);
    into.add(r);
    made.push(r);
  }
  for (const r of l.runs) {
    const t = new PixelText(scene, ox + r.x, oy + r.y, r.text, { color: TONE[recolor ? recolor(r.tone) : r.tone], align: r.align ?? 'left' });
    into.add(t);
    made.push(t);
  }
  return made;
}
