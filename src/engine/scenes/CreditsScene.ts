/**
 * CREDITS (D-129): the `ending` story action's last stop. The manifest's credit blocks scroll up over black, the title theme plays,
 * and the scene returns to the title when the last line has gone by (or on a tap or confirm held for a skip). There is no
 * end-of-game save: the player comes back to the title with their saves as they were.
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';
import { audio } from '../../audio';
import { campaign } from '../../campaign';
import { hudBus } from '../../hud/bus';
import { input } from '../../platform/input';
import { UiColor, addText } from '../../ui';
import { creditLines } from '../credits';
import { GAME_TITLE } from './menuText';
import { SceneKey } from './keys';

/** Pixels per second the roll moves, and the faster rate while a confirm or a tap is held. */
const SPEED = 22;
const FAST = 110;
const LINE = 12;

export class CreditsScene extends Phaser.Scene {
  private roll!: Phaser.GameObjects.Container;
  private endY = 0;
  private fast = false;
  private leaving = false;

  constructor() {
    super(SceneKey.Credits);
  }

  create(): void {
    this.leaving = false;
    this.fast = false;
    hudBus.set({ mode: 'other', title: GAME_TITLE, subtitle: '' });
    this.cameras.main.setBackgroundColor(0x000000);
    const theme = campaign().manifest.music?.title;
    if (theme) audio.playMusic(theme);

    const lines = creditLines(campaign().manifest.credits);
    this.roll = this.add.container(0, NATIVE_HEIGHT);
    let y = 0;
    for (const l of lines) {
      if (l.text) this.roll.add(addText(this, NATIVE_WIDTH / 2, y, l.text, { align: 'center', color: l.heading ? UiColor.gold : UiColor.white }));
      y += LINE;
    }
    this.endY = -(y + 8);
    this.cameras.main.fadeIn(600, 0, 0, 0);

    const off = input.onPress((a) => (a === 'confirm' || a === 'menu') && (this.fast = true));
    const down = () => (this.fast = true);
    const up = () => (this.fast = false);
    this.input.on('pointerdown', down);
    this.input.on('pointerup', up);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      off();
      this.input.off('pointerdown', down);
      this.input.off('pointerup', up);
    });
    if (!lines.length) this.toTitle();
  }

  update(_t: number, dt: number): void {
    if (this.leaving) return;
    this.roll.y -= ((this.fast ? FAST : SPEED) * dt) / 1000;
    if (this.roll.y <= this.endY) this.toTitle();
  }

  private toTitle(): void {
    if (this.leaving) return;
    this.leaving = true;
    this.cameras.main.fadeOut(900, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Title));
  }
}
