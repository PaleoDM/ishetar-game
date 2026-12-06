import Phaser from 'phaser';
import { FX_SIZE, FxKey } from './keys';
import { C } from './palette';
import { Canvas, addSheet, rng } from './pixel';

/**
 * Hit effects, 4 frames each. Drawn with geometry but coloured in hard palette bands
 * (no blending, no glow): each pixel picks one ramp colour.
 */

type Px = (x: number, y: number) => number | null;

function sheet(scene: Phaser.Scene, key: (typeof FxKey)[keyof typeof FxKey], frames: Px[], size?: number) {
  const s = size ?? FX_SIZE[key];
  const c = new Canvas(s * frames.length, s);
  frames.forEach((f, i) => {
    for (let y = 0; y < s; y++)
      for (let x = 0; x < s; x++) {
        const col = f(x, y);
        if (col !== null) c.pixel(i * s + x, y, col);
      }
  });
  addSheet(scene, key, c, s, s, frames.length);
}

// ---------------------------------------------------------------- slash: a white crescent with a steel-blue edge

function slashFrame(t: number): Px {
  // Crescent between two circles; t sweeps how much of the arc is drawn and how thick it is.
  const ox = 5;
  const oy = 27;
  const R = 25;
  const thick = [2.5, 6, 4, 1.6][t];
  const a0 = -Math.PI / 2 - 0.15;
  const a1 = 0.15;
  const head = [0.55, 1, 1, 1][t];
  const tail = [0, 0, 0.3, 0.6][t];
  return (x, y) => {
    const dx = x + 0.5 - ox;
    const dy = y + 0.5 - oy;
    const a = Math.atan2(dy, dx);
    if (a < a0 || a > a1) return null;
    const u = (a - a0) / (a1 - a0); // 0 at the top, 1 at the right
    const along = 1 - u; // the slash travels top-right -> bottom-left visually after the swing
    if (along > head || along < tail) return null;
    const taper = Math.sin(Math.PI * Math.min(1, Math.max(0, (along - tail) / Math.max(0.01, head - tail))));
    const w = thick * (0.35 + 0.65 * taper);
    const r = Math.hypot(dx, dy);
    const d = R - r;
    if (d < 0 || d > w) return null;
    if (t === 3) return d < w * 0.6 ? C.ice2 : C.ice1;
    if (d < w * 0.45) return C.ice4;
    if (d < w * 0.8) return C.ice3;
    return C.ice2;
  };
}

function withSparks(base: Px, seed: number, n: number, radius: number, cx: number, cy: number, colors: number[]): Px {
  const r = rng(seed);
  const pts = Array.from({ length: n }, () => {
    const a = r() * Math.PI * 2;
    const d = radius * (0.6 + r() * 0.4);
    return { x: Math.round(cx + Math.cos(a) * d), y: Math.round(cy + Math.sin(a) * d), c: colors[Math.floor(r() * colors.length)], big: r() < 0.4 };
  });
  return (x, y) => {
    for (const p of pts) {
      if (x === p.x && y === p.y) return p.c;
      if (p.big && Math.abs(x - p.x) + Math.abs(y - p.y) === 1) return colors[colors.length - 1];
    }
    return base(x, y);
  };
}

// ---------------------------------------------------------------- bolt: an icy star burst with flying shards

function star(cx: number, cy: number, spikes: number, len: number, core: number, rot: number): Px {
  return (x, y) => {
    const dx = x + 0.5 - cx;
    const dy = y + 0.5 - cy;
    const r = Math.hypot(dx, dy);
    if (r < core) return r < core * 0.5 ? C.ice4 : C.ice3;
    const a = Math.atan2(dy, dx) + rot;
    const seg = (Math.PI * 2) / spikes;
    const off = Math.abs(((a % seg) + seg) % seg - seg / 2); // angular distance from spike centre
    const width = (1.6 - (r / len) * 1.2) / Math.max(1, r * 0.35);
    if (r > len || off > width) return null;
    return r < len * 0.45 ? C.ice3 : r < len * 0.8 ? C.ice2 : C.ice1;
  };
}

function shards(cx: number, cy: number, radius: number, seed: number, size: number): Px {
  const r = rng(seed);
  const list = Array.from({ length: 7 }, (_, i) => {
    const a = (i / 7) * Math.PI * 2 + r() * 0.4;
    return { x: cx + Math.cos(a) * radius, y: cy + Math.sin(a) * radius, a };
  });
  return (x, y) => {
    for (const s of list) {
      // diamond pointing outward
      const dx = x + 0.5 - s.x;
      const dy = y + 0.5 - s.y;
      const u = dx * Math.cos(s.a) + dy * Math.sin(s.a);
      const v = -dx * Math.sin(s.a) + dy * Math.cos(s.a);
      const m = Math.abs(u) / (size * 1.6) + Math.abs(v) / (size * 0.7);
      if (m <= 1) return m < 0.45 ? C.ice4 : u > 0 ? C.ice2 : C.ice3;
    }
    return null;
  };
}

const layer = (...fs: Px[]): Px => (x, y) => {
  for (const f of fs) {
    const c = f(x, y);
    if (c !== null) return c;
  }
  return null;
};

// ---------------------------------------------------------------- burst: an expanding fireball with smoke

