// Art R&D, trial 1 ("sculpt and render"): Lyra's battle idle (A), attack key pose (B) and a front
// three-quarter view (C), all from the one 3D model, then the presentation sheet.
//   node tools/art-rnd/trial1.mjs        (from ishetar/)
// Outputs go to .snaps/art/rnd/ (outside git).
import fs from 'node:fs';
import { buildLyra, POSE_IDLE, POSE_ATTACK } from './lyra-model.mjs';
import { toWorld, dot, sub } from './sdf.mjs';
import { camera, render, downsample, cleanLine, cleanSilhouette, cleanBands, colourAndOutline, cleanOrphans, PAL } from './render.mjs';
import { place } from './stamps.mjs';
import { fromChars, writePNG, readPNG, canvas, blit, fillRect } from './png.mjs';

const OUT = '.snaps/art/rnd';
const W = 96, H = 96, SS = 6, SCALE = 0.97, ELEV = 12;
const FEET_Y = 94; // the soles sit on this row in every frame

const VIEWS = {
  A: { pose: POSE_IDLE, azim: 125, label: 'A  BATTLE IDLE' },
  B: { pose: POSE_ATTACK, azim: 125, label: 'B  ATTACK KEY POSE' },
  C: { pose: { ...POSE_IDLE, head: [12, -4, 0] }, azim: 35, label: 'C  FRONT 3/4' },
};

