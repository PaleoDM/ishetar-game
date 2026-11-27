import Phaser from 'phaser';
import { generateEngineTextures } from '../art';

/**
 * The panel is a separate Phaser game, so it generates its own copy of the textures: the engine's
 * (font, UI window) and the campaign's art pack. The engine registers the pack's generator once at
 * boot with `HudBootScene.setPackGenerator(generateArtPack)`; the panel never imports content.
 */
export class HudBootScene extends Phaser.Scene {
  private static pack: ((scene: Phaser.Scene) => void) | null = null;

  static setPackGenerator(fn: ((scene: Phaser.Scene) => void) | null): void {
    HudBootScene.pack = fn;
  }

  constructor() {
    super('HudBoot');
  }

  create(): void {
    generateEngineTextures(this);
    HudBootScene.pack?.(this);
    this.scene.start('Hud');
  }
}
