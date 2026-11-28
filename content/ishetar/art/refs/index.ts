import Phaser from 'phaser';
import { sheetFromFrames } from '../../../../src/art/pixel';
import { S, type HeroRef } from './common';
import { AZRAEL } from './azrael';
import { LYRA } from './lyra';
import { ROOKER } from './rooker';
import { THUMP } from './thump';
import { VICAS } from './vicas';

/**
 * THE FIVE HERO FRONT REFERENCES (D-059, D-067): one 64x64 model sheet per hero, built from the rig
 * (named joints, capsule limbs, slabs and stamps pinned to joints). Battle and map frames are derived
 * from these joints and parts only after the user approves the designs. Dev-only textures, like the
 * slice's ref-* sheets: the game names art through catalog.json, which doesn't list references.
 */
export const HEROES: readonly HeroRef[] = [VICAS, AZRAEL, LYRA, THUMP, ROOKER];

export const RefKey = Object.fromEntries(HEROES.map((h) => [h.id, h.key])) as Record<string, string>;

export function generateRefs(scene: Phaser.Scene): void {
  for (const h of HEROES) {
    sheetFromFrames(scene, h.key, [h.draw()], h.palette, S, S);
    for (const v of h.variants) sheetFromFrames(scene, `${h.key}-${v.id}`, [v.draw()], h.palette, S, S);
  }
}
