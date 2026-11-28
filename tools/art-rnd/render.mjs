// Art R&D, trial 1: render a signed-distance model down to pixel art, deterministically, on the CPU.
// Pipeline: supersampled orthographic ray-march -> toon bands per material (light from the upper
// left, with cast shadows) -> majority-vote downsample (clean shapes, no blended colours) ->
// silhouette cleanup -> band-cluster cleanup -> 1px selective outline (outer and depth edges) ->
// palette characters. Hand stamps go on afterwards (stamps.mjs).
import { add, sub, mul, dot, cross, norm } from './sdf.mjs';

/** The 16 colours. Every material's ramp is hue-shifted: shadows cool toward plum, lights warm. */
export const PAL = {
  K: 0x2a1418, // warm ink
  h: 0x7a2416, H: 0xc0461e, I: 0xee7c36, // copper hair
  s: 0xd4846a, S: 0xf8c8a2, // skin
  y: 0x5a3018, Y: 0x9a6428, z: 0xd6a444, Z: 0xf6e6a2, // bronze-gold (y doubles as leather shadow)
  t: 0xaea6c0, T: 0xe0dad4, U: 0xfcfaf2, // white surcoat (t doubles as the mail glint)
  c: 0x4a4258, C: 0x7a7088, // grey mail
  L: 0x7e4a2a, // leather, haft
};

/** ramp: dark -> light. th: N·L thresholds between bands. lit/dark: the outline on the lit and shadow sides. */
export const MATS = {
  hair: { ramp: ['h', 'H', 'I'], th: [-0.05, 0.55], lit: 'h', dark: 'K' },
  skin: { ramp: ['s', 'S'], th: [0.05], lit: 'h', dark: 'K' },
  gold: { ramp: ['y', 'Y', 'z', 'Z'], th: [-0.3, 0.3, 0.82], lit: 'y', dark: 'K', spec: 0.975 },
  white: { ramp: ['t', 'T', 'U'], th: [-0.3, 0.45], lit: 'C', dark: 'c' },
  mail: { ramp: ['c', 'C', 't'], th: [0.0, 0.9], lit: 'c', dark: 'K' },
  leather: { ramp: ['y', 'L', 'Y'], th: [-0.05, 0.6], lit: 'y', dark: 'K' },
  wood: { ramp: ['y', 'L', 'Y'], th: [-0.3, 0.45], lit: 'y', dark: 'K' },
};

/** An orthographic camera orbiting the model: azimuth 0 looks at her front, 90 at her left side. */
export function camera({ azim, elev, center, scale, W, H }) {
  const a = (azim * Math.PI) / 180, e = (elev * Math.PI) / 180;
  const c = [Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)]; // toward the camera
  const r = norm([Math.cos(a), 0, -Math.sin(a)]);
  const u = cross(c, r);
  const project = (p) => {
    const d = sub(p, center);
    return [dot(d, r) * scale + W / 2, H / 2 - dot(d, u) * scale, dot(d, c)];
  };
  return { c, r, u, center, scale, W, H, project };
}

/** Light from the upper left of the picture, a little toward the viewer (camera space). */
const LIGHT_CAM = norm([-0.45, 0.6, 0.7]);

