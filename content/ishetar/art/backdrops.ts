import Phaser from 'phaser';
import { CUT_GROUND_H, CUT_SHADOW_KEY, CutGroundKey } from '../../../src/art/backdrops';
import { BackdropKey } from './keys';
import { C } from '../../../src/art/palette';
import { Canvas, addSheet, bayer, rng } from '../../../src/art/pixel';

/**
 * PLACEHOLDER BACKDROPS, copied from the slice (content/slice/art/backdrops.ts; D-092 method). The Ishetar
 * battles use these two until the Ishetar backdrops (gate road, den, shrine dais) are drawn.
 *
 * Cutaway backdrops, 256x112. Painted procedurally but strictly in palette bands:
 * flat colour bands with a short ordered-dither seam between them, as SNES skies did.
 */
const W = 256;
const H = 112;

/** Banded vertical fill: colours[i] covers rows stops[i]..stops[i+1], dithered seams `seam` rows tall. */
function bands(c: Canvas, x0: number, x1: number, stops: number[], colors: number[], seam = 3) {
  for (let y = stops[0]; y < stops[stops.length - 1]; y++) {
    let i = 0;
    while (i < stops.length - 2 && y >= stops[i + 1]) i++;
    const next = Math.min(colors.length - 1, i + 1);
    const into = stops[i + 1] - y; // rows left in this band
    for (let x = x0; x < x1; x++) {
      let col = colors[i];
      if (into <= seam && next !== i) {
        const t = 1 - (into - 0.5) / seam; // 0..1 approaching the next band
        if (bayer(x, y) < t) col = colors[next];
      }
      c.pixel(x, y, col);
    }
  }
}

/** Smooth 1D value noise for silhouettes. */
function ridge(seed: number, scale: number, octaves = 3): (x: number) => number {
  const r = rng(seed);
  const pts = Array.from({ length: 64 }, () => r());
  const at = (i: number) => pts[((i % 64) + 64) % 64];
  return (x: number) => {
    let v = 0;
    let amp = 1;
    let f = 1 / scale;
    let tot = 0;
    for (let o = 0; o < octaves; o++) {
      const p = x * f;
      const i = Math.floor(p);
      const t = p - i;
      const s = t * t * (3 - 2 * t);
      v += (at(i + o * 7) * (1 - s) + at(i + 1 + o * 7) * s) * amp;
      tot += amp;
      amp *= 0.5;
      f *= 2;
    }
    return v / tot;
  };
}

function cloud(c: Canvas, cx: number, cy: number, w: number, seed: number) {
  const r = rng(seed);
  const puffs: { x: number; y: number; r: number }[] = [];
  const n = Math.max(3, Math.round(w / 9));
  for (let i = 0; i < n; i++) {
    const t = n === 1 ? 0.5 : i / (n - 1);
    const rr = 4 + r() * 5 + Math.sin(t * Math.PI) * 4;
    puffs.push({ x: cx - w / 2 + t * w, y: cy - Math.sin(t * Math.PI) * 3 - r() * 2, r: rr });
  }
  for (let y = cy - 16; y < cy + 8; y++)
    for (let x = Math.floor(cx - w / 2 - 12); x < cx + w / 2 + 12; x++) {
      let inside = false;
      let under = false;
      for (const p of puffs) {
        const d = Math.hypot(x - p.x, (y - p.y) * 1.25);
        if (d <= p.r) {
          inside = true;
          if (y - p.y > p.r * 0.35) under = true;
        }
      }
      if (!inside || y > cy + 3) continue;
      c.pixel(x, y, under || y > cy ? C.sky4 : C.cloud);
    }
}

