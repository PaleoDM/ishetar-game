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
function titleMock(v: 'a' | 'b', t = 0, frame = 0, text = true): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 224;
  const ctx = c.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;
  const bg = pack.get(v === 'a' ? TitleKey.backdropA : TitleKey.backdropB);
  const shimmer = pack.get(v === 'a' ? TitleKey.shimmerA : TitleKey.shimmerB);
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
  sec.append(el('div', { style: `color:${COL.gold};font-size:16px;margin-bottom:6px` }, 'Title art, round 1 (D-085): the maple tree, A and B, with title-logo, the falling leaves and the water shimmer'));
  const row = el('div', { style: 'display:flex;gap:16px;flex-wrap:wrap;align-items:flex-end' });
  const lives: HTMLCanvasElement[] = [];
  for (const v of ['a', 'b'] as const) {
    const live = view(titleMock(v), scale, '#000');
    lives.push(live.querySelector('canvas')!);
    row.append(figure(live, `${v.toUpperCase()}: title mock ${scale}x (PRESS START and the credit in a stand-in font)`));
  }
  sec.append(row);
  const parts = el('div', { style: 'display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-top:12px' });
  parts.append(figure(view(pack.get(TitleKey.backdropA), 1, '#000'), 'title-backdrop-a 1x'));
  parts.append(figure(view(pack.get(TitleKey.backdropB), 1, '#000'), 'title-backdrop-b 1x'));
  parts.append(figure(view(pack.get(TitleKey.leaves), 1, '#000'), 'title-leaves 1x (wraps)'));
  parts.append(figure(view(pack.get(TitleKey.logo), 2, '#000'), 'title-logo 2x'));
  parts.append(figure(sourceImg('Maps/Maple Tree.png', 224), 'the reference (AI-made)'));
  sec.append(parts);

  const t = el('div', { style: 'display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-top:12px' });
  t.append(figure(view(pack.get(PortraitKey.missTibbetsLarge), 4), 'face-miss-tibbets-lg 4x (to be replaced by a bust, D-085)'));
  t.append(figure(view(pack.get(PortraitKey.missTibbets), 4), 'face-miss-tibbets 4x'));
  t.append(figure(sourceImg('Monster Portraits/Miss Tibbets.png', 128), 'her reference'));
  sec.append(t);
  // light motion: the leaves fall a pixel every 80 ms, the water shimmer swaps every 400 ms
  let tick = 0;
  window.clearInterval(motionTimer);
  motionTimer = window.setInterval(() => {
    tick++;
    lives.forEach((cv, i) => cv.getContext('2d')!.drawImage(titleMock(i ? 'b' : 'a', tick, Math.floor(tick / 5) % 2), 0, 0));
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
  const smooth = (im: HTMLImageElement, x: number, y: number, w: number, h: number) => {
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(im, x, y, w, h);
    ctx.imageSmoothingEnabled = false;
  };
  if (id === 'r1-lyra') {
    c.width = 1136;
    c.height = 1000;
    ctx.fillStyle = COL.bg;
    ctx.fillRect(0, 0, c.width, c.height);
    label('ROUND 1 - LYRA: braids removed', 16, 12, 34, COL.white);
    const a = pack.get('ref-lyra')!;
    const b = pack.get('ref-lyra-b')!;
    const ae = pack.get('ref-lyra-early')!;
    const be = pack.get('ref-lyra-b-early')!;
    const X = [16, 296, 576, 856];
    label('A', X[0], 64, 40);
    label('B', X[1], 64, 40);
    label('PORTRAIT', X[2], 70, 26, COL.gray);
    label('OLD SPRITE', X[3], 70, 26, COL.gray);
    tile(a, X[0], 112, 256, 256, 0, 0, 64, 64);
    tile(b, X[1], 112, 256, 256, 0, 0, 64, 64);
    if (imgs.portrait) smooth(imgs.portrait, X[2], 112, 256, 256);
    if (imgs.sprite) {
      ctx.fillStyle = COL.panel;
      ctx.fillRect(X[3], 112, 256, 256);
      ctx.drawImage(imgs.sprite, 112, 56, 300, 330, X[3] + 8, 112, 233, 256);
    }
    label('A, early', X[0], 390, 22);
    label('B, early', X[1], 390, 22);
    tile(ae, X[0], 424, 256, 256, 0, 0, 64, 64);
    tile(be, X[1], 424, 256, 256, 0, 0, 64, 64);
    if (imgs.before) {
      label('BEFORE (braids), 4x', X[2], 390, 22, COL.gray);
      tile(imgs.before, X[2], 424, 256, 256);
    }
    label('1x, as in the game', 16, 706, 26, COL.white);
    [a, b, ae, be].forEach((im, i) => {
      tile(im, 16 + i * 88, 744, 64, 64);
      label(['A', 'B', 'A e', 'B e'][i], 16 + i * 88, 812, 20, COL.gray);
    });
    label('2x', 380, 706, 26, COL.white);
    [a, b].forEach((im, i) => tile(im, 380 + i * 144, 744, 128, 128, 0, 0, 64, 64));
    label('A: jaw-length bob, curls under above the pauldrons', 16, 900, 22, COL.gray);
    label('B: long hair falls behind the shoulders, as the old sprite', 16, 932, 22, COL.gray);
    label('   (beside her right arm, and past the haft on her left)', 16, 960, 22, COL.gray);
  } else if (id === 'r1-maple') {
    c.width = 1088;
    c.height = 1596;
    ctx.fillStyle = COL.bg;
    ctx.fillRect(0, 0, c.width, c.height);
    label('ROUND 1 - THE MAPLE TITLE', 16, 12, 34, COL.white);
    const X = [16, 560];
    label('A: under the maple', X[0], 64, 30);
    label('B: across the pond', X[1], 64, 30);
    tile(titleMock('a', 40, 0), X[0], 108, 512, 448, 0, 0, 256, 224);
    tile(titleMock('b', 40, 0), X[1], 108, 512, 448, 0, 0, 256, 224);
    label('title mock, 2x (stand-in text)', X[0], 562, 20, COL.gray);
    label('4x detail', X[0], 596, 26, COL.white);
    const ba = pack.get(TitleKey.backdropA)!;
    const bb = pack.get(TitleKey.backdropB)!;
    tile(ba, X[0], 636, 512, 448, 64, 80, 128, 112);
    tile(bb, X[1], 636, 512, 448, 20, 80, 128, 112);
    label('1x, as on the phone (native)', 16, 1104, 26, COL.white);
    tile(ba, X[0], 1144, 256, 224);
    tile(bb, X[0] + 272, 1144, 256, 224);
    label('A', X[0], 1374, 22, COL.gray);
    label('B', X[0] + 272, 1374, 22, COL.gray);
    if (imgs.ref) {
      label('REFERENCE (AI map)', X[1], 1104, 26, COL.gray);
      smooth(imgs.ref, X[1], 1144, 512, 341);
    }
    label('Motion: falling leaves (they wrap) and a two-frame water shimmer.', 16, 1500, 22, COL.gray);
    label('Both: logo on dark canopy shade, PRESS START over open water,', 16, 1530, 22, COL.gray);
    label('the credit on the dark near bank.', 16, 1560, 22, COL.gray);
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
  out['title-mock-a'] = scaled(titleMock('a', 40), s).toDataURL('image/png');
  out['title-mock-b'] = scaled(titleMock('b', 40), s).toDataURL('image/png');
  return out;
};
window.__roundSheet = roundSheet;
