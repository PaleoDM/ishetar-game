import Phaser from 'phaser';
import { MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W, type MapFrame } from '../../../src/art/keys';
import { Img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { HeroKey } from './keys';
import lyraMap from './sprites/lyra-map.json';
import rookerMap from './sprites/rooker-map.json';
import azraelMap from './sprites/azrael-map.json';
import azraelWingedMap from './sprites/azrael-winged-map.json';

/**
 * THE APPROVED MAP SPRITES (D-105, D-107, D-109, D-110): the real 24x24 walkers, drawn as palette-keyed
 * grids by tools/art-map (the artist's Python) and exported by tools/art-map/export.py into
 * sprites/<id>-map.json. This file renders that data into the map-sprite textures under the keys the
 * catalog uses (`map-<art id>`), in the engine's frame order (MAP_FRAMES).
 *
 * Approved so far: Lyra (set A), Rooker (set B), Azrael wingless, Azrael winged (`azrael-winged`, the
 * Wings of Dawn set; the game does not switch to it yet, see docs/architecture.md). Thump and Vicas are
 * drafts and keep their stand-ins (placeholders.ts). Only the MAP art is real: battle frames, faces and
 * portraits of these heroes are still placeholders.
 */
interface MapSpriteData {
  id: string;
  size: number;
  palette: Record<string, string>;
  frames: Record<string, string[]>;
}

const DATA: readonly MapSpriteData[] = [lyraMap, rookerMap, azraelMap, azraelWingedMap];

/** The art ids whose map sprite is the approved one (the catalog's `map-<id>` keys). */
export const APPROVED_MAP_IDS: readonly string[] = DATA.map((d) => d.id);

const dataOf = (id: string): MapSpriteData => {
  const d = DATA.find((x) => x.id === id);
  if (!d) throw new Error(`[art] no approved map sprite for "${id}"`);
  return d;
};

/** The sprite's palette: key -> 0xRRGGBB. '#' is the ink. */
export const mapSpritePalette = (id: string): Palette => Object.fromEntries(Object.entries(dataOf(id).palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));

/** The 8 frames in MAP_FRAMES order, as index grids ('.' transparent). */
export function mapSpriteFrames(id: string): Img[] {
  const d = dataOf(id);
  return MAP_FRAMES.map((name: MapFrame) => {
    const rows = d.frames[name];
    if (!rows || rows.length !== MAP_SPRITE_H || rows.some((r) => r.length !== MAP_SPRITE_W)) throw new Error(`[art] ${id}: frame ${name} is not ${MAP_SPRITE_W}x${MAP_SPRITE_H}`);
    return new Img(MAP_SPRITE_W, MAP_SPRITE_H, [...rows.join('')]);
  });
}

export function generateMapSprites(scene: Phaser.Scene): void {
  for (const id of APPROVED_MAP_IDS) sheetFromFrames(scene, HeroKey.map(id), mapSpriteFrames(id), mapSpritePalette(id), MAP_SPRITE_W, MAP_SPRITE_H);
}