export function render(parts, cam, { ss = 4, shadows = true } = {}) {
  const t0 = Date.now();
  const { W, H, c, r, u, center, scale } = cam;
  const L = norm(add(add(mul(r, LIGHT_CAM[0]), mul(u, LIGHT_CAM[1])), mul(c, LIGHT_CAM[2])));
  const HV = norm(add(L, c));
  const SW = W * ss, SH = H * ss, N = SW * SH;
  const FAR = 200;
  const pid = new Int16Array(N).fill(-1);
  const depth = new Float32Array(N);
  const band = new Int8Array(N);
  const bounds = parts.map((p) => {
    const [x, y, z] = cam.project(p.bound.c);
    return { x, y, z, rr: (p.bound.r + 1.5) * scale, r: p.bound.r + 1.5, c: p.bound.c };
  });
  let steps = 0;
  // Evaluate the scene at a point. `cand` is a list of part indices; returns [dist, partIndex].
  const evalAt = (x, y, z, cand) => {
    let best = 1e9, bi = -1;
    for (let k = 0; k < cand.length; k++) {
      const i = cand[k], b = bounds[i];
      const lb = Math.hypot(x - b.c[0], y - b.c[1], z - b.c[2]) - b.r;
      if (lb > best) continue;
      const d = parts[i].f(x, y, z);
      if (d < best) { best = d; bi = i; }
    }
    return [best, bi];
  };
  const all = parts.map((_, i) => i);
  const nrm = (f, x, y, z) => {
    const e = 0.04;
    return norm([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)]);
  };
  for (let sy = 0; sy < SH; sy++) {
    const Y = (sy + 0.5) / ss;
    for (let sx = 0; sx < SW; sx++) {
      const Xp = (sx + 0.5) / ss;
      const cand = [];
      let tmin = 1e9, tmax = -1e9;
      for (let i = 0; i < bounds.length; i++) {
        const b = bounds[i];
        const dx = Xp - b.x, dy = Y - b.y;
        if (dx * dx + dy * dy < b.rr * b.rr) {
          cand.push(i);
          tmin = Math.min(tmin, FAR - (b.z + b.r));
          tmax = Math.max(tmax, FAR - (b.z - b.r));
        }
      }
      if (!cand.length) continue;
      const ox = (Xp - W / 2) / scale, oy = (H / 2 - Y) / scale;
      const o = add(add(add(center, mul(r, ox)), mul(u, oy)), mul(c, FAR));
      let t = tmin, hit = -1;
      for (let it = 0; it < 160 && t < tmax; it++) {
        steps++;
        const px = o[0] - c[0] * t, py = o[1] - c[1] * t, pz = o[2] - c[2] * t;
        const [d, bi] = evalAt(px, py, pz, cand);
        if (d < 0.01) { hit = bi; break; }
        t += Math.max(d * 0.85, 0.01);
      }
      if (hit < 0) continue;
      const idx = sy * SW + sx;
      const px = o[0] - c[0] * t, py = o[1] - c[1] * t, pz = o[2] - c[2] * t;
      const part = parts[hit];
      const n = nrm(part.f, px, py, pz);
      let v = dot(n, L);
      if (shadows && v > -0.1) {
        let st = 0.6, lit = 1;
        for (let k = 0; k < 48 && st < 40; k++) {
          const qx = px + n[0] * 0.3 + L[0] * st, qy = py + n[1] * 0.3 + L[1] * st, qz = pz + n[2] * 0.3 + L[2] * st;
          const [d, bi] = evalAt(qx, qy, qz, all);
          if (d < 0.05) { if (bi !== hit || st > 2.5) { lit = 0; break; } }
          st += Math.max(d, 0.15);
        }
        if (!lit) v = Math.min(v, -0.25);
      }
      const m = MATS[part.mat];
      let bnd = 0;
      while (bnd < m.th.length && v > m.th[bnd]) bnd++;
      if (m.spec && bnd === m.ramp.length - 2 && dot(n, HV) > m.spec) bnd = m.ramp.length - 1;
      pid[idx] = hit;
      depth[idx] = FAR - t;
      band[idx] = bnd;
    }
  }
  return { pid, depth, band, ss, SW, SH, W, H, ms: Date.now() - t0, steps };
}

/** Majority-vote downsample: each output pixel takes the part that covers most of it and that
 * part's most common band. Thin parts (the haft) win a pixel at 30% coverage so lines survive. */
