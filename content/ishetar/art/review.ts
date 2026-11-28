/**
 * THE ART REVIEW PAGE (dev only): http://localhost:5174/gallery.html
 *
 * Shows the Ishetar pack's hero front references at 2x beside the players' portraits they come from
 * (D-059, D-067), laid out like the slice gallery's reference page (dark panels, references at 2x
 * with a 1x copy), followed by the title art (D-081). It runs the pack's real generator against a
 * stand-in texture manager, so what it shows is exactly the pixels the game registers.
 * window.__artExport(scale) returns every texture as a PNG data URL (for headless renders).
 */
import type Phaser from 'phaser';
import { generatePortraits as slicePortraits } from '../../slice/art/portraits';
import { generateRefs as sliceRefs } from '../../slice/art/refs';
import { CREDIT } from '../../../src/engine/scenes/menuText';
import { generateArtPack } from './index';
import { PortraitKey, TitleKey } from './keys';
import { TIBBETS_VARIANTS } from './portraits';
import { HEROES } from './refs';
import type { HeroRef } from './refs/common';

type Textures = Map<string, HTMLCanvasElement>;

/** Run a generator against a stand-in for Phaser's texture manager and keep the canvases. */
function capture(gen: (scene: Phaser.Scene) => void): Textures {
  const out: Textures = new Map();
  const scene = {
    textures: {
      exists: (k: string) => out.has(k),
      remove: (k: string) => out.delete(k),
      addCanvas: (k: string, c: HTMLCanvasElement) => {
        out.set(k, c);
        return { add: () => undefined };
      },
    },
  } as unknown as Phaser.Scene;
  gen(scene);
  return out;
}

const pack = capture(generateArtPack);
const slice = capture((s) => {
  sliceRefs(s);
  slicePortraits(s);
});

const COL = { bg: '#2a2840', panel: '#34324c', panel2: '#2e2c46', gold: '#f8d860', gray: '#9a98b0', white: '#f8f8f8', dim: '#5a5870' };
let scale = Math.max(1, Math.min(6, Number(new URLSearchParams(location.search).get('scale')) || 2));

function scaled(src: HTMLCanvasElement, s: number, w = src.width, h = src.height): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = w * s;
  c.height = h * s;
  const ctx = c.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(src, 0, 0, w, h, 0, 0, w * s, h * s);
  return c;
}

/** A pixel-crisp view of a texture: drawn at 1x, sized by CSS (whole multiples only). */
function view(src: HTMLCanvasElement | undefined, s: number, bg = COL.panel, w?: number, h?: number): HTMLElement {
  const box = el('div', { style: `background:${bg};display:inline-block;line-height:0;padding:0` });
  if (!src) {
    box.append(el('div', { style: `width:${64 * s}px;height:${64 * s}px;color:${COL.dim};font-size:11px;line-height:${64 * s}px;text-align:center` }, 'missing'));
    return box;
  }
  const c = scaled(src, 1, w ?? src.width, h ?? src.height);
  c.style.width = `${c.width * s}px`;
  c.style.height = `${c.height * s}px`;
  c.style.imageRendering = 'pixelated';
  box.append(c);
  return box;
}

