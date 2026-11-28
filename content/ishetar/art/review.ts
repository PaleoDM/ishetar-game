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
import texts from '../text.json';
const CREDIT = texts['title.credit'];
import { generateArtPack } from './index';
import { TILE_SIZE } from '../../../src/art/keys';
import { HeroKey, MonsterKey, PortraitKey, TitleKey } from './keys';
import { NPC_IDS, NPC_WALKERS } from './npcs';
import { TIBBETS_VARIANTS } from './portraits';
import { HEROES } from './refs';
import catalogJson from './catalog.json';
import terrainJson from '../terrain.json';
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

/** The placeholder hero art (D-092): per hero the 8 map frames, 8 battle frames, face and portrait. */
function placeholderSection(): HTMLElement {
  const sec = el('section', { id: 'placeholders', style: `background:${COL.panel2};border-radius:6px;padding:12px;margin:12px 0` });
  sec.append(el('div', { style: `color:${COL.gold};font-size:16px` }, 'Placeholder hero art (D-092)'));
  sec.append(el('div', { style: `color:${COL.gray};margin:2px 0 8px` }, "Wren's slice art recoloured per hero, so the game can be built and played. Final art replaces it by id."));
  const npcRow = el('div', { style: 'display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap;margin:10px 0 18px' });
  for (const id of NPC_IDS) {
    npcRow.append(figure(view(pack.get(HeroKey.portrait(id)), 2), id));
    if (NPC_WALKERS.includes(id)) npcRow.append(figure(view(pack.get(MonsterKey.map(id)), 3), 'walker'));
  }
  sec.append(npcRow);
  for (const h of HEROES) {
    const row = el('div', { style: 'display:flex;gap:14px;align-items:flex-end;flex-wrap:wrap;margin:10px 0' });
    row.append(figure(view(pack.get(HeroKey.map(h.id)), 4), `${h.name} map x4`));
    row.append(figure(view(pack.get(HeroKey.battle(h.id)), 1), 'battle: 8 frames of 96x96, x1'));
    row.append(figure(view(pack.get(HeroKey.face(h.id)), 4), 'face'));
    row.append(figure(view(pack.get(HeroKey.portrait(h.id)), 3), 'portrait 48x64 x3'));
    sec.append(row);
  }
  return sec;
}


// ---------------------------------------------------------------------------------- maps (Q-14)

interface MapLike {
  id: string;
  name: string;
  kind?: string;
  rows: string[];
  entities?: { id: string; kind: string; art?: string; at: { x: number; y: number } }[];
  spots?: Record<string, { x: number; y: number }>;
  heroStarts?: { x: number; y: number }[];
  enemies?: { monster: string; x: number; y: number }[];
  waves?: { id: string; enemies: { monster: string; x: number; y: number }[] }[];
}
const mapFiles = import.meta.glob('../{maps,encounters}/*.json', { eager: true, import: 'default' }) as Record<string, MapLike>;
const CHAR_TILE: Record<string, number> = Object.fromEntries(
  (terrainJson as { char?: string; tile: string }[]).filter((t) => t.char).map((t) => [t.char as string, (catalogJson.tiles as Record<string, number>)[t.tile]]),
);
const monsterArt = new Map<string, string>([
  ['lemure', 'lemure'], ['imp', 'imp'], ['spined-devil', 'spined-devil'], ['death-dog', 'death-dog'], ['hellhound', 'hellhound'],
  ['divine-wisp', 'divine-wisp'], ['vessan', 'vessan'], ['ogre', 'ogre'],
]);

/** One map or encounter layout at 1x on a canvas: tiles, objects, markers, spots (magenta), hero starts (blue), enemies (the monster's map sprite). */
function drawMap(m: MapLike): HTMLCanvasElement {
  const T = TILE_SIZE;
  const tiles = pack.get('tileset');
  const c = document.createElement('canvas');
  c.width = m.rows[0].length * T;
  c.height = m.rows.length * T;
  const ctx = c.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;
  m.rows.forEach((row, y) => [...row].forEach((ch, x) => tiles && ctx.drawImage(tiles, (CHAR_TILE[ch] ?? 0) * T, 0, T, T, x * T, y * T, T, T)));
  const sprite = (key: string | undefined, x: number, y: number, w: number, h: number) => {
    const t = key ? pack.get(key) : undefined;
    if (t) ctx.drawImage(t, 0, 0, w, h, x * T, y * T + T - h, w, h);
  };
  for (const e of m.entities ?? []) {
    if (e.kind === 'object') {
      const o = (catalogJson.objects as Record<string, { key: string; width: number; height: number }>)[e.art ?? ''];
      if (o) sprite(o.key, e.at.x, e.at.y, o.width, o.height);
    } else sprite(e.art && `map-${e.art}`, e.at.x, e.at.y, T, T);
  }
  for (const e of [...(m.enemies ?? []), ...(m.waves ?? []).flatMap((w) => w.enemies)]) sprite(`map-${monsterArt.get(e.monster) ?? e.monster}`, e.x, e.y, T, T);
  const dot = (x: number, y: number, col: string) => {
    ctx.fillStyle = col;
    ctx.fillRect(x * T + T / 2 - 3, y * T + T / 2 - 3, 6, 6);
  };
  for (const p of Object.values(m.spots ?? {})) dot(p.x, p.y, '#f0f');
  for (const p of m.heroStarts ?? []) dot(p.x, p.y, '#4af');
  return c;
}