export function downsample(buf, parts) {
  const { pid, depth, band, ss, SW, W, H } = buf;
  const out = { W, H, part: new Int16Array(W * H).fill(-1), band: new Int8Array(W * H), depth: new Float32Array(W * H) };
  const n2 = ss * ss;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const cnt = new Map();
    let hits = 0;
    for (let j = 0; j < ss; j++) for (let i = 0; i < ss; i++) {
      const k = (y * ss + j) * SW + x * ss + i, p = pid[k];
      if (p < 0) continue;
      hits++;
      let e = cnt.get(p);
      if (!e) { e = { n: 0, d: 0, b: [0, 0, 0, 0] }; cnt.set(p, e); }
      e.n++; e.d += depth[k]; e.b[band[k]]++;
    }
    if (!hits) continue;
    let win = -1, wn = -1;
    for (const [p, e] of cnt) {
      const w = parts[p].thin ? e.n * 2.6 : e.n;
      if (w > wn) { wn = w; win = p; }
    }
    const e = cnt.get(win);
    const thinWin = parts[win].thin && e.n >= n2 * 0.3;
    if (!thinWin && hits < n2 * 0.5) continue;
    if (!thinWin && parts[win].thin) {
      // a thin part that does not reach 30% hands the pixel to the next best part
      let w2 = -1, n2b = -1;
      for (const [p, e2] of cnt) if (!parts[p].thin && e2.n > n2b) { n2b = e2.n; w2 = p; }
      if (w2 < 0) continue;
      win = w2;
    }
    const ee = cnt.get(win);
    let bb = 0;
    for (let b = 1; b < 4; b++) if (ee.b[b] > ee.b[bb]) bb = b;
    const o = y * W + x;
    out.part[o] = win; out.band[o] = bb; out.depth[o] = ee.d / ee.n;
  }
  return out;
}

const N4 = [[1, 0], [-1, 0], [0, 1], [0, -1]];

/** Replace a rendered thin part (the haft) with a clean, two-pixel straight line between its
 * projected ends: lit column on the left, shadow column on the right, depth-tested. */
export function cleanLine(g, parts, cam, name, a, b) {
  const pi = parts.findIndex((p) => p.name === name);
  const { W, H } = g;
  for (let k = 0; k < W * H; k++) if (g.part[k] === pi) g.part[k] = -1;
  const A = cam.project(a), B = cam.project(b);
  const n = Math.ceil(Math.max(Math.abs(B[0] - A[0]), Math.abs(B[1] - A[1]))) * 2;
  const vertical = Math.abs(B[1] - A[1]) >= Math.abs(B[0] - A[0]);
  for (let i = 0; i <= n; i++) {
    const t = i / n, x = A[0] + (B[0] - A[0]) * t, y = A[1] + (B[1] - A[1]) * t, z = A[2] + (B[2] - A[2]) * t;
    const cells = vertical ? [[Math.round(x - 1), Math.floor(y), 2], [Math.round(x), Math.floor(y), 1]] : [[Math.floor(x), Math.round(y - 1), 2], [Math.floor(x), Math.round(y), 1]];
    for (const [cx, cy, bnd] of cells) {
      if (cx < 0 || cy < 0 || cx >= W || cy >= H) continue;
      const k = cy * W + cx;
      if (g.part[k] >= 0 && g.part[k] !== pi && g.depth[k] > z + 0.2) continue;
      g.part[k] = pi; g.band[k] = bnd; g.depth[k] = z;
    }
  }
}

/** Silhouette cleanup: drop one-pixel spurs, fill one-pixel notches (thin parts are left alone). */
export function cleanSilhouette(g, parts) {
  const { W, H, part } = g;
  const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : part[y * W + x]);
  for (let pass = 0; pass < 2; pass++) {
    const kill = [], fill = [];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const p = at(x, y);
      let nf = 0; const cnt = new Map();
      for (const [dx, dy] of N4) { const q = at(x + dx, y + dy); if (q >= 0) { nf++; cnt.set(q, (cnt.get(q) || 0) + 1); } }
      if (p >= 0 && !parts[p].thin && nf <= 1) kill.push(y * W + x);
      if (p < 0 && nf >= 3) {
        let bq = -1, bn = 0; for (const [q, n] of cnt) if (n > bn) { bn = n; bq = q; }
        if (!parts[bq].thin) fill.push([y * W + x, bq, x, y]);
      }
    }
    for (const k of kill) g.part[k] = -1;
    for (const [k, q, x, y] of fill) {
      g.part[k] = q;
      let d = 0, n = 0, b = 0;
      for (const [dx, dy] of N4) { const xx = x + dx, yy = y + dy; if (at(xx, yy) === q) { d += g.depth[yy * W + xx]; b = g.band[yy * W + xx]; n++; } }
      g.depth[k] = d / n; g.band[k] = b;
    }
  }
}

