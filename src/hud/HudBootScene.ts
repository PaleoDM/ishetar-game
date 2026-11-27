import Phaser from 'phaser';
import { generateAllTextures } from '../art';

/** The panel is a separate Phaser game, so it generates its own copy of the textures. */
export class HudBootScene extends Phaser.Scene {
  constructor() {
    super('HudBoot');
  }

  create(): void {
    generateAllTextures(this);
    this.scene.start('Hud');
  }
}