function frameView(key) {
  const v = VIEWS[key];
  const { parts, anchors } = buildLyra(v.pose);
  // Fix the camera so the ground point under the pelvis sits at the same pixel in every frame.
  const ground = [0, 0, 0];
  let cam = camera({ azim: v.azim, elev: ELEV, center: [0, 46, 0], scale: SCALE, W, H });
  const g0 = cam.project(ground);
  const shiftY = (FEET_Y - g0[1]) / SCALE;
  const dx = key === 'B' ? 6 : key === 'A' ? 4 : 0; // B's head swings far right, so the frame sits her a little left
  cam = camera({ azim: v.azim, elev: ELEV, center: [0, 46, 0].map((c, i) => c - cam.u[i] * shiftY + cam.r[i] * dx), scale: SCALE, W, H });

  const t0 = Date.now();
  const buf = render(parts, cam, { ss: SS });
  const g = downsample(buf, parts);
  cleanSilhouette(g, parts);
  cleanLine(g, parts, cam, 'haft', anchors.haftA, anchors.haftB);
  // the mace ball is replaced by its authored stamp
  const maceI = parts.findIndex((p) => p.name === 'mace');
  for (let k = 0; k < W * H; k++) if (g.part[k] === maceI) g.part[k] = -1;
  cleanBands(g);
  let px = colourAndOutline(g, parts);
  px = cleanOrphans(px, W, H);
  const tRender = Date.now() - t0;

  // ---- hand-authored layer -------------------------------------------------------------------
  const P = (p) => cam.project(p);
  const head = anchors.frames.head;
  const partAt = (q) => { const x = Math.round(q[0]), y = Math.round(q[1]); return x >= 0 && y >= 0 && x < W && y < H ? g.part[y * W + x] : -1; };
  const isPart = (q, name) => partAt(q) >= 0 && parts[partAt(q)].name === name;
  const facing = dot(anchors.headFwd, cam.c); // 1 = facing the camera, 0 = profile
  if (facing > 0.45) {
    const eR = P(anchors.eyeR), eL = P(anchors.eyeL);
    const [near, far] = eL[2] > eR[2] ? [eL, eR] : [eR, eL];
    place(px, W, H, 'eyeNear34', near);
    place(px, W, H, 'eyeFar34', far);
    place(px, W, H, 'brow34', [near[0], near[1] - 3]);
    place(px, W, H, 'brow34', [far[0], far[1] - 3]);
    const nose = P(anchors.nose); place(px, W, H, 'nose34', [nose[0] + 1, nose[1]]);
    const mouth = P(anchors.mouth); place(px, W, H, 'mouth34', [mouth[0] - 0.5, mouth[1]]);
    place(px, W, H, 'freckles34', P(toWorld(head, [3.3, 6.3, 5.2])));
    place(px, W, H, 'freckles34', P(toWorld(head, [-3.0, 6.3, 5.2])));
  } else {
    const e = P(anchors.eyeL);
    if (isPart(e, 'head')) {
      place(px, W, H, 'eyeProfile', e);
      place(px, W, H, 'browProfile', [e[0], e[1] - 3]);
      place(px, W, H, 'frecklesProfile', P(toWorld(head, [4.2, 6.2, 4.0])));
      const m = P(anchors.mouth); place(px, W, H, 'mouthProfile', [m[0] + 1, m[1]]);
    }
  }
  // the sun on whichever side of the surcoat faces us
  const back = dot(anchors.chestBackN, cam.c), front = dot(anchors.chestFrontN, cam.c);
  if (back > 0.15) place(px, W, H, back > 0.8 ? 'sun' : 'sunOblique', P(anchors.sunBack));
  if (front > 0.15) place(px, W, H, front > 0.8 ? 'sun' : 'sunOblique', P(anchors.sunFront));
  // the morningstar's head
  place(px, W, H, 'mace', P(anchors.maceC));
  // shine on the lit crown, placed on the hair mass
  const hairI = parts.findIndex((p) => p.name === 'hair');
  let x0 = W, y0 = H, x1 = 0, y1 = 0;
  for (let k = 0; k < W * H; k++) if (g.part[k] === hairI) { const x = k % W, y = (k / W) | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const hw = x1 - x0, hh = y1 - y0;
  place(px, W, H, 'shine', [x0 + hw * 0.34, y0 + hh * 0.2]);
  place(px, W, H, 'shineSmall', [x0 + hw * 0.58, y0 + hh * 0.12]);
  place(px, W, H, 'shineSmall', [x0 + hw * 0.18, y0 + hh * 0.42]);

  const used = new Set(px.filter((c) => c !== '.'));
  let top = H, bot = 0;
  for (let k = 0; k < W * H; k++) if (px[k] !== '.' && !['haft', 'collar', 'pommel'].includes(parts[g.part[k]]?.name)) { const y = (k / W) | 0; top = Math.min(top, y); bot = Math.max(bot, y); }
  const img = fromChars(px, W, H);
  writePNG(`${OUT}/trial1-lyra-${key}.png`, img);
  return { img, px, ms: buf.ms, total: tRender, colours: used.size, height: bot - top + 1, steps: buf.steps };
}

// ---- the sheet ---------------------------------------------------------------------------------

/** The game's 6x8 font, read straight from src/art/font.ts (read-only). */
function loadFont() {
  const src = fs.readFileSync('src/art/font.ts', 'utf8');
  const G = {};
  for (const m of src.matchAll(/^\s*(?:'(.)'|"(.)"|([A-Za-z0-9$_]))\s*:\s*'([.# ]*)'/gm)) G[m[1] ?? m[2] ?? m[3]] = m[4].split(' ').filter(Boolean);
  return G;
}
const FONT = loadFont();
function text(img, s, x, y, rgb, scale = 2) {
  for (const ch of s) {
    const rows = FONT[ch] ?? FONT[ch.toUpperCase()] ?? [];
    rows.forEach((r, j) => [...r].forEach((c, i) => { if (c === '#') fillRect(img, x + i * scale, y + j * scale, scale, scale, rgb); }));
    x += 6 * scale;
  }
}

/** Sarah, from the reference sheet (a 2x screenshot), brought back to her native pixels for display
 * only. Nothing of hers feeds the render. */
function sarahNative() {
  const s = readPNG('.snaps/art/bar/sf2-sarah-sheet.png');
  const o = canvas(W, H);
  const sx0 = 23, sy0 = 49; // a 192x192 window round the first idle frame, on the 2x grid
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let r = 0, gg = 0, b = 0;
    for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const k = ((sy0 + y * 2 + j) * s.W + sx0 + x * 2 + i) * 4; r += s.data[k]; gg += s.data[k + 1]; b += s.data[k + 2]; }
    const d = (y * W + x) * 4; o.data[d] = r / 4; o.data[d + 1] = gg / 4; o.data[d + 2] = b / 4; o.data[d + 3] = 255;
  }
  return o;
}