function mapsSection(): HTMLElement {
  const sec = el('section', { id: 'maps', style: `background:${COL.panel2};border-radius:6px;padding:12px;margin:12px 0` });
  sec.append(el('div', { style: `color:${COL.gold};font-size:16px` }, 'Chapter 1 maps (Q-14), on the tileset strip (variant 1, no edges)'));
  sec.append(el('div', { style: `color:${COL.gray};margin:2px 0 8px` }, 'Magenta squares are named spots, blue squares hero starts. Monsters and objects are the placeholder art.'));
  const row = el('div', { style: 'display:flex;gap:18px;align-items:flex-start;flex-wrap:wrap' });
  for (const m of Object.values(mapFiles).sort((a, b) => a.id.localeCompare(b.id))) {
    row.append(figure(view(drawMap(m), 2), `${m.name} (${m.id}) ${m.rows[0].length}x${m.rows.length}`));
  }
  sec.append(row);
  return sec;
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

  app.append(placeholderSection());
  app.append(mapsSection());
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
  const bg = pack.get(TitleKey.maple);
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
  parts.append(figure(view(pack.get(TitleKey.maple), 1, '#000'), 'maple-backdrop 1x'));
  parts.append(figure(view(pack.get(TitleKey.leaves), 1, '#000'), 'maple-leaves 1x (wraps)'));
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
  if (id === 'r3-tibbets') {
    c.width = 1136;
    c.height = 1000;
    ctx.fillStyle = COL.bg;
    ctx.fillRect(0, 0, c.width, c.height);
    label('ROUND 3 - MISS TIBBETS: three-quarter, side-lit', 16, 12, 34, COL.white);
    const sf2 = pack.get(PortraitKey.missTibbetsBust)!;
    const real = pack.get(TIBBETS_VARIANTS[0].key)!;
    const BLUE = '#2038a0';
    label('A: realism', 16, 64, 34);
    label('B: SF2 style', 296, 64, 34);
    label('REFERENCE', 576, 70, 26, COL.gray);
    label('ROUND 2 A', 856, 70, 26, COL.gray);
    crisp(real, 16, 112, 4, 0, 0, 64, 96, BLUE);
    crisp(sf2, 296, 112, 4, 0, 0, 64, 96, BLUE);
    if (imgs.ref) {
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(imgs.ref, 576, 112, 271, 384);
      ctx.imageSmoothingEnabled = false;
    }
    if (imgs.r2) tile(imgs.r2, 856, 112, 256, 384);
    label('the face at 8x', 16, 516, 26, COL.white);
    crisp(real, 16, 556, 8, 14, 18, 32, 34, BLUE);
    crisp(sf2, 296, 556, 8, 14, 18, 32, 34, BLUE);
    label('1x', 576, 516, 26, COL.white);
    tile(real, 576, 556, 64, 96, 0, 0, 64, 96, BLUE);
    tile(sf2, 656, 556, 64, 96, 0, 0, 64, 96, BLUE);
    label('2x', 760, 516, 26, COL.white);
    crisp(sf2, 760, 556, 2, 0, 0, 64, 96, BLUE);
    label('A: five-tone skin, forehead lines and crow\'s feet as', 16, 840, 22, COL.gray);
    label('   shadow clusters, a closed knowing grin       (6.5/10)', 16, 868, 22, COL.gray);
    label('B: the same light and shapes, a clean forehead, the', 16, 900, 22, COL.gray);
    label('   grin open on a glimpse of teeth              (7/10)', 16, 928, 22, COL.gray);
    label('Both: turned toward the save cards, key light upper left, short neck.', 16, 960, 22, COL.gray);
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
