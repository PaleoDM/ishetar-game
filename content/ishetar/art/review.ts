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

function sourceImg(path: string, size: number): HTMLElement {
  const i = el('img', { src: `/__source-art/${path.split('/').map(encodeURIComponent).join('/')}`, alt: path, style: `width:${size}px;height:${size}px;object-fit:cover;border-radius:2px;display:block` });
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
  head.append(el('span', { style: `color:${COL.gray}` }, 'Hero front references (D-059, D-067): awaiting approval. No battle or map frames are derived yet.'));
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

/** The title screen as the menus builder will likely compose it: backdrop, logo near the top, mist drifting. */
function titleMock(mistShift = 0): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 224;
  const ctx = c.getContext('2d')!;
  const bg = pack.get(TitleKey.backdrop);
  const logo = pack.get(TitleKey.logo);
  const mist = pack.get(TitleKey.mist);
  if (bg) ctx.drawImage(bg, 0, 0);
  if (mist) for (const dx of [-256, 0, 256]) ctx.drawImage(mist, Math.round(dx + mistShift), 150);
  if (logo) ctx.drawImage(logo, Math.round((256 - logo.width) / 2), 18);
  return c;
}

function titleSection(): HTMLElement {
  const sec = el('section', { style: `background:${COL.panel2};border-radius:6px;padding:12px;margin:12px 0` });
  sec.append(el('div', { style: `color:${COL.gold};font-size:16px;margin-bottom:6px` }, 'Title art (D-080, D-081): title-logo, title-backdrop, title-mist, Miss Tibbets'));
  const row = el('div', { style: 'display:flex;gap:16px;flex-wrap:wrap;align-items:flex-end' });
  const live = view(titleMock(), scale, '#000');
  row.append(figure(live, `title mock ${scale}x: backdrop + logo + drifting mist`));
  const parts = el('div', { style: 'display:flex;flex-direction:column;gap:10px' });
  parts.append(figure(view(pack.get(TitleKey.logo), scale, '#000'), `title-logo ${scale}x`));
  parts.append(figure(view(pack.get(TitleKey.backdrop), 1, '#000'), 'title-backdrop 1x'));
  parts.append(figure(view(pack.get(TitleKey.mist), 1, '#000'), 'title-mist 1x (wraps)'));
  row.append(parts);
  sec.append(row);

  const t = el('div', { style: 'display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-top:12px' });
  t.append(figure(view(pack.get(PortraitKey.missTibbetsLarge), 4), 'face-miss-tibbets-lg 4x'));
  t.append(figure(view(pack.get(PortraitKey.missTibbetsLarge), 2), '2x'));
  t.append(figure(view(pack.get(PortraitKey.missTibbetsLarge), 1), '1x'));
  t.append(figure(view(pack.get(PortraitKey.missTibbets), 4), 'face-miss-tibbets 4x'));
  t.append(figure(view(pack.get(PortraitKey.missTibbets), 1), '1x'));
  t.append(figure(view(slice.get('face-sage-lg'), 4), 'slice sage (style anchor) 4x'));
  t.append(figure(sourceImg('Monster Portraits/Miss Tibbets.png', 128), 'her reference'));
  sec.append(t);
  // light motion: the mist drifts left, a pixel every 120 ms
  let shift = 0;
  const canvas = live.querySelector('canvas')!;
  window.clearInterval(mistTimer);
  mistTimer = window.setInterval(() => {
    shift = (shift - 1) % 256;
    canvas.getContext('2d')!.drawImage(titleMock(shift), 0, 0);
  }, 120);
  return sec;
}
let mistTimer = 0;

document.body.style.cssText = `margin:0;padding:16px;background:${COL.bg};color:${COL.white};font:13px/1.35 ui-monospace,Menlo,monospace`;
render();

declare global {
  interface Window {
    __artExport?: (s?: number) => Record<string, string>;
  }
}
window.__artExport = (s = 1) => {
  const out: Record<string, string> = {};
  for (const [k, c] of pack) out[k] = scaled(c, s).toDataURL('image/png');
  out['lineup'] = scaled(lineup(), s).toDataURL('image/png');
  out['title-mock'] = scaled(titleMock(), s).toDataURL('image/png');
  return out;
};