function field(): Canvas {
  const c = new Canvas(W, H);
  // Sky: deep blue at the top to pale at the horizon.
  bands(c, 0, W, [0, 12, 24, 34, 43, 51, 60], [C.sky0, C.sky1, C.sky2, C.sky3, C.sky4, C.sky5]);
  cloud(c, 46, 20, 44, 3);
  cloud(c, 168, 13, 60, 7);
  cloud(c, 230, 34, 28, 11);
  cloud(c, 108, 40, 22, 5);

  // Far mountains (hazy blue), then nearer hills (green), then the field.
  const far = ridge(17, 40);
  const mid = ridge(29, 28);
  for (let x = 0; x < W; x++) {
    const top = Math.round(44 + far(x) * 16);
    const prev = Math.round(44 + far(x - 1) * 16);
    for (let y = top; y < 72; y++) {
      // lit rim on slopes that face the light (rising to the right), flat body below
      const rim = y === top && top <= prev;
      c.pixel(x, y, rim ? 0x98b8e0 : y < top + 3 && top < prev ? 0x88a8d8 : 0x6888b8);
    }
    const htop = Math.round(64 + mid(x) * 12);
    for (let y = htop; y < 86; y++) {
      let col = y < htop + 2 ? C.grass4 : y < htop + 6 ? C.grass3 : C.grass2;
      if (y >= htop + 2 && y < htop + 4 && bayer(x, y) < 0.5) col = C.grass3;
      c.pixel(x, y, col);
    }
  }
  // Tree clumps along the hill line.
  const r = rng(41);
  for (let i = 0; i < 14; i++) {
    const tx = Math.floor(r() * W);
    const ty = Math.round(64 + mid(tx) * 12) + 2;
    const rad = 3 + Math.floor(r() * 3);
    for (let y = -rad; y <= rad; y++)
      for (let x = -rad; x <= rad; x++) {
        if (x * x + y * y * 1.3 > rad * rad) continue;
        const lit = x + y < -rad * 0.6;
        c.pixel(tx + x, ty + y, lit ? C.leaf3 : x + y > rad * 0.5 ? C.leaf1 : C.leaf2);
      }
  }
  // The field the fighters stand on: lighter far away, darker and more detailed up close.
  bands(c, 0, W, [84, 90, 98, 112], [C.grass3, C.grass2, C.grass2], 2);
  for (let y = 84; y < H; y++) {
    const depth = (y - 84) / (H - 84);
    const step = Math.max(3, Math.round(14 - depth * 9));
    for (let x = (y * 7) % step; x < W; x += step) {
      const jitter = Math.floor(r() * step);
      const px = x + jitter;
      if (r() < 0.35 + depth * 0.3) {
        c.pixel(px, y, depth < 0.3 ? C.grass4 : C.grass1);
        if (depth > 0.4 && r() < 0.5) {
          c.pixel(px, y - 1, C.grass3);
          c.pixel(px + 1, y, C.grass1);
        }
      }
    }
  }
  // Horizon line where the field meets the hills.
  for (let x = 0; x < W; x++) c.pixel(x, 84, C.grass4);
  return c;
}

function forest(): Canvas {
  const c = new Canvas(W, H);
  // Deep green haze behind everything.
  bands(c, 0, W, [0, 18, 36, 56, 76, 90], [0x183828, 0x204430, 0x285038, 0x305c40, 0x386848]);
  const r = rng(77);
  // Far trunks: thin, hazy.
  for (let i = 0; i < 22; i++) {
    const x0 = Math.floor(r() * W);
    const w = 3 + Math.floor(r() * 4);
    for (let y = 0; y < 90; y++)
      for (let x = x0; x < x0 + w; x++) c.pixel(x, y, x === x0 ? 0x2c5840 : x === x0 + w - 1 ? 0x183828 : 0x204838);
  }
  // Mid trunks: proper bark with a lit left edge and dark grooves.
  const trunks = [8, 52, 104, 150, 198, 236];
  for (const [k, tx] of trunks.entries()) {
    const w = 10 + (k % 3) * 3;
    for (let y = 0; y < 94; y++) {
      const flare = y > 82 ? Math.floor((y - 82) / 2) : 0;
      for (let x = tx - flare; x < tx + w + flare; x++) {
        const u = (x - (tx - flare)) / (w + flare * 2);
        let col = u < 0.18 ? C.wood3 : u < 0.45 ? C.wood2 : u < 0.8 ? C.wood1 : C.wood0;
        if ((x * 3 + Math.floor(y / 5)) % 7 === 0 && u > 0.2) col = C.wood0;
        c.pixel(x, y, col);
      }
    }
  }
  // Canopy: overlapping leaf clumps across the top with lit upper-left edges.
  for (let i = 0; i < 70; i++) {
    const cx = Math.floor(r() * (W + 20)) - 10;
    const cy = Math.floor(r() * 26) - 4;
    const rad = 6 + Math.floor(r() * 9);
    for (let y = -rad; y <= rad; y++)
      for (let x = -rad; x <= rad; x++) {
        const d = Math.hypot(x, y * 1.2);
        if (d > rad) continue;
        const l = (-x - y) / (rad * 1.4);
        const col = l > 0.45 ? C.leaf4 : l > 0.05 ? C.leaf3 : l > -0.4 ? C.leaf2 : C.leaf1;
        c.pixel(cx + x, cy + y, col);
      }
  }
  // Hanging leaf fringe under the canopy (dithered edge).
  for (let x = 0; x < W; x++) {
    const depth = 26 + Math.round(Math.sin(x * 0.21) * 3 + Math.sin(x * 0.07) * 4);
    for (let y = 18; y < depth; y++) if (bayer(x, y) < 0.5 || y < depth - 3) c.pixel(x, y, y > depth - 2 ? C.leaf1 : C.leaf2);
  }
  // Forest floor.
  bands(c, 0, W, [88, 94, 102, 112], [C.grass2, C.grass1, C.grass1], 2);
  for (let y = 88; y < H; y++) {
    const depth = (y - 88) / (H - 88);
    for (let x = 0; x < W; x++) {
      const n = r();
      if (n < 0.06 + depth * 0.06) c.pixel(x, y, C.grass0);
      else if (n < 0.1 + depth * 0.05) c.pixel(x, y, C.dirt1);
      else if (n > 0.985) c.pixel(x, y, C.grass3);
    }
  }
  // Dappled light pools on the floor.
  for (let i = 0; i < 6; i++) {
    const px = Math.floor(r() * W);
    const py = 94 + Math.floor(r() * 14);
    const rw = 6 + Math.floor(r() * 8);
    for (let y = -2; y <= 2; y++)
      for (let x = -rw; x <= rw; x++) {
        if ((x * x) / (rw * rw) + (y * y) / 6 > 1) continue;
        if (bayer(px + x, py + y) < 0.6) c.pixel(px + x, py + y, C.grass3);
      }
  }
  // Ferns at the base of the trunks.
  for (const tx of trunks) {
    for (let f = 0; f < 3; f++) {
      const fx = tx - 6 + f * 9;
      for (let k = 0; k < 6; k++) {
        c.pixel(fx + k, 90 - Math.floor(k / 2), C.leaf3);
        c.pixel(fx - k, 90 - Math.floor(k / 2), C.leaf2);
        c.pixel(fx, 90 - k, C.leaf3);
      }
    }
  }
  return c;
}

