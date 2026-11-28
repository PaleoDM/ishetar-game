import Phaser from 'phaser';
import { MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W, type MapFrame } from '../../../src/art/keys';
import { Img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { HeroKey, MonsterKey, ObjectKey } from './keys';
import lyraMap from './sprites/lyra-map.json';
import rookerMap from './sprites/rooker-map.json';
import azraelMap from './sprites/azrael-map.json';
import azraelWingedMap from './sprites/azrael-winged-map.json';
import hellhoundMon from './sprites/hellhound-map.json';
import deathDogMon from './sprites/death-dog-map.json';
import divineWispMon from './sprites/divine-wisp-map.json';
import impMon from './sprites/imp-map.json';
import lemureMon from './sprites/lemure-map.json';
import spinedDevilMon from './sprites/spined-devil-map.json';
import ogreMon from './sprites/ogre-map.json';
import grueMon from './sprites/grue-map.json';
import manglerMon from './sprites/mangler-map.json';
import starSeerMon from './sprites/star-seer-map.json';
import ghoulMon from './sprites/ghoul-map.json';
import ghastMon from './sprites/ghast-map.json';
import lieutenantMon from './sprites/lieutenant-map.json';
import giantCrocodileMon from './sprites/giant-crocodile-map.json';
import giantSnakeMon from './sprites/giant-snake-map.json';
import cursedSylvariMon from './sprites/cursed-sylvari-map.json';
import cursedSolaraMon from './sprites/cursed-solara-map.json';
import greensongMon from './sprites/greensong-map.json';
import azirsaHagMon from './sprites/azirsa-hag-map.json';
import morganaHagMon from './sprites/morgana-hag-map.json';
import mortyMon from './sprites/morty-map.json';
import gargoyleMon from './sprites/gargoyle-map.json';
import hyenaMon from './sprites/hyena-map.json';
import etherealScorpionMon from './sprites/ethereal-scorpion-map.json';
import invisibleStalkerMon from './sprites/invisible-stalker-map.json';
import caveMouthObject from './sprites/cave-mouth-object.json';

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
 *
 * MONSTER DRAFTS (a PM-tier call, 2026-11-28): the monsters' map sprites (`mon_*.py`, exported the same way) replace
 * their stand-ins under `map-<art id>`; their battle frames and faces stay stand-ins. The Shrine Road's cave mouth
 * (an object, `obj_cave_mouth.py`) is registered as the `cave-mouth` object.
 */
interface MapSpriteData {
  id: string;
  size: number;
  palette: Record<string, string>;
  frames: Record<string, string[]>;
}

const DATA: readonly MapSpriteData[] = [lyraMap, rookerMap, azraelMap, azraelWingedMap];
const MONSTER_DATA: readonly MapSpriteData[] = [hellhoundMon, deathDogMon, divineWispMon, impMon, lemureMon, spinedDevilMon, ogreMon, grueMon, manglerMon, starSeerMon, ghoulMon, ghastMon, lieutenantMon, giantCrocodileMon, giantSnakeMon, cursedSylvariMon, cursedSolaraMon, greensongMon, azirsaHagMon, morganaHagMon, mortyMon, gargoyleMon, hyenaMon, etherealScorpionMon, invisibleStalkerMon];

/** The monster art ids whose map sprite is a draft from tools/art-map (the catalog drops `placeholder` for their map part). */
export const MONSTER_MAP_IDS: readonly string[] = MONSTER_DATA.map((d) => d.id);

/** The art ids whose map sprite is the approved one (the catalog's `map-<id>` keys). */
export const APPROVED_MAP_IDS: readonly string[] = DATA.map((d) => d.id);

const dataOf = (id: string): MapSpriteData => {
  const d = DATA.find((x) => x.id === id) ?? MONSTER_DATA.find((x) => x.id === id);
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

/** The monsters' map sheets (drafts). Runs after the stand-in monsters, whose map sheets it replaces. */
export function generateMonsterMapSprites(scene: Phaser.Scene): void {
  for (const id of MONSTER_MAP_IDS) sheetFromFrames(scene, MonsterKey.map(id), mapSpriteFrames(id), mapSpritePalette(id), MAP_SPRITE_W, MAP_SPRITE_H);
}

/**
 * The Shrine Road den's cave mouth: 48x48 (two cells by two), exported from obj_cave_mouth.py. Objects are anchored
 * bottom-centre on their cell, so the sheet is 72x48 with the art in the right two thirds and the first cell clear:
 * an entity at (x, y) then covers cells x..x+1 and rows y-1..y.
 */
export const CAVE_MOUTH_SIZE = { width: 72, height: 48 } as const;
export function generateCaveMouth(scene: Phaser.Scene): void {
  const pal: Palette = Object.fromEntries(Object.entries(caveMouthObject.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
  const im = new Img(72, 48, [...caveMouthObject.rows.map((r) => '.'.repeat(24) + r).join('')]);
  sheetFromFrames(scene, ObjectKey['cave-mouth'], [im], pal, 72, 48);
}