function el(tag: string, attrs: Record<string, string> = {}, text?: string): HTMLElement {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

/** A reference from the archive. The dev server serves the portraits; anything it won't serve
 * (the original sprites, the maps) shows a note instead; the round sheets carry those. */
function sourceImg(path: string, size: number): HTMLElement {
  const i = el('img', { src: `/__source-art/${path.split('/').map(encodeURIComponent).join('/')}`, alt: path, style: `width:${size}px;height:${size}px;object-fit:cover;border-radius:2px;display:block;image-rendering:pixelated` });
  i.addEventListener('error', () => i.replaceWith(el('div', { style: `width:${size}px;height:${size}px;color:${COL.dim};font-size:11px;display:flex;align-items:center;justify-content:center;text-align:center;background:${COL.panel}` }, 'not served by the dev server: see .snaps/art/rounds/')));
  return i;
}

function caption(text: string, color = COL.gray): HTMLElement {
  return el('div', { style: `color:${color};font-size:11px;margin-top:4px;text-align:center` }, text);
}

function figure(node: HTMLElement, label: string): HTMLElement {
  const f = el('div', { style: 'display:flex;flex-direction:column;align-items:center' });
  f.append(node, caption(label));
  return f;
}

function notesList(title: string, items: readonly string[]): HTMLElement {
  const d = el('div', { style: 'margin-top:6px' });
  d.append(el('div', { style: `color:${COL.gold};font-size:12px` }, title));
  const ul = el('ul', { style: 'margin:2px 0 0 18px;padding:0' });
  for (const i of items) ul.append(el('li', { style: 'margin:1px 0' }, i));
  if (!items.length) ul.append(el('li', { style: `color:${COL.dim}` }, 'none'));
  d.append(ul);
  return d;
}

function heroCard(h: HeroRef): HTMLElement {
  const card = el('section', { style: `background:${COL.panel2};border-radius:6px;padding:12px;margin:12px 0;display:flex;gap:16px;flex-wrap:wrap` });
  const art = el('div', { style: 'display:flex;gap:12px;align-items:flex-end;flex-wrap:wrap' });
  art.append(figure(view(pack.get(h.key), scale), `${h.name} (front) ${scale}x`));
  art.append(figure(view(pack.get(h.key), 1), '1x'));
  for (const v of h.variants) art.append(figure(view(pack.get(`${h.key}-${v.id}`), scale), v.label));
  art.append(figure(sourceImg(h.source, 64 * scale), "player's portrait"));
  if (h.sprite) art.append(figure(sourceImg(h.sprite, 64 * scale), 'original game sprite'));
  const text = el('div', { style: 'flex:1 1 320px;min-width:280px;font-size:13px;line-height:1.4' });
  text.append(el('div', { style: `color:${COL.gold};font-size:16px` }, `${h.name}: ${h.title}`));
  text.append(el('div', { style: `color:${COL.gray};margin-top:2px` }, h.role));
  text.append(notesList('Kept', h.notes.kept), notesList('Simplified', h.notes.simplified), notesList('Dropped or deferred', h.notes.dropped));
  card.append(art, text);
  return card;
}

/** All references side by side on one floor, with the approved Wren for scale. */
function lineup(): HTMLCanvasElement {
  const refs = [...HEROES.map((h) => pack.get(h.key)), slice.get('ref-hero')];
  const c = document.createElement('canvas');
  c.width = 64 * refs.length;
  c.height = 64;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = COL.panel;
  ctx.fillRect(0, 0, c.width, c.height);
  ctx.fillStyle = '#3c3a58';
  ctx.fillRect(0, 60, c.width, 4);
  refs.forEach((r, i) => r && ctx.drawImage(r, i * 64, 0));
  return c;
}

function render(): void {
  const app = document.getElementById('app')!;
  app.replaceChildren();
  const head = el('header', { style: 'display:flex;align-items:baseline;gap:12px;flex-wrap:wrap' });
  head.append(el('h1', { style: `color:${COL.gold};font-size:20px;margin:0` }, 'Ishetar art review'));
  head.append(el('span', { style: `color:${COL.gray}` }, 'Round 1 (D-085): Lyra A and B, the maple title A and B. Hero front references (D-059, D-067) await approval; no battle or map frames are derived yet.'));
  const pick = el('span', { style: 'margin-left:auto' });
  for (const s of [1, 2, 3, 4]) {
    const b = el('button', { style: `margin-left:4px;background:${s === scale ? COL.gold : COL.panel};color:${s === scale ? COL.bg : COL.white};border:0;border-radius:3px;padding:2px 8px;cursor:pointer` }, `${s}x`);
    b.onclick = () => {
      scale = s;
      render();
    };
    pick.append(b);
  }
  head.append(pick);
  app.append(head);

  const line = el('section', { style: `background:${COL.panel2};border-radius:6px;padding:12px;margin:12px 0` });
  line.append(el('div', { style: `color:${COL.gold};margin-bottom:6px` }, `Lineup at ${scale}x: ${HEROES.map((h) => h.name).join(', ')}, and the slice's approved Wren for scale`));
  line.append(view(lineup(), scale));
  app.append(line);

  for (const h of HEROES) app.append(heroCard(h));
  app.append(titleSection());
}

/**
 * The title screen as TitleScene composes it: the backdrop full screen, the logo centred on y 68,
 * PRESS START on y 164 and the credit on y 206 (drawn here in a stand-in font), plus the light
 * motion: the water shimmer's frame and the falling leaves, shifted down and left by `t` pixels.
 */
function titleMock(t = 0, frame = 0, text = true): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 224;
  const ctx = c.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;
  const bg = pack.get(TitleKey.backdrop);
  const shimmer = pack.get(TitleKey.shimmer);
  const leaves = pack.get(TitleKey.leaves);
  const logo = pack.get(TitleKey.logo);
  if (bg) ctx.drawImage(bg, 0, 0);
  if (shimmer) ctx.drawImage(shimmer, frame * 256, 0, 256, 224, 0, 0, 256, 224);
  if (leaves) {
    const dx = -(t % 256);
    const dy = t % 224;
    for (const ox of [0, 256]) for (const oy of [-224, 0]) ctx.drawImage(leaves, Math.round(dx + ox), Math.round(dy + oy));
  }
  if (logo) ctx.drawImage(logo, Math.round((256 - logo.width) / 2), Math.round(68 - logo.height / 2));
  if (text) {
    ctx.font = '8px monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (const [str, y, col] of [['PRESS START', 164, '#f8f8f8'], [CREDIT, 206, '#9a98b0']] as const) {
      ctx.fillStyle = '#101018';
      ctx.fillText(str, 129, y + 1);
      ctx.fillStyle = col;
      ctx.fillText(str, 128, y);
    }
  }
  return c;
}

