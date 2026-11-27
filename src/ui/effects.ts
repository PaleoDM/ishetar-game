import Phaser from 'phaser';
import { PixelText, UI_DEPTH, UiColor } from './text';

/**
 * A number that pops up and floats away (damage, healing, XP). World-space by default.
 * Kept for the slice's old scenes; nothing new may use it (D-060: every result goes through the one text box).
 */
export function floatText(scene: Phaser.Scene, x: number, y: number, text: string, color: number = UiColor.white, screenSpace = false): void {
  const t = new PixelText(scene, x, y, text, { color, align: 'center' });
  if (!screenSpace) t.setScrollFactor(1);
  t.setDepth(UI_DEPTH + 30);
  scene.tweens.add({ targets: t, y: y - 14, alpha: 0, duration: 900, ease: 'Cubic.easeOut', onComplete: () => t.destroy() });
}

/** Full-screen fade helper for scene transitions. */
export function fadeTo(scene: Phaser.Scene, next: string, data?: object, ms = 250): void {
  scene.cameras.main.fadeOut(ms, 0, 0, 0);
  scene.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => scene.scene.start(next, data));
}