/**
 * Extra art for the cutaway stage (not part of the shared contract): a foreground ground strip
 * that continues each backdrop below its 112px, and a dithered contact shadow.
 */

function ground(kind: 'field' | 'forest'): Canvas {
  const c = new Canvas(W, CUT_GROUND_H);
  const r = rng(kind === 'field' ? 91 : 93);
  if (kind === 'field') {
    bands(c, 0, W, [0, 22, CUT_GROUND_H], [C.grass2, C.grass1], 3);
    for (let y = 0; y < CUT_GROUND_H; y++) {
      const depth = y / CUT_GROUND_H;
      const step = Math.max(3, Math.round(8 - depth * 5));
      for (let x = (y * 5) % step; x < W; x += step) {
        if (r() > 0.45 + depth * 0.2) continue;
        const px = x + Math.floor(r() * step);
        const dark = y < 22 ? C.grass1 : C.grass0;
        c.pixel(px, y, dark);
        if (r() < 0.5) {
          c.pixel(px - 1, y - 1, y < 22 ? C.grass3 : C.grass2);
          c.pixel(px + 1, y - 1, y < 22 ? C.grass3 : C.grass2);
        }
      }
    }
  } else {
    bands(c, 0, W, [0, 20, CUT_GROUND_H], [C.grass1, C.grass0], 3);
    for (let y = 0; y < CUT_GROUND_H; y++)
      for (let x = 0; x < W; x++) {
        const n = r();
        if (n < 0.07) c.pixel(x, y, y < 20 ? C.grass0 : 0x102818);
        else if (n < 0.11) c.pixel(x, y, C.dirt1);
        else if (n < 0.125) c.pixel(x, y, C.dirt0);
        else if (n > 0.99) c.pixel(x, y, C.grass3);
      }
    // fallen leaves
    for (let i = 0; i < 40; i++) {
      const x = Math.floor(r() * W);
      const y = Math.floor(r() * CUT_GROUND_H);
      c.pixel(x, y, C.dirt2);
      c.pixel(x + 1, y, C.dirt1);
    }
  }
  return c;
}

function shadow(): Canvas {
  const w = 40;
  const h = 7;
  const c = new Canvas(w, h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const dx = (x + 0.5 - w / 2) / (w / 2);
      const dy = (y + 0.5 - h / 2) / (h / 2);
      const d = dx * dx + dy * dy;
      if (d > 1) continue;
      if (d < 0.45 || (x + y) % 2 === 0) c.pixel(x, y, 0x0c1810);
    }
  return c;
}

export function generateBackdrops(scene: Phaser.Scene): void {
  addSheet(scene, BackdropKey.field, field(), W, H, 1);
  addSheet(scene, BackdropKey.forest, forest(), W, H, 1);
  addSheet(scene, CutGroundKey.field, ground('field'), W, CUT_GROUND_H, 1);
  addSheet(scene, CutGroundKey.forest, ground('forest'), W, CUT_GROUND_H, 1);
  addSheet(scene, CUT_SHADOW_KEY, shadow(), 40, 7, 1);
}
