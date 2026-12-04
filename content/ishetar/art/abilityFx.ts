import Phaser from 'phaser';
import { Img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import fear from './sprites/fear-fx.json';
import flameSphere from './sprites/flame-sphere-fx.json';
import paralyzingTongue from './sprites/paralyzing-tongue-fx.json';
import spiritGuardians from './sprites/spirit-guardians-fx.json';
import sporeShot from './sprites/spore-shot-fx.json';
import thornWhip from './sprites/thorn-whip-fx.json';

/**
 * CHAPTER 2'S ABILITY EFFECTS (first drafts, approved by default, D-379): the art conveyor's tools/art-fx exports, four frames each,
 * played over the target in an attack scene. The catalog's `fx` entry for each is `fx-<id>` at the export's size. The engine never
 * flips an effect, so one that comes from a side is drawn from its user's side (the ghoul's tongue from the right, where monsters stand;
 * Thump's whip and Sprigg's pellet from the left).
 */
interface FxData {
  id: string;
  size: number;
  palette: Record<string, string>;
  frames: Record<string, string[]>;
}
export const CHAPTER_2_FX: readonly FxData[] = [spiritGuardians, flameSphere, paralyzingTongue, sporeShot, thornWhip, fear];

export const fxKey = (id: string): string => `fx-${id}`;
export const fxFrames = (d: FxData): Img[] => ['0', '1', '2', '3'].map((f) => new Img(d.size, d.size, [...d.frames[f].join('')]));
export const fxPalette = (d: FxData): Palette => Object.fromEntries(Object.entries(d.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));

export function generateAbilityFx(scene: Phaser.Scene): void {
  for (const d of CHAPTER_2_FX) sheetFromFrames(scene, fxKey(d.id), fxFrames(d), fxPalette(d), d.size, d.size);
}
