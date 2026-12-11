import Phaser from 'phaser';
import { BATTLE_FRAMES, BATTLE_SPRITE_SIZE, FACE_SIZE, MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W, type BattleFrame, type MapFrame } from '../../../src/art/keys';
import { Img, crop, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { HeroKey, MonsterKey, ObjectKey } from './keys';
import lyraMap from './sprites/lyra-map.json';
import thumpMap from './sprites/thump-map.json';
import vicasMap from './sprites/vicas-map.json';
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
import skeletonSoldierMon from './sprites/skeleton-soldier-map.json';
import skeletonArcherMon from './sprites/skeleton-archer-map.json';
import zombieMon from './sprites/zombie-map.json';
import restlessSpiritMon from './sprites/restless-spirit-map.json';
import mockingReflectionMon from './sprites/mocking-reflection-map.json';
import wraithMon from './sprites/wraith-map.json';
import shieldbearerMon from './sprites/shieldbearer-map.json';
import torchbearerMon from './sprites/torchbearer-map.json';
import erinyesMon from './sprites/erinyes-map.json';
import skeletonSoldierBattleSprite from './sprites/skeleton-soldier-battle.json';
import skeletonArcherBattleSprite from './sprites/skeleton-archer-battle.json';
import zombieBattleSprite from './sprites/zombie-battle.json';
import restlessSpiritBattleSprite from './sprites/restless-spirit-battle.json';
import mockingReflectionBattleSprite from './sprites/mocking-reflection-battle.json';
import wraithBattleSprite from './sprites/wraith-battle.json';
import shieldbearerBattleSprite from './sprites/shieldbearer-battle.json';
import torchbearerBattleSprite from './sprites/torchbearer-battle.json';
import erinyesBattleSprite from './sprites/erinyes-battle.json';
import ghoulBattleSprite from './sprites/ghoul-battle.json';
import ghastBattleSprite from './sprites/ghast-battle.json';
import lieutenantBattleSprite from './sprites/lieutenant-battle.json';
import lemureBattle from './sprites/lemure-battle.json';
import impBattle from './sprites/imp-battle.json';
import spinedDevilBattle from './sprites/spined-devil-battle.json';
import deathDogBattle from './sprites/death-dog-battle.json';
import hellhoundBattle from './sprites/hellhound-battle.json';
import divineWispBattle from './sprites/divine-wisp-battle.json';
import ogreBattle from './sprites/ogre-battle.json';
import vessanBattle from './sprites/vessan-battle.json';
import ogreCrossbowBattle from './sprites/ogre-crossbow-battle.json';
import ogreMageBattle from './sprites/ogre-mage-battle.json';
import dummySwordBattle from './sprites/training-dummy-sword-battle.json';
import dummyBowBattle from './sprites/training-dummy-bow-battle.json';
import dummyHatBattle from './sprites/training-dummy-hat-battle.json';
import divineWispDarkBattle from './sprites/divine-wisp-dark-battle.json';
import spriggMon from './sprites/sprigg-map.json';
import spriggBattle from './sprites/sprigg-battle.json';
import sombraGuestBattle from './sprites/sombra-guest-battle.json';
import lyraBattle from './sprites/lyra-battle.json';
import rookerBattle from './sprites/rooker-battle.json';
import azraelBattle from './sprites/azrael-battle.json';
import thumpBattle from './sprites/thump-battle.json';
import vicasBattle from './sprites/vicas-battle.json';
import hrothgarNpc from './sprites/hrothgar-map.json';
import sombraNpc from './sprites/sombra-map.json';
import rowenaNpc from './sprites/rowena-map.json';
import guardNpc from './sprites/guard-map.json';
import bakerNpc from './sprites/baker-map.json';
import gertrudeNpc from './sprites/gertrude-map.json';
import villagerMaleNpc from './sprites/villager-male-map.json';
import pintoNpc from './sprites/pinto-map.json';
import vegepygmyManNpc from './sprites/vegepygmy-man-map.json';
import vegepygmyWomanNpc from './sprites/vegepygmy-woman-map.json';
import vegepygmyBoyNpc from './sprites/vegepygmy-boy-map.json';
import vegepygmyGirlNpc from './sprites/vegepygmy-girl-map.json';
import thornyNpc from './sprites/thorny-map.json';
import karethNpc from './sprites/kareth-map.json';
import karethPikeObject from './sprites/kareth-varn-pike-object.json';
import karethPikeRelease from './sprites/kareth-varn-pike-release.json';
import karethCrowsScatter from './sprites/kareth-varn-crows-scatter.json';
import youngBoyNpc from './sprites/young-boy-map.json';
import youngGirlNpc from './sprites/young-girl-map.json';
import sombraGuestMon from './sprites/sombra-guest-map.json';
import rowenaGuestMon from './sprites/rowena-guest-map.json';
import ogreCrossbowMon from './sprites/ogre-crossbow-map.json';
import ogreMageMon from './sprites/ogre-mage-map.json';
import dummySwordMon from './sprites/training-dummy-sword-map.json';
import dummyBowMon from './sprites/training-dummy-bow-map.json';
import dummyHatMon from './sprites/training-dummy-hat-map.json';
import divineWispDarkMon from './sprites/divine-wisp-dark-map.json';
import vessanMon from './sprites/vessan-map.json';
import merisNpc from './sprites/meris-map.json';
import quetziNpc from './sprites/quetzi-map.json';
import vespaNpc from './sprites/vespa-map.json';
import caveMouthObject from './sprites/cave-mouth-object.json';
import pelorStatueObject from './sprites/pelor-statue-object.json';
import redValeBackdrop from './sprites/red-vale-backdrop.json';
import helmPoolBackdrop from './sprites/helm-pool-backdrop.json';
import braidedSpearBackdrop from './sprites/braided-spear-backdrop.json';
import hollowBackdrop from './sprites/hollow-backdrop.json';
import greatPikeBackdrop from './sprites/great-pike-backdrop.json';
// Chapter 3 (tools/art-map/export_ch3.py, tools/art-battle/export_ch3.py)
import cyrenaNpc from './sprites/cyrena-map.json';
import th0lNpc from './sprites/th0l-map.json';
import gorbaNpc from './sprites/gorba-map.json';
import cheeksNpc from './sprites/cheeks-map.json';
import azirssaMon from './sprites/azirssa-map.json';
import morganaMon from './sprites/morgana-map.json';
import sylvarieMon from './sprites/sylvarie-map.json';
import solaraMon from './sprites/solara-map.json';
import redcapMon from './sprites/redcap-map.json';
import spriteMon from './sprites/sprite-map.json';
import dryadMon from './sprites/dryad-map.json';
import faerieDragonMon from './sprites/faerie-dragon-map.json';
import quicklingMon from './sprites/quickling-map.json';
import redcapBattleSprite from './sprites/redcap-battle.json';
import spriteBattleSprite from './sprites/sprite-battle.json';
import dryadBattleSprite from './sprites/dryad-battle.json';
import faerieDragonBattleSprite from './sprites/faerie-dragon-battle.json';
import quicklingBattleSprite from './sprites/quickling-battle.json';
import sylvarieBattleSprite from './sprites/sylvarie-battle.json';
import solaraBattleSprite from './sprites/solara-battle.json';
import greensongBattleSprite from './sprites/greensong-battle.json';
import azirssaBattleSprite from './sprites/azirssa-battle.json';
import morganaBattleSprite from './sprites/morgana-battle.json';

/**
 * THE APPROVED MAP SPRITES (D-105, D-107, D-109, D-110): the real 24x24 walkers, drawn as palette-keyed
 * grids by tools/art-map (the artist's Python) and exported by tools/art-map/export.py into
 * sprites/<id>-map.json. This file renders that data into the map-sprite textures under the keys the
 * catalog uses (`map-<art id>`), in the engine's frame order (MAP_FRAMES).
 *
 * Approved so far: Lyra (set A), Rooker (set B), Azrael wingless, Azrael winged (`azrael-winged`, the
 * Wings of Dawn set; the game does not switch to it yet, see docs/architecture.md), Thump (set B, D-121) and
 * Vicas (D-122). Their attack-scene sprites are real too (HERO_BATTLE_DATA below); their small faces are still placeholders.
 *
 * MONSTER DRAFTS (a PM-tier call, 2026-11-28): the monsters' map sprites (`mon_*.py`, exported the same way) replace
 * their stand-ins under `map-<art id>`; their battle frames and faces stay stand-ins. The Shrine Road's cave mouth
 * (an object, `obj_cave_mouth.py`) is registered as the `cave-mouth` object.
 *
 * CHAPTER 1 (Q-29, D-169, D-171): the user-approved ch1_*.py map sprites replace the drafts for the lemure, imp, spined devil,
 * death dog, hell hound, divine wisp and the club ogre (`ogre`), and add the crossbow and mage ogres, the dark wisp, Vessan,
 * Meris and Quetzi (pass A). Pelor's statue is the town shrine's
 * object (`pelor-statue`).
 *
 * CHAPTER 1 ATTACK-SCENE SPRITES (Q-33, D-191): every one is the user-approved tools/art-battle/ch1_*.py sprite (the lemure's pass B, the imp, spined
 * devil, the three ogres, the divine wisp and its dark twin, the death dog, hell hound and Vessan). They drew only an idle and an attack pose; the
 * exporter fills attack0-2 and cast0-1 from the attack and hurt and idle1 from the idle. The Villager Male (the male Baker sprite) is the Shrine's
 * Dalrick prop (`villager-male`).
 *
 * MONSTER ATTACK-SCENE SPRITES (Q-20): Chapter 1's eight monsters' 96x96 battle sheets (`tools/art-battle/`, exported by
 * `tools/art-battle/export.py` into sprites/<id>-battle.json, already mirrored to the engine's monster facing, LEFT, and
 * already in BATTLE_FRAMES order; the frame mapping is in that exporter). They replace the stand-in battle sheets.
 */
interface MapSpriteData {
  id: string;
  size: number;
  palette: Record<string, string>;
  frames: Record<string, string[]>;
}

const DATA: readonly MapSpriteData[] = [lyraMap, rookerMap, azraelMap, azraelWingedMap, thumpMap, vicasMap];
const MONSTER_DATA: readonly MapSpriteData[] = [hellhoundMon, deathDogMon, divineWispMon, impMon, lemureMon, spinedDevilMon, ogreMon, grueMon, manglerMon, starSeerMon, ghoulMon, ghastMon, lieutenantMon, giantCrocodileMon, giantSnakeMon, cursedSylvariMon, cursedSolaraMon, greensongMon, azirsaHagMon, morganaHagMon, mortyMon, gargoyleMon, hyenaMon, etherealScorpionMon, invisibleStalkerMon, spriggMon, skeletonSoldierMon, skeletonArcherMon, zombieMon, restlessSpiritMon, mockingReflectionMon, wraithMon, shieldbearerMon, torchbearerMon, erinyesMon, sombraGuestMon, rowenaGuestMon, ogreCrossbowMon, ogreMageMon, divineWispDarkMon, vessanMon, dummySwordMon, dummyBowMon, dummyHatMon, azirssaMon, morganaMon, sylvarieMon, solaraMon, redcapMon, spriteMon, dryadMon, faerieDragonMon, quicklingMon];

/**
 * The training dummies (D-240): their turn-strip face is the head of their own map sprite (down, frame A), not the stand-in
 * monster face, since a dummy has no face to draw. The 16x16 window takes the sack (or the hat) and the crossbar's middle.
 */
export const FACE_FROM_MAP: readonly string[] = ['training-dummy-sword', 'training-dummy-bow', 'training-dummy-hat'];
const FACE_WINDOW = { x: 4, y: 0 } as const;

/** The starting town's townsfolk (D-154 to D-161, Q-24): approved NPC map sprites, drawn under the NPC art ids (`map-<id>`). */
const NPC_DATA: readonly MapSpriteData[] = [hrothgarNpc, sombraNpc, rowenaNpc, guardNpc, bakerNpc, gertrudeNpc, youngBoyNpc, youngGirlNpc, merisNpc, quetziNpc, vespaNpc, villagerMaleNpc, pintoNpc, vegepygmyManNpc, vegepygmyWomanNpc, vegepygmyBoyNpc, vegepygmyGirlNpc, thornyNpc, karethNpc, cyrenaNpc, th0lNpc, gorbaNpc, cheeksNpc];

interface BattleSpriteData {
  id: string;
  size: number;
  palette: Record<string, string>;
  frames: Record<string, string[]>;
}
const BATTLE_DATA: readonly BattleSpriteData[] = [lemureBattle, impBattle, spinedDevilBattle, deathDogBattle, hellhoundBattle, divineWispBattle, ogreBattle, ogreCrossbowBattle, ogreMageBattle, divineWispDarkBattle, vessanBattle, dummySwordBattle, dummyBowBattle, dummyHatBattle, skeletonSoldierBattleSprite, skeletonArcherBattleSprite, zombieBattleSprite, restlessSpiritBattleSprite, mockingReflectionBattleSprite, wraithBattleSprite, shieldbearerBattleSprite, torchbearerBattleSprite, erinyesBattleSprite, ghoulBattleSprite, ghastBattleSprite, lieutenantBattleSprite, redcapBattleSprite, spriteBattleSprite, dryadBattleSprite, faerieDragonBattleSprite, quicklingBattleSprite, sylvarieBattleSprite, solaraBattleSprite, greensongBattleSprite, azirssaBattleSprite, morganaBattleSprite];

/** The monster art ids whose attack-scene sprite is a draft from tools/art-battle (the catalog drops `placeholder` for their battle part). */
export const MONSTER_BATTLE_IDS: readonly string[] = BATTLE_DATA.map((d) => d.id);

/** The monster art ids whose map sprite is a draft from tools/art-map (the catalog drops `placeholder` for their map part). */
export const MONSTER_MAP_IDS: readonly string[] = MONSTER_DATA.map((d) => d.id);

/** The NPC art ids whose map sprite is the approved townsfolk one (the catalog drops `placeholder` for their map part). */
export const NPC_MAP_IDS: readonly string[] = NPC_DATA.map((d) => d.id);

/** The art ids whose map sprite is the approved one (the catalog's `map-<id>` keys). */
export const APPROVED_MAP_IDS: readonly string[] = DATA.map((d) => d.id);

const dataOf = (id: string): MapSpriteData => {
  const d = DATA.find((x) => x.id === id) ?? MONSTER_DATA.find((x) => x.id === id) ?? NPC_DATA.find((x) => x.id === id);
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

/** The townsfolk's map sheets. Runs after the stand-in NPCs, whose map sheets it replaces. */
export function generateNpcMapSprites(scene: Phaser.Scene): void {
  for (const id of NPC_MAP_IDS) sheetFromFrames(scene, MonsterKey.map(id), mapSpriteFrames(id), mapSpritePalette(id), MAP_SPRITE_W, MAP_SPRITE_H);
}

/** The monsters' map sheets (drafts). Runs after the stand-in monsters, whose map sheets it replaces. */
export function generateMonsterMapSprites(scene: Phaser.Scene): void {
  for (const id of MONSTER_MAP_IDS) sheetFromFrames(scene, MonsterKey.map(id), mapSpriteFrames(id), mapSpritePalette(id), MAP_SPRITE_W, MAP_SPRITE_H);
  for (const id of FACE_FROM_MAP) {
    const face = crop(mapSpriteFrames(id)[MAP_FRAMES.indexOf('down0')], FACE_WINDOW.x, FACE_WINDOW.y, FACE_SIZE, FACE_SIZE);
    sheetFromFrames(scene, MonsterKey.face(id), [face], mapSpritePalette(id), FACE_SIZE, FACE_SIZE);
  }
}

/** A monster's 8 battle frames in BATTLE_FRAMES order, as index grids ('.' transparent), facing left. */
export function monsterBattleFrames(id: string): Img[] {
  const d = BATTLE_DATA.find((x) => x.id === id);
  if (!d) throw new Error(`[art] no battle sprite for "${id}"`);
  return BATTLE_FRAMES.map((name: BattleFrame) => {
    const rows = d.frames[name];
    if (!rows || rows.length !== BATTLE_SPRITE_SIZE || rows.some((r) => r.length !== BATTLE_SPRITE_SIZE)) throw new Error(`[art] ${id}: battle frame ${name} is not ${BATTLE_SPRITE_SIZE}x${BATTLE_SPRITE_SIZE}`);
    return new Img(BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE, [...rows.join('')]);
  });
}

export const monsterBattlePalette = (id: string): Palette => {
  const d = BATTLE_DATA.find((x) => x.id === id);
  if (!d) throw new Error(`[art] no battle sprite for "${id}"`);
  return Object.fromEntries(Object.entries(d.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
};

/**
 * The five heroes' attack-scene sprites (D-126, D-137): the user approved Lyra, Rooker, Azrael and Thump, and kept Vicas's pass 2
 * until they draw a model for him. Exported by tools/art-battle/export.py, mirrored to the engine's hero facing, RIGHT.
 * Winged Azrael shares Azrael's battle key (`bat-azrael`) in the catalog.
 */
const HERO_BATTLE_DATA: readonly BattleSpriteData[] = [lyraBattle, rookerBattle, azraelBattle, thumpBattle, vicasBattle, spriggBattle, sombraGuestBattle]; // Sprigg, the Chapter 2 guest (D-103 pass 1, mirrored to face right), is a hero here too; so is Sombra, Chapter 3's (pass 2, D-501, D-502)
export const HERO_BATTLE_IDS: readonly string[] = HERO_BATTLE_DATA.map((d) => d.id);

const heroBattleData = (id: string): BattleSpriteData => {
  const d = HERO_BATTLE_DATA.find((x) => x.id === id);
  if (!d) throw new Error(`[art] no hero battle sprite for "${id}"`);
  return d;
};

/** A hero's 8 battle frames in BATTLE_FRAMES order, as index grids ('.' transparent), facing right. */
export function heroBattleFrames(id: string): Img[] {
  const d = heroBattleData(id);
  return BATTLE_FRAMES.map((name: BattleFrame) => {
    const rows = d.frames[name];
    if (!rows || rows.length !== BATTLE_SPRITE_SIZE || rows.some((r) => r.length !== BATTLE_SPRITE_SIZE)) throw new Error(`[art] ${id}: battle frame ${name} is not ${BATTLE_SPRITE_SIZE}x${BATTLE_SPRITE_SIZE}`);
    return new Img(BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE, [...rows.join('')]);
  });
}

export const heroBattlePalette = (id: string): Palette => Object.fromEntries(Object.entries(heroBattleData(id).palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));

/** The heroes' battle sheets. Runs after the stand-in heroes, whose battle sheets it replaces. */
export function generateHeroBattleSprites(scene: Phaser.Scene): void {
  for (const id of HERO_BATTLE_IDS) sheetFromFrames(scene, HeroKey.battle(id), heroBattleFrames(id), heroBattlePalette(id), BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
}

/** The monsters' battle sheets (drafts). Runs after the stand-in monsters, whose battle sheets it replaces. */
export function generateMonsterBattleSprites(scene: Phaser.Scene): void {
  for (const id of MONSTER_BATTLE_IDS) sheetFromFrames(scene, MonsterKey.battle(id), monsterBattleFrames(id), monsterBattlePalette(id), BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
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

/** Pelor's statue (Q-29): the town shrine's object, one 24x24 cell, exported from ch1_pelor.py. */
export function generatePelorStatue(scene: Phaser.Scene): void {
  const pal: Palette = Object.fromEntries(Object.entries(pelorStatueObject.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
  sheetFromFrames(scene, ObjectKey['pelor-statue'], [new Img(24, 24, [...pelorStatueObject.rows.join('')])], pal, 24, 24);
}

/**
 * THE RED VALE'S ATTACK-SCENE BACKDROPS (D-379): one per Chapter 2 battle, 256x112 with the 48 px ground strip under it, exported by
 * tools/art-backdrops/export.py into sprites/<id>-backdrop.json. They are registered under `bg-<id>` and `bg-<id>-ground`, and the catalog's
 * `backdrops` names them, so an encounter's `backdrop` is the id.
 */
interface BackdropData {
  id: string;
  width: number;
  height: number;
  groundHeight: number;
  palette: Record<string, string>;
  frames: { backdrop: string[]; ground: string[] };
}
const RED_VALE_BACKDROPS: readonly BackdropData[] = [redValeBackdrop, helmPoolBackdrop, braidedSpearBackdrop, hollowBackdrop, greatPikeBackdrop];
export const RED_VALE_BACKDROP_IDS: readonly string[] = RED_VALE_BACKDROPS.map((d) => d.id);
export const redValeBackdropKeys = (id: string): { key: string; ground: string } => ({ key: `bg-${id}`, ground: `bg-${id}-ground` });

/** A backdrop's two grids as index grids with the sprite's palette, for the textures and the tests. */
export function redValeBackdropGrids(id: string): { backdrop: Img; ground: Img; palette: Palette } {
  const d = RED_VALE_BACKDROPS.find((x) => x.id === id);
  if (!d) throw new Error(`[art] no Red Vale backdrop "${id}"`);
  const grid = (rows: string[], h: number): Img => {
    if (rows.length !== h || rows.some((r) => r.length !== d.width)) throw new Error(`[art] ${id}: a backdrop grid is not ${d.width}x${h}`);
    return new Img(d.width, h, [...rows.join('')]);
  };
  const palette: Palette = Object.fromEntries(Object.entries(d.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
  return { backdrop: grid(d.frames.backdrop, d.height), ground: grid(d.frames.ground, d.groundHeight), palette };
}

export function generateRedValeBackdrops(scene: Phaser.Scene): void {
  for (const id of RED_VALE_BACKDROP_IDS) {
    const g = redValeBackdropGrids(id);
    const k = redValeBackdropKeys(id);
    const d = RED_VALE_BACKDROPS.find((x) => x.id === id)!;
    sheetFromFrames(scene, k.key, [g.backdrop], g.palette, d.width, d.height);
    sheetFromFrames(scene, k.ground, [g.ground], g.palette, d.width, d.groundHeight);
  }
}

/**
 * KARETH VARN ON HIS PIKE (D-337, D-339, D-379): the great-pike map's object, 72x72 (three cells by three), anchored bottom-centre on the pike's square,
 * three frames looped by the field scene (the crows flapping and pecking). Exported by tools/art-tiles/redvale_kareth.py.
 */
export const KARETH_PIKE_SIZE = { width: 72, height: 72 } as const;
export const KARETH_PIKE_FRAMES = karethPikeObject.frames.length;
/**
 * Kareth's release (D-345, D-379): two one-shot strips on the pike's anchor, played together by the story's `objectAnim` action. The release strip is
 * the pike as it stands, a pale flash, then an ordered dither eating Kareth and the shaft away from the top; the crows-scatter strip is the pike's crows
 * and three more taking off. Six frames each, 72x72.
 */
const KARETH_STRIPS = [
  { key: 'kareth-varn-pike-release', data: karethPikeRelease },
  { key: 'kareth-varn-crows-scatter', data: karethCrowsScatter },
] as const;
export const KARETH_STRIP_IDS: readonly string[] = KARETH_STRIPS.map((x) => x.key);
export const KARETH_STRIP_FRAMES = Object.fromEntries(KARETH_STRIPS.map((x) => [x.key, x.data.frames.length])) as Record<string, number>;
function karethSheet(scene: Phaser.Scene, key: string, d: { palette: Record<string, string>; frames: string[][] }): void {
  const pal: Palette = Object.fromEntries(Object.entries(d.palette).map(([k, v]) => [k, parseInt((v as string).slice(1), 16)]));
  const frames = d.frames.map((rows: string[]) => {
    if (rows.length !== 72 || rows.some((r) => r.length !== 72)) throw new Error(`[art] ${key}: a frame is not 72x72`);
    return new Img(72, 72, [...rows.join('')]);
  });
  sheetFromFrames(scene, key, frames, pal, 72, 72);
}
export function generateKarethPike(scene: Phaser.Scene): void {
  karethSheet(scene, ObjectKey['kareth-varn-pike'], karethPikeObject);
  for (const x of KARETH_STRIPS) karethSheet(scene, ObjectKey[x.key], x.data);
}
