/**
 * ILLUSTRATED CUTSCENE (D-075): one full-screen 256x224 picture, light SNES-style motion, and the
 * narration through the one text box (D-060). Launched over the field or a battle by the
 * `illustration` story action; emits CUTSCENE_DONE and stops. The hero artist sets the real
 * illustration style in mini-phase 3; until then an illustration may point at a backdrop.
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';
import { campaign } from '../../campaign';
import { showDialogue } from '../../ui';
import { illustrationKey, illustrationLayers } from '../art';
import { addDrift } from './drift';
import { resolveLines } from '../story/lines';
import { CUTSCENE_DONE, SceneKey } from './keys';

interface CutsceneData {
  id?: string;
  /** Started from a URL shortcut: replay instead of returning to a caller. */
  standalone?: boolean;
}

export class CutsceneScene extends Phaser.Scene {
  constructor() {
    super(SceneKey.Cutscene);
  }

  create(data?: CutsceneData): void {
    this.scene.bringToTop();
    const c = campaign();
    const ill = (data?.id && c.illustrations[data.id]) || Object.values(c.illustrations)[0];
    this.cameras.main.setBackgroundColor(0x000000);
    if (!ill) {
      this.finish(!!data?.standalone);
      return;
    }
    const key = illustrationKey(ill.art);
    const img = this.add.image(NATIVE_WIDTH / 2, NATIVE_HEIGHT / 2, key).setOrigin(0.5);
    // A picture smaller than the screen (a backdrop stand-in) is scaled up by whole multiples.
    const k = Math.max(1, Math.floor(Math.min(NATIVE_WIDTH / img.width, NATIVE_HEIGHT / img.height)));
    img.setScale(k);
    const slack = Math.max(0, img.displayWidth - NATIVE_WIDTH) / 2;
    switch (ill.motion) {
      case 'pan-left':
        img.setX(NATIVE_WIDTH / 2 + Math.max(slack, 8));
        this.tweens.add({ targets: img, x: NATIVE_WIDTH / 2 - Math.max(slack, 8), duration: 14000, ease: 'Linear' });
        break;
      case 'pan-right':
        img.setX(NATIVE_WIDTH / 2 - Math.max(slack, 8));
        this.tweens.add({ targets: img, x: NATIVE_WIDTH / 2 + Math.max(slack, 8), duration: 14000, ease: 'Linear' });
        break;
      case 'pan-up':
        img.setY(NATIVE_HEIGHT / 2 + 8);
        this.tweens.add({ targets: img, y: NATIVE_HEIGHT / 2 - 8, duration: 14000, ease: 'Linear' });
        break;
      case 'flicker':
        this.time.addEvent({ delay: 140, loop: true, callback: () => img.setAlpha(0.9 + Math.random() * 0.1) });
        break;
      case 'drift':
        addDrift(this, illustrationLayers(ill.art));
        break;
      default:
        break;
    }
    this.cameras.main.fadeIn(400, 0, 0, 0);
    this.time.delayedCall(450, () => {
      void showDialogue(this, resolveLines(ill.narration)).then(() => this.finish(!!data?.standalone));
    });
  }

  private finish(standalone: boolean): void {
    this.cameras.main.fadeOut(300, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => {
      if (standalone) {
        this.scene.restart({ standalone: true });
        return;
      }
      this.game.events.emit(CUTSCENE_DONE);
      this.scene.stop();
    });
  }
}