function titleSection(): HTMLElement {
  const sec = el('section', { style: `background:${COL.panel2};border-radius:6px;padding:12px;margin:12px 0` });
  sec.append(el('div', { style: `color:${COL.gold};font-size:16px;margin-bottom:6px` }, 'Title art (D-085): the maple tree, "under the maple" (approved, round 1), with title-logo, the falling leaves and the water shimmer'));
  const row = el('div', { style: 'display:flex;gap:16px;flex-wrap:wrap;align-items:flex-end' });
  const live = view(titleMock(), scale, '#000');
  row.append(figure(live, `title mock ${scale}x (PRESS START and the credit in a stand-in font; TitleScene wiring is Q-11)`));
  const parts = el('div', { style: 'display:flex;flex-direction:column;gap:10px' });
  parts.append(figure(view(pack.get(TitleKey.backdrop), 1, '#000'), 'title-backdrop 1x'));
  parts.append(figure(view(pack.get(TitleKey.leaves), 1, '#000'), 'title-leaves 1x (wraps)'));
  parts.append(figure(sourceImg('Maps/Maple Tree.png', 224), 'the reference (AI-made)'));
  row.append(parts);
  sec.append(row);
  const t = el('div', { style: 'display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-top:12px' });
  t.append(figure(view(pack.get(PortraitKey.missTibbetsBust), scale), `bust-miss-tibbets ${scale}x`));
  t.append(figure(view(pack.get(PortraitKey.missTibbetsBust), 1), '1x'));
  for (const v of TIBBETS_VARIANTS) t.append(figure(view(pack.get(v.key), scale), v.label));
  t.append(figure(sourceImg('Monster Portraits/Miss Tibbets.png', 96 * scale), 'her reference'));
  sec.append(t);
  // light motion: the leaves fall a pixel every 80 ms, the water shimmer swaps every 400 ms
  let tick = 0;
  const cv = live.querySelector('canvas')!;
  window.clearInterval(motionTimer);
  motionTimer = window.setInterval(() => {
    tick++;
    cv.getContext('2d')!.drawImage(titleMock(tick, Math.floor(tick / 5) % 2), 0, 0);
  }, 80);
  return sec;
}
let motionTimer = 0;

