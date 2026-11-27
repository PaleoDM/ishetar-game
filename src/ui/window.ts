import Phaser from 'phaser';
import { UiKey } from '../art/keys';
import { WIN_BANDS, WIN_BORDER } from '../art/uiArt';
import { C } from '../art/palette';
import { bayer, Canvas } from '../art/pixel';
import { UI_DEPTH } from './text';

/** Banded SNES-style window fill (flat bands, a checker row at each seam), cached per size. */
function windowFill(scene: Phaser.Scene, w: number, h: number): string {
  const key = `ui-winfill-${w}x${h}`;
  if (scene.textures.exists(key)) return key;
  const c = new Canvas(w, h);
  const n = Math.max(2, Math.min(WIN_BANDS.length, Math.round(h / 7)));
  const bands = Array.from({ length: n }, (_, i) => WIN_BANDS[Math.round((i * (WIN_BANDS.length - 1)) / Math.max(1, n - 1))]);
  for (let y = 0; y < h; y++) {
    const v = ((y + 0.5) / h) * n;
    const i = Math.min(n - 1, Math.floor(v));
    const f = v - i;
    for (let x = 0; x < w; x++) {
      const seam = i < n - 1 && f > 1 - 1.5 / (h / n) && bayer(x, y) < 0.5;
      c.pixel(x, y, seam ? bands[i + 1] : bands[i]);
    }
  }
  scene.textures.addCanvas(key, c.commit());
  return key;
}

/** A framed window. Content should be placed at (x + UiWindow.PAD, y + UiWindow.PAD). */
export class UiWindow extends Phaser.GameObjects.Container {
  static readonly PAD = 6;
  readonly w: number;
  readonly h: number;

  constructor(scene: Phaser.Scene, x: number, y: number, w: number, h: number) {
    super(scene, x, y);
    this.w = w;
    this.h = h;
    if (w >= 16 && h >= 16 && scene.textures.exists(UiKey.window)) {
      const frame = scene.add.nineslice(0, 0, UiKey.window, undefined, w, h, 8, 8, 8, 8).setOrigin(0);
      const fill = scene.add.image(WIN_BORDER, WIN_BORDER, windowFill(scene, w - WIN_BORDER * 2, h - WIN_BORDER * 2)).setOrigin(0);
      this.add([frame, fill]);
    } else {
      const bg = scene.add.rectangle(0, 0, w, h, C.win2).setOrigin(0).setStrokeStyle(1, C.winLt);
      this.add(bg);
    }
    this.setScrollFactor(0).setDepth(UI_DEPTH);
    scene.add.existing(this);
  }
}

export function addWindow(scene: Phaser.Scene, x: number, y: number, w: number, h: number): UiWindow {
  return new UiWindow(scene, x, y, w, h);
}
