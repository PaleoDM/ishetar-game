/**
 * TITLE (D-080, D-081): the campaign art pack's `title-backdrop` full screen with `title-logo`
 * over it, a pulsing PRESS START and a credit line. Any confirm (A, Start, Enter) or a tap goes on
 * to save select. Until the art exists, a code-drawn fallback stands in: a dusk sky over the sea
 * and the word ISHETAR in the game font. Port of the original game's title flow, redrawn in code (D-007).
 */
import Phaser from 'phaser';
import { NATIVE_HEIGHT, NATIVE_WIDTH } from '../../config';
import { audio } from '../../audio';
import { campaign } from '../../campaign';
import { hudBus } from '../../hud/bus';
import { input } from '../../platform/input';
import { UiColor, addText } from '../../ui';
import { CREDIT, GAME_TITLE } from './menuText';
import { SceneKey } from './keys';

export const TITLE_BACKDROP = 'title-backdrop';
export const TITLE_LOGO = 'title-logo';
/** The maple title's motion layers (D-085): falling leaves (256x224, wraps both ways) and a two-frame water shimmer. */
export const TITLE_LEAVES = 'title-leaves';
export const TITLE_SHIMMER = 'title-shimmer';

const SKY: readonly number[] = [0x0c1038, 0x141a4c, 0x1e2460, 0x2c2c72, 0x403a82, 0x5a4a90, 0x7a5c98, 0xa070a0, 0xc88aa0, 0xe8a898, 0xf8c8a0];
const lerp = (a: number, b: number, t: number) => Math.round(a + (b - a) * t);
function skyAt(t: number): number {
  const f = Math.min(SKY.length - 1, Math.max(0, t * (SKY.length - 1)));
  const i = Math.min(SKY.length - 2, Math.floor(f));
  const a = SKY[i];
  const b = SKY[i + 1];
  const k = f - i;
  return (lerp(a >> 16, b >> 16, k) << 16) | (lerp((a >> 8) & 255, (b >> 8) & 255, k) << 8) | lerp(a & 255, b & 255, k);
}

/** The code-drawn stand-in: banded dusk sky, a few stars, the sea and dark cliffs. */
function drawFallbackBackdrop(scene: Phaser.Scene): void {
  const g = scene.add.graphics();
  const horizon = 150;
  for (let y = 0; y < horizon; y += 4) g.fillStyle(skyAt(y / horizon), 1).fillRect(0, y, NATIVE_WIDTH, 4);
  // Stars: fixed positions so every boot looks the same.
  let seed = 7;
  const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  for (let i = 0; i < 38; i++) {
    const y = Math.floor(rnd() * 90);
    g.fillStyle(y < 50 ? 0xf8f8f8 : 0xd8c8e0, 1).fillRect(Math.floor(rnd() * NATIVE_WIDTH), y, 1, 1);
  }
  // Sea: bands that darken toward the viewer, with a few glints.
  for (let y = horizon; y < NATIVE_HEIGHT; y += 4) g.fillStyle(lerp(0x40, 0x10, (y - horizon) / 74) * 0x10000 + lerp(0x58, 0x20, (y - horizon) / 74) * 0x100 + lerp(0x88, 0x48, (y - horizon) / 74), 1).fillRect(0, y, NATIVE_WIDTH, 4);
  for (let i = 0; i < 14; i++) g.fillStyle(0xf8c8a0, 0.7).fillRect(96 + Math.floor(rnd() * 64), horizon + 3 + Math.floor(rnd() * 60), 3 + Math.floor(rnd() * 5), 1);
  // Cliffs on both sides.
  g.fillStyle(0x0a0818, 1);
  const poly = (pts: [number, number][]) => g.fillPoints(pts.map(([x, y]) => new Phaser.Math.Vector2(x, y)), true);
  poly([[0, 118], [22, 112], [40, 124], [64, 134], [78, 160], [70, 224], [0, 224]]);
  poly([[256, 126], [232, 124], [214, 138], [196, 152], [188, 224], [256, 224]]);
}

export class TitleScene extends Phaser.Scene {
  private going = false;

  constructor() {
    super(SceneKey.Title);
  }

  create(): void {
    this.going = false;
    hudBus.set({ mode: 'other', title: GAME_TITLE, subtitle: '' });
    this.cameras.main.setBackgroundColor(0x000000);

    if (this.textures.exists(TITLE_BACKDROP)) this.add.image(NATIVE_WIDTH / 2, NATIVE_HEIGHT / 2, TITLE_BACKDROP);
    else drawFallbackBackdrop(this);
    this.addMotion();

    if (this.textures.exists(TITLE_LOGO)) {
      this.add.image(NATIVE_WIDTH / 2, 68, TITLE_LOGO);
    } else {
      // The name in the game font at 4x, whole-pixel steps so it stays crisp.
      const word = addText(this, 0, 0, GAME_TITLE, { color: UiColor.gold });
      const k = 4;
      word.setScale(k).setPosition(Math.floor((NATIVE_WIDTH - word.textWidth * k) / 2), 46);
    }

    const start = addText(this, NATIVE_WIDTH / 2, 164, 'PRESS START', { align: 'center' });
    this.tweens.add({ targets: start, alpha: 0.3, duration: 800, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
    addText(this, NATIVE_WIDTH / 2, 206, CREDIT, { align: 'center', color: UiColor.gray });

    this.cameras.main.fadeIn(500, 0, 0, 0);
    const off = input.onPress((a) => (a === 'confirm' || a === 'menu') && this.next());
    const onTap = () => this.next();
    this.input.on('pointerdown', onTap);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      off();
      this.input.off('pointerdown', onTap);
    });
  }

  /**
   * The backdrop's light motion, when the pack draws it: the water shimmer swaps its two frames about every 400 ms, and the
   * leaves fall (down and to the left) one pixel every 80 ms on a layer that wraps. Stepped by timers, so a paused clock
   * (the screenshot gate) holds it still.
   */
  private addMotion(): void {
    const shimmer = this.textures.exists(TITLE_SHIMMER) ? this.add.sprite(NATIVE_WIDTH / 2, NATIVE_HEIGHT / 2, TITLE_SHIMMER, 0) : null;
    const leaves = this.textures.exists(TITLE_LEAVES) ? this.add.tileSprite(0, 0, NATIVE_WIDTH, NATIVE_HEIGHT, TITLE_LEAVES).setOrigin(0) : null;
    let tick = 0;
    this.time.addEvent({
      delay: 80,
      loop: true,
      callback: () => {
        tick++;
        shimmer?.setFrame(Math.floor(tick / 5) % 2);
        leaves?.setTilePosition(tick % NATIVE_WIDTH, -(tick % NATIVE_HEIGHT));
      },
    });
  }

  private next(): void {
    if (this.going) return;
    this.going = true;
    // PRESS START is the first gesture, so it is what lets the browser play sound (D-114): unlock, then the title theme.
    audio.unlock();
    const theme = campaign().manifest.music?.title;
    if (theme) audio.playMusic(theme);
    this.cameras.main.fadeOut(250, 0, 0, 0);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => this.scene.start(SceneKey.Saves));
  }
}
