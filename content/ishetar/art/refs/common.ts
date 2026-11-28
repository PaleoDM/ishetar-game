import { Img, img, type Palette } from '../../../../src/art/pixel';
import { mirrorPt, rigLayer, type Pt, type RigLayer, type Stamp } from '../../../../src/art/rig';

/**
 * Shared frame and helpers for the hero front references (D-059): 64x64, one vertical symmetry
 * axis, and the same ground line as the slice's approved Wren (ankles near y 56, soles on y 59-60),
 * so every hero stands on one floor and their heights compare honestly.
 */
export const S = 64;
export const AXIS = 31.5;
export const GROUND = 60;
export const m = (p: Pt): Pt => mirrorPt(p, AXIS);
export const same = (p: Pt): Pt => p;
/** Left-side joint -> each side's joint (0 = the hero's right, viewer's left; 1 = the mirror). */
export const SIDES: readonly ((p: Pt) => Pt)[] = [same, m];
export const st = (src: string, px: number, py: number): Stamp => ({ img: img(src), px, py });
export const layer = (outline: RigLayer['outline'], draw: (l: Img) => void): RigLayer => rigLayer(S, S, outline, draw);
export const lerp = (a: Pt, b: Pt, t: number): Pt => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

/** Recolour every pixel of `from` chars inside a rectangle (detail passes on a drawn layer). */
export function recolor(l: Img, x0: number, y0: number, x1: number, y1: number, map: Readonly<Record<string, string>>): void {
  for (let y = Math.round(y0); y <= y1; y++) for (let x = Math.round(x0); x <= x1; x++) if (map[l.get(x, y)]) l.set(x, y, map[l.get(x, y)]);
}

/** Set pixels from a list of [x, y] (only where the layer is already filled, unless `force`). */
export function dots(l: Img, pts: readonly Pt[], c: string, force = false): void {
  for (const [fx, fy] of pts) {
    // Img indexes rows by y * w + x, so a fractional joint would land on the wrong pixel
    const x = Math.round(fx);
    const y = Math.round(fy);
    if (force || l.filled(x, y)) l.set(x, y, c);
  }
}

/** What the review gallery shows for one hero, and the translation notes the user approves. */
export interface HeroVariant {
  id: string;
  label: string;
  draw: () => Img;
}
export interface HeroRef {
  id: string;
  name: string;
  /** Texture key of the reference (dev-only model sheet, like the slice's ref-hero). */
  key: string;
  /** Race and class, and the role line from planning/design/heroes.md. */
  title: string;
  role: string;
  palette: Palette;
  /** Named joints (left side; the right side is the mirror). Battle and map frames derive from these. */
  joints: Readonly<Record<string, Pt | readonly Pt[]>>;
  draw: () => Img;
  /** Canon-gated parts shown as swaps (the rig regenerates every frame from the same parts). */
  variants: readonly HeroVariant[];
  /** The player's portrait, relative to Archive/Ishetar Web Game/Art Assets/ (read-only, D-067). */
  source: string;
  /** The original game's front sprite (AI-made, reference only: redrawn, never copied), same root. */
  sprite?: string;
  notes: { kept: readonly string[]; simplified: readonly string[]; dropped: readonly string[] };
}
