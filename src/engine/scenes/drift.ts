/**
 * The light motion of a still picture: a layer of falling leaves that wraps (down and to the left, one pixel every 80 ms) and a
 * two-frame water shimmer (swapped about every 400 ms). Used by the illustrated cutscene's `drift` motion; stepped by a scene
 * timer, so a paused clock (the screenshot gate) holds it still.
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';

export function addDrift(scene: Phaser.Scene, layers: { leaves?: string; shimmer?: string }): void {
  const shimmer = layers.shimmer && scene.textures.exists(layers.shimmer) ? scene.add.sprite(NATIVE_WIDTH / 2, NATIVE_HEIGHT / 2, layers.shimmer, 0) : null;
  const leaves = layers.leaves && scene.textures.exists(layers.leaves) ? scene.add.tileSprite(0, 0, NATIVE_WIDTH, NATIVE_HEIGHT, layers.leaves).setOrigin(0) : null;
  let tick = 0;
  scene.time.addEvent({
    delay: 80,
    loop: true,
    callback: () => {
      tick++;
      shimmer?.setFrame(Math.floor(tick / 5) % 2);
      leaves?.setTilePosition(tick % NATIVE_WIDTH, -(tick % NATIVE_HEIGHT));
    },
  });
}
