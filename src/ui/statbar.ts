import Phaser from 'phaser';
import { C } from '../art/palette';
import { UI_DEPTH, UiColor } from './text';

const mix = (a: number, b: number, t: number) => {
  const ch = (s: number) => Math.round((((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) / 8) * 8;
  return (Math.min(248, ch(16)) << 16) | (Math.min(248, ch(8)) << 8) | Math.min(248, ch(0));
};

/** A horizontal stat bar (HP, Mana). */
export class StatBar extends Phaser.GameObjects.Container {
  private fill: Phaser.GameObjects.Rectangle;
  private hi: Phaser.GameObjects.Rectangle;
  private lo: Phaser.GameObjects.Rectangle;
  private max: number;
  private shown = 0;
  private tween?: Phaser.Tweens.Tween;

  constructor(scene: Phaser.Scene, x: number, y: number, private barW: number, value: number, max: number, private color: number = UiColor.green) {
    super(scene, x, y);
    this.max = max;
    // Frame: dark outline, recessed track with a shadowed top row.
    const frame = scene.add.rectangle(-1, -1, barW + 2, 6, C.winInk).setOrigin(0);
    const track = scene.add.rectangle(0, 0, barW, 4, 0x282840).setOrigin(0);
    const trackTop = scene.add.rectangle(0, 0, barW, 1, 0x101020).setOrigin(0);
    this.fill = scene.add.rectangle(0, 0, barW, 4, color).setOrigin(0);
    this.hi = scene.add.rectangle(0, 0, barW, 1, color).setOrigin(0);
    this.lo = scene.add.rectangle(0, 3, barW, 1, color).setOrigin(0);
    this.add([frame, track, trackTop, this.fill, this.hi, this.lo]);
    this.setValue(value, false);
    this.setScrollFactor(0).setDepth(UI_DEPTH);
    scene.add.existing(this);
  }

  setValue(value: number, animate = true, max = this.max): this {
    this.max = max;
    const w = Math.max(0, Math.round((this.barW * Math.max(0, value)) / Math.max(1, max)));
    const base = value / max <= 0.25 && this.color === UiColor.green ? UiColor.red : this.color;
    this.fill.setFillStyle(base);
    this.hi.setFillStyle(mix(base, 0xffffff, 0.45));
    this.lo.setFillStyle(mix(base, 0x000000, 0.35));
    this.tween?.stop();
    if (animate) {
      const proxy = { w: this.shown };
      this.tween = this.scene.tweens.add({ targets: proxy, w, duration: 300, onUpdate: () => this.applyWidth(proxy.w) });
    } else this.applyWidth(w);
    return this;
  }

  /** A bar that is rebuilt mid-animation (the companion panel redraws on every publish) must not keep tweening its dead parts. */
  destroy(fromScene?: boolean): void {
    this.tween?.stop();
    this.tween = undefined;
    super.destroy(fromScene);
  }

  private applyWidth(w: number) {
    this.shown = w;
    const px = Math.round(w);
    for (const r of [this.fill, this.hi, this.lo]) {
      r.setVisible(px > 0);
      r.setSize(Math.max(1, px), r === this.fill ? 4 : 1);
    }
  }
}