/** Band cleanup: a tone island of one or two pixels inside a part takes its neighbours' tone. */
export function cleanBands(g, minSize = 3) {
  const { W, H, part, band } = g;
  const seen = new Uint8Array(W * H);
  for (let s = 0; s < W * H; s++) {
    if (seen[s] || part[s] < 0) continue;
    const comp = [s]; seen[s] = 1;
    for (let i = 0; i < comp.length; i++) {
      const k = comp[i], x = k % W, y = (k / W) | 0;
      for (const [dx, dy] of N4) {
        const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
        const q = yy * W + xx;
        if (!seen[q] && part[q] === part[s] && band[q] === band[s]) { seen[q] = 1; comp.push(q); }
      }
    }
    if (comp.length >= minSize) continue;
    const votes = [0, 0, 0, 0];
    for (const k of comp) {
      const x = k % W, y = (k / W) | 0;
      for (const [dx, dy] of N4) {
        const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
        const q = yy * W + xx;
        if (part[q] === part[s] && band[q] !== band[s]) votes[band[q]]++;
      }
    }
    let bb = -1, bn = 0; for (let b = 0; b < 4; b++) if (votes[b] > bn) { bn = votes[b]; bb = b; }
    if (bb >= 0) for (const k of comp) band[k] = bb;
  }
}

/** Colour the grid and draw the selective outline: outside the silhouette, and on the far side of
 * every depth edge between parts. Lit side (upper left) takes the material's dark tone, the
 * shadow side takes ink. Returns a W×H array of palette characters ('.' = transparent). */
export function colourAndOutline(g, parts, { depthEdge = 1.6 } = {}) {
  const { W, H, part, band, depth } = g;
  const px = new Array(W * H).fill('.');
  for (let k = 0; k < W * H; k++) if (part[k] >= 0) { const m = MATS[parts[part[k]].mat]; px[k] = m.ramp[Math.min(band[k], m.ramp.length - 1)]; }
  const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : part[y * W + x]);
  const line = new Array(W * H).fill(null);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const k = y * W + x, p = at(x, y);
    let lit = 0, dark = 0, src = -1, srcLit = -1;
    for (const [dx, dy] of N4) {
      const q = at(x + dx, y + dy); if (q < 0) continue;
      const kq = (y + dy) * W + x + dx;
      if (p >= 0) {
        if (q === p || !parts[q].rim && parts[q].mat === parts[p].mat && Math.abs(depth[kq] - depth[k]) < 3) continue;
        if (depth[kq] - depth[k] < (parts[q].rim ? 0.4 : depthEdge)) continue; // the neighbour must stand in front
      }
      // the neighbour (the front shape) lies right/below us => we are on its lit (upper-left) side
      if (dx > 0 || dy > 0) { lit++; srcLit = q; } else { dark++; src = q; }
    }
    if (!lit && !dark) continue;
    const q = dark ? src : srcLit;
    const m = MATS[parts[q].mat];
    line[k] = dark ? m.dark : m.lit;
  }
  for (let k = 0; k < W * H; k++) if (line[k]) px[k] = line[k];
  return px;
}

/** Remove orphan pixels: a pixel unlike all four neighbours takes the most common neighbour. */
export function cleanOrphans(px, W, H, keep = new Set()) {
  const out = px.slice();
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
    const k = y * W + x, v = px[k];
    if (v === '.' || keep.has(k)) continue;
    const ns = [px[k - 1], px[k + 1], px[k - W], px[k + W]];
    if (ns.includes(v)) continue;
    const cnt = {};
    for (const n of ns) if (n !== '.') cnt[n] = (cnt[n] || 0) + 1;
    let b = null, bn = 0; for (const n in cnt) if (cnt[n] > bn) { bn = cnt[n]; b = n; }
    if (b && bn >= 2) out[k] = b;
  }
  return out;
}
