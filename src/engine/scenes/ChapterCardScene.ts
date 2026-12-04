/**
 * THE CHAPTER CARD (D-303): white-on-black, "CHAPTER 2" over "Level Cap: 5", between two stretches of the story. Launched over the field by the
 * `chapterCard` story action; emits CHAPTER_CARD_DONE and stops. It holds for a couple of seconds, or until a press once it has been up a moment.
 * Its words are the manifest's chapter title and cap (content), never typed here.
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';
import { input } from '../../platform/input';
import { UiColor, addText } from '../../ui';
import { CHAPTER_CARD_DONE, SceneKey } from './keys';

export interface ChapterCardData {
  title: string;
  levelCap: number;
}

const FADE_MS = 500;
const HOLD_MS = 2400;
const SKIP_AFTER_MS = 900;

export class ChapterCardScene extends Phaser.Scene {
  private leaving = false;

  constructor() {
    super(SceneKey.ChapterCard);
  }

  create(data: ChapterCardData): void {
    this.leaving = false;
    this.scene.bringToTop();
    this.cameras.main.setBackgroundColor(0x000000);
    const cx = NATIVE_WIDTH / 2;
    const cy = NATIVE_HEIGHT / 2;
    addText(this, cx, cy - 12, data.title, { align: 'center', color: UiColor.gold });
    addText(this, cx, cy + 4, `Level Cap: ${data.levelCap}`, { align: 'center', color: UiColor.white });
    this.cameras.main.fadeIn(FADE_MS, 0, 0, 0);

    let skippable = false;
    this.time.delayedCall(SKIP_AFTER_MS, () => (skippable = true));
    this.time.delayedCall(FADE_MS + HOLD_MS, () => this.finish());
    const off = input.onPress((a) => (a === 'confirm' || a === 'menu') && skippable && this.finish());
    const tap = () => skippable && this.finish();
    this.input.on('pointerdown', tap);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      off();
      this.input.off('pointerdown', tap);
    });
  }

  private finish(): void {
    if (this.leaving) return;
    this.leaving = true;
    this.cameras.main.fadeOut(FADE_MS, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => {
      this.game.events.emit(CHAPTER_CARD_DONE);
      this.scene.stop();
    });
  }
}