const res = {};
for (const k of ['A', 'B', 'C']) res[k] = frameView(k);
const sarah = sarahNative();
const qual = readPNG('.snaps/art/bar/lyra-quality-example.png');

const BG = 0x666666, PANEL = 0x202028, INK = 0xf0f0f0, DIM = 0xa0a0b0;
const colW = 392, gap = 8;
const SW = 4 * colW + 5 * gap, SH = 1500;
const sheet = canvas(SW, SH, PANEL);
text(sheet, 'ISHETAR ART TRIAL 1 - SCULPT AND RENDER - LYRA, ONE 3D MODEL', gap, 10, INK, 3);
const cols = [['A', res.A.img], ['B', res.B.img], ['C', res.C.img], ['SARAH', sarah]];
cols.forEach(([k, img], i) => {
  const x = gap + i * (colW + gap), y = 48;
  text(sheet, k === 'SARAH' ? 'SF2 SARAH (BAR) SAME PIXEL SIZE' : VIEWS[k].label, x, y, INK, 2);
  fillRect(sheet, x, y + 22, colW, 384 + 8 + 192 + 30, BG);
  blit(sheet, img, x + 4, y + 26, 4);
  text(sheet, '4X', x + 6, y + 30, DIM, 2);
  const y2 = y + 26 + 384 + 8;
  blit(sheet, img, x + 4, y2, 2);
  blit(sheet, img, x + 4 + 192 + 24, y2 + 48, 1);
  text(sheet, '2X', x + 6, y2 + 2, DIM, 2);
  text(sheet, '1X', x + 4 + 192 + 24, y2 + 30, DIM, 2);
  if (k !== 'SARAH') {
    const r = res[k];
    text(sheet, `${r.height} PX TALL  ${r.colours} COLOURS`, x, y2 + 192 + 10, INK, 2);
  } else text(sheet, 'ABOUT 70 PX TALL NATIVE', x, y2 + 192 + 10, INK, 2);
});
// palette strip
const py = 48 + 22 + 384 + 8 + 192 + 30 + 20;
text(sheet, 'PALETTE (16)', gap, py, INK, 2);
Object.values(PAL).forEach((c, i) => fillRect(sheet, gap + i * 28, py + 22, 26, 26, c));
// the quality example
const qy = py + 70;
text(sheet, 'QUALITY EXAMPLE (USER)', gap, qy, INK, 2);
blit(sheet, qual, gap, qy + 22, 1);
// big side-by-side at 4x of A against Sarah, the comparison that matters
const cx = gap + 494 + 24;
text(sheet, 'A BESIDE SARAH, 3X', cx, qy, INK, 2);
fillRect(sheet, cx, qy + 22, 96 * 3 * 2 + 16, 96 * 3 + 8, BG);
blit(sheet, sarah, cx + 4, qy + 26, 3);
blit(sheet, res.A.img, cx + 4 + 288 + 8, qy + 26, 3);
const by = qy + 22 + 296 + 24;
text(sheet, 'A, B AND C AT 3X: ONE MODEL, TWO POSES, TWO CAMERAS', cx, by, INK, 2);
fillRect(sheet, cx, by + 22, 96 * 3 * 3 + 20, 96 * 3 + 8, BG);
['A', 'B', 'C'].forEach((k, i) => blit(sheet, res[k].img, cx + 4 + i * 294, by + 26, 3));
// trim to content
const used = qy + 22 + Math.max(qual.H, 96 * 3 + 8) + gap;
const final = canvas(SW, used); blit(final, sheet, 0, 0, 1);
for (let k = 0; k < final.data.length; k += 4) final.data[k + 3] = 255;
writePNG(`${OUT}/trial1-lyra.png`, final);
for (const k of ['A', 'B', 'C']) console.log(k, `render ${res[k].ms} ms, render+post ${res[k].total} ms, ${res[k].steps} march steps, height ${res[k].height}, colours ${res[k].colours}`);
console.log('sheet', `${OUT}/trial1-lyra.png`, SW + 'x' + used);