// ---------------------------------------------------------------------------------- round sheets

/**
 * The round's review sheets (D-085), one per subject, sized for a phone (under 1600 px tall, big
 * labels): the versions side by side at 4x and 1x beside the sources. `src` holds data URLs the
 * snapshot script reads from the archive (the portrait, the original sprite, the map reference).
 */
async function roundSheet(id: string, src: Record<string, string>): Promise<string> {
  const loadImg = (u: string) => new Promise<HTMLImageElement>((res, rej) => {
    const i = new Image();
    i.onload = () => res(i);
    i.onerror = rej;
    i.src = u;
  });
  const imgs: Record<string, HTMLImageElement> = {};
  for (const [k, u] of Object.entries(src)) imgs[k] = await loadImg(u);
  const c = document.createElement('canvas');
  const ctx = c.getContext('2d')!;
  const label = (t: string, x: number, y: number, size = 30, col = COL.gold) => {
    ctx.font = `bold ${size}px ui-monospace, Menlo, monospace`;
    ctx.fillStyle = col;
    ctx.textBaseline = 'top';
    ctx.fillText(t, x, y);
  };
  const tile = (im: CanvasImageSource, x: number, y: number, w: number, h: number, sx = 0, sy = 0, sw = w, sh = h, bg = COL.panel) => {
    ctx.fillStyle = bg;
    ctx.fillRect(x, y, w, h);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(im, sx, sy, sw, sh, x, y, w, h);
  };
  const crisp = (im: CanvasImageSource, x: number, y: number, s: number, sx: number, sy: number, sw: number, sh: number, bg = COL.panel) => tile(im, x, y, sw * s, sh * s, sx, sy, sw, sh, bg);
  if (id === 'r2-lyra') {
    c.width = 1136;
    c.height = 1240;
    ctx.fillStyle = COL.bg;
    ctx.fillRect(0, 0, c.width, c.height);
    label('ROUND 2 - LYRA: the face, slimmer pauldrons', 16, 12, 34, COL.white);
    const f1 = pack.get('ref-lyra-face-1')!;
    const f2 = pack.get('ref-lyra')!;
    const f3 = pack.get('ref-lyra-face-3')!;
    const e2 = pack.get('ref-lyra-early')!;
    const X = [16, 296, 576, 856];
    label('FACE 1', X[0], 64, 34);
    label('FACE 2 *', X[1], 64, 34);
    label('FACE 3', X[2], 64, 34);
    label('ROUND 1 A', X[3], 70, 26, COL.gray);
    [f1, f2, f3].forEach((im, i) => crisp(im, X[i], 108, 4, 0, 0, 64, 64));
    if (imgs.r1) tile(imgs.r1, X[3], 108, 256, 256);
    label('the head at 8x', 16, 384, 26, COL.white);
    [f1, f2, f3].forEach((im, i) => crisp(im, X[i], 424, 8, 16, 6, 32, 32));
    label('OLD SPRITE', X[3], 384, 26, COL.gray);
    if (imgs.sprite) {
      ctx.fillStyle = COL.panel;
      ctx.fillRect(X[3], 424, 256, 256);
      ctx.drawImage(imgs.sprite, 196, 84, 176, 176, X[3], 424, 256, 256);
    }
    label('face 2, early', X[0], 704, 22);
    crisp(e2, X[0], 738, 4, 0, 0, 64, 64);
    label('old sprite, whole', X[1], 704, 22, COL.gray);
    if (imgs.sprite) {
      ctx.fillStyle = COL.panel;
      ctx.fillRect(X[1], 738, 256, 256);
      ctx.drawImage(imgs.sprite, 112, 56, 300, 330, X[1] + 12, 738, 233, 256);
    }
    label('1x, as in the game', X[2], 704, 22, COL.white);
    [f1, f2, f3, e2].forEach((im, i) => {
      tile(im, X[2] + i * 72, 738, 64, 64);
      label(['1', '2', '3', '2e'][i], X[2] + i * 72, 806, 20, COL.gray);
    });
    label('2x', X[2], 846, 22, COL.white);
    [f1, f2, f3].forEach((im, i) => crisp(im, X[2] + i * 136, 878, 2, 0, 0, 64, 64));
    label('* recommended. Hair A, and everything but the face and', 16, 1024, 22, COL.gray);
    label('  pauldrons, is round 1 pixel for pixel.', 16, 1052, 22, COL.gray);
    label('1 light touch: tall eyes, lit-side catchlight, jaw shade  (7/10)', 16, 1092, 22, COL.gray);
    label('2 + outer lashes, rosy freckles, a small smile          (7.5/10)', 16, 1120, 22, COL.gray);
    label('3 toward the old sprite: higher fringe, bigger brighter', 16, 1148, 22, COL.gray);
    label('  face, eyes set wide                                    (6.5/10)', 16, 1176, 22, COL.gray);
  } else if (id === 'r2-tibbets') {
    c.width = 1136;
    c.height = 1040;
    ctx.fillStyle = COL.bg;
    ctx.fillRect(0, 0, c.width, c.height);
    label('ROUND 2 - MISS TIBBETS: the bust (64x96)', 16, 12, 34, COL.white);
    const a = pack.get(PortraitKey.missTibbetsBust)!;
    const b = pack.get(TIBBETS_VARIANTS[0].key)!;
    label('A', 16, 64, 40);
    label('B (stars)', 296, 64, 34);
    label('REFERENCE', 576, 70, 26, COL.gray);
    crisp(a, 16, 112, 4, 0, 0, 64, 96);
    crisp(b, 296, 112, 4, 0, 0, 64, 96);
    if (imgs.ref) {
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(imgs.ref, 576, 112, 271, 384);
      ctx.imageSmoothingEnabled = false;
    }
    label('1x', 880, 70, 26, COL.white);
    tile(a, 880, 112, 64, 96);
    tile(b, 960, 112, 64, 96);
    label('2x', 880, 230, 26, COL.white);
    crisp(a, 880, 268, 2, 0, 0, 64, 96);
    label('in the save screen\'s left column (mock, 2x)', 16, 520, 26, COL.white);
    for (const [i, im] of [a, b].entries()) {
      const x = 16 + i * 280;
      ctx.fillStyle = '#f8f8f8';
      ctx.fillRect(x, 560, 152, 216);
      ctx.fillStyle = '#2038a0';
      ctx.fillRect(x + 4, 564, 144, 208);
      crisp(im, x + 12, 572, 2, 0, 0, 64, 96, '#2038a0');
    }
    label('A: on the window\'s blue, like the other portraits   (6/10)', 16, 800, 22, COL.gray);
    label('B: the same bust over her starry night               (6/10)', 16, 828, 22, COL.gray);
    label('Kept: topknot and blue tie, the long up-swept ears, pale', 16, 868, 22, COL.gray);
    label('blue eyes under straight brows, the lined face, the smile,', 16, 896, 22, COL.gray);
    label('loose strands, violet wrap robe with pale lapels, red pin.', 16, 924, 22, COL.gray);
    label('64 wide, not 80: the save column fits 64 at 1x (Q-11).', 16, 964, 22, COL.gray);
  }
  return c.toDataURL('image/png');
}

document.body.style.cssText = `margin:0;padding:16px;background:${COL.bg};color:${COL.white};font:13px/1.35 ui-monospace,Menlo,monospace`;
render();

declare global {
  interface Window {
    __artExport?: (s?: number) => Record<string, string>;
    __roundSheet?: (id: string, src: Record<string, string>) => Promise<string>;
  }
}
window.__artExport = (s = 1) => {
  const out: Record<string, string> = {};
  for (const [k, c] of pack) out[k] = scaled(c, s).toDataURL('image/png');
  out['lineup'] = scaled(lineup(), s).toDataURL('image/png');
  out['title-mock'] = scaled(titleMock(40), s).toDataURL('image/png');
  return out;
};
window.__roundSheet = roundSheet;