function fireball(cx: number, cy: number, radius: number, hollow: number, seed: number, smoke: boolean, ramp: readonly number[] = [C.fire0, C.fire1, C.fire2, C.fire3, C.fire4]): Px {
  const r = rng(seed);
  const bumps = Array.from({ length: 16 }, () => r());
  return (x, y) => {
    const dx = x + 0.5 - cx;
    const dy = y + 0.5 - cy;
    const a = Math.atan2(dy, dx);
    const k = ((a + Math.PI) / (Math.PI * 2)) * 16;
    const i = Math.floor(k) % 16;
    const t = k - Math.floor(k);
    const bump = bumps[i] * (1 - t) + bumps[(i + 1) % 16] * t;
    // Flames lick upward: the edge reaches further on the top half.
    const edge = radius * (0.78 + bump * 0.3) * (dy < 0 ? 1.12 : 0.95);
    const d = Math.hypot(dx, dy * 1.05);
    if (d > edge) return null;
    if (d < hollow) return null;
    const u = (d - hollow) / Math.max(1, edge - hollow); // 0 inner .. 1 outer
    if (smoke && u > 0.82 && dy < 0) return bump > 0.5 ? C.stone2 : C.stone1;
    const idx = hollow > 0 ? (u < 0.25 ? 3 : u < 0.55 ? 2 : u < 0.82 ? 1 : 0) : u < 0.3 ? 4 : u < 0.55 ? 3 : u < 0.78 ? 2 : u < 0.92 ? 1 : 0;
    return ramp[idx];
  };
}

function puffs(cx: number, cy: number, seed: number, n: number, spread: number): Px {
  const r = rng(seed);
  const list = Array.from({ length: n }, () => ({ x: cx + (r() - 0.5) * spread * 2, y: cy - r() * spread, rad: 3 + r() * 4 }));
  return (x, y) => {
    for (const p of list) {
      const d = Math.hypot(x + 0.5 - p.x, y + 0.5 - p.y);
      if (d <= p.rad) return d < p.rad * 0.5 && y < p.y ? C.stone3 : d < p.rad * 0.8 ? C.stone2 : C.stone1;
    }
    return null;
  };
}

// ---------------------------------------------------------------- aura (support: heals / buffs), internal key

export const FX_AURA_KEY = 'fx-aura';

function aura(t: number): Px {
  // A ring of light rising and opening, with motes floating up.
  const cy = 22 - t * 3;
  const rx = 6 + t * 3;
  const ry = 2 + t;
  const motes = [
    [6, 26 - t * 5],
    [25, 24 - t * 6],
    [11, 18 - t * 5],
    [21, 14 - t * 4],
    [16, 9 - t * 3],
  ];
  return (x, y) => {
    for (const [mx, my] of motes) {
      if (x === mx && y === my) return t < 3 ? C.gold3 : C.gold2;
      if (t < 2 && Math.abs(x - mx) + Math.abs(y - my) === 1) return C.grass4;
    }
    const dx = (x + 0.5 - 16) / rx;
    const dy = (y + 0.5 - cy) / ry;
    const d = dx * dx + dy * dy;
    if (t < 3 && d <= 1 && d >= 0.45) return y < cy ? C.grass5 : C.grass4;
    if (t === 3 && d <= 1 && d >= 0.75) return C.grass3;
    return null;
  };
}

export function generateFx(scene: Phaser.Scene): void {
  sheet(scene, FX_AURA_KEY as (typeof FxKey)[keyof typeof FxKey], [aura(0), aura(1), aura(2), aura(3)], 32);
  sheet(scene, FxKey.slash, [
    slashFrame(0),
    withSparks(slashFrame(1), 3, 3, 13, 16, 16, [C.ice3, C.ice4]),
    withSparks(slashFrame(2), 5, 5, 14, 16, 16, [C.ice2, C.ice3]),
    withSparks(slashFrame(3), 9, 4, 15, 16, 16, [C.ice1, C.ice2]),
  ]);

  sheet(scene, FxKey.bolt, [
    star(16, 16, 4, 7, 2.2, Math.PI / 4),
    layer(star(16, 16, 8, 14, 3.6, 0), shards(16, 16, 11, 2, 2.2)),
    layer(shards(16, 16, 12, 4, 3), star(16, 16, 4, 9, 2, Math.PI / 4)),
    withSparks(shards(16, 16, 14, 6, 1.6), 8, 8, 14, 16, 16, [C.ice2, C.ice3]),
  ]);

  sheet(scene, FxKey.burst, [
    fireball(24, 26, 7, 0, 1, false),
    fireball(24, 25, 15, 0, 2, false),
    layer(fireball(24, 24, 21, 6, 3, true), puffs(24, 18, 4, 3, 8)),
    withSparks(layer(puffs(24, 16, 6, 6, 14), fireball(24, 26, 9, 5, 5, false)), 7, 10, 20, 24, 22, [C.fire2, C.fire3]),
  ]);

  // Sombra's Lightning Storm (D-461): the storm's own burst, recoloured from fire to the Ice FX ramp's blue and white
  const lightning = [C.ice0, C.ice1, C.ice2, C.ice3, C.ice4];
  sheet(scene, FxKey.lightningStorm, [
    fireball(24, 26, 7, 0, 1, false, lightning),
    fireball(24, 25, 15, 0, 2, false, lightning),
    layer(fireball(24, 24, 21, 6, 3, true, lightning), puffs(24, 18, 4, 3, 8)),
    withSparks(layer(puffs(24, 16, 6, 6, 14), fireball(24, 26, 9, 5, 5, false, lightning)), 7, 10, 20, 24, 22, [C.ice3, C.ice4]),
  ]);
}
