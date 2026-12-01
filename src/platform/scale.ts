import type Phaser from 'phaser';
import { HUD_HEIGHT, HUD_MAX_HEIGHT, HUD_MIN_HEIGHT, NATIVE_HEIGHT, NATIVE_WIDTH } from '../config';

/**
 * Integer scaling in *device* pixels (D-058). Every canvas keeps its native size internally and is
 * shown at the same whole-number multiple of device pixels, so every game pixel is a crisp square.
 *
 * The page (index.html) is one centred column: game screen, companion panel, and on phones the
 * controls module, all the same width with the same gutter. #screen is whatever space is left
 * after the controls module, so we size against it:
 *  - pick the largest integer scale at which the screen plus a minimum-height panel fit;
 *  - on phones, give the panel exactly the remaining height (in native px) so there's no dead band;
 *  - publish the column width as --col-w so the controls module lines up with the screen.
 * The panel scene lays out from `this.scale.height` and re-lays out on Phaser.Scale.Events.RESIZE.
 */
/** Width the controls module is designed at (D-pad 120 + START + A/B 120 + padding). */
const PAD_DESIGN_W = 340;

export function attachIntegerScaling(main: Phaser.Game, hud: Phaser.Game | null): void {
  const screen = document.getElementById('screen');
  const stack = document.getElementById('stack');
  if (!screen || !stack) throw new Error('#screen / #stack missing');

  // ?dpr=N lets the desktop preview (dev.html) lay out exactly as a phone with that pixel density
  // would. Real devices never pass it.
  const forcedDpr = Number(new URLSearchParams(window.location.search).get('dpr')) || 0;

  const apply = () => {
    const dpr = forcedDpr || window.devicePixelRatio || 1;
    const touch = document.body.classList.contains('touch');
    const gap = hud ? parseFloat(getComputedStyle(stack).rowGap) || 0 : 0;
    // Width: allow the column to eat into the side gutters (down to 4 px) when that's what it
    // takes to reach the next whole scale. On a 360 px phone that's the difference between
    // 256 px and 341 px of screen.
    const availW = Math.max(screen.clientWidth, window.innerWidth - 8);
    const availH = screen.clientHeight - gap;
    if (availW <= 0 || availH <= 0) return;

    const minHud = hud ? (touch ? HUD_MIN_HEIGHT : HUD_HEIGHT) : 0;
    const scale = Math.max(
      1,
      Math.floor(Math.min((availW * dpr) / NATIVE_WIDTH, (availH * dpr) / (NATIVE_HEIGHT + minHud))),
    );
    let hudH = minHud;
    if (hud) {
      // The panel takes the height left under the screen at this scale, on phones and (D-233) on desktop too, so a desktop
      // window has room for the turn strip's two rows like a phone. Never shorter than the old fixed desktop panel.
      const fill = Math.floor((availH * dpr) / scale) - NATIVE_HEIGHT;
      hudH = Math.max(minHud, Math.min(HUD_MAX_HEIGHT, fill));
    }

    const colW = (NATIVE_WIDTH * scale) / dpr;
    document.documentElement.style.setProperty('--col-w', `${colW}px`);
    // The controls module always matches the column width; on narrow columns its contents scale
    // down together (designed at 340 px wide).
    document.documentElement.style.setProperty('--pad-k', `${Math.min(1, colW / PAD_DESIGN_W)}`);
    const show = (game: Phaser.Game, h: number) => {
      if (!game.canvas) return;
      if (game.scale.height !== h) game.scale.resize(NATIVE_WIDTH, h);
      game.canvas.style.width = `${colW}px`;
      game.canvas.style.height = `${(h * scale) / dpr}px`;
      game.scale.refresh();
    };
    show(main, NATIVE_HEIGHT);
    if (hud) show(hud, hudH);

    // If the panel hit its maximum height, centre the column in the space instead of leaving a
    // band above the controls.
    if (touch) {
      const used = ((NATIVE_HEIGHT + (hud ? hudH : 0)) * scale) / dpr + gap;
      stack.style.marginTop = `${Math.max(0, Math.floor((screen.clientHeight - used) / 2))}px`;
    }
  };

  window.addEventListener('resize', apply);
  window.addEventListener('orientationchange', () => setTimeout(apply, 100));
  apply();
  requestAnimationFrame(apply);
}

/** Touch layout is used on coarse-pointer devices, or forced with ?pad=1. */
export function detectTouchLayout(): boolean {
  const forced = new URLSearchParams(window.location.search).get('pad');
  if (forced === '1') return true;
  if (forced === '0') return false;
  return window.matchMedia('(pointer: coarse)').matches;
}
