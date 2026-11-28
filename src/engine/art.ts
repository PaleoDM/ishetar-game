/**
 * ART IDS -> TEXTURE KEYS, through the art pack's catalog (content/<pack>/art/catalog.json).
 * Content names art by id; only this module knows texture keys. docs/architecture.md §5.3.
 */
import { campaign, getCondition, terrainOf, type ArtCatalog } from '../campaign';
import { heroArtId } from './session';

let active: ArtCatalog | null = null;

export function setArtCatalog(c: ArtCatalog): void {
  active = c;
}

export function artCatalog(): ArtCatalog {
  if (!active) throw new Error('no art catalog loaded');
  return active;
}

export interface CharacterArt {
  map?: string;
  battle?: string;
  face?: string;
  portrait?: string;
  /** `true`: every sprite is a stand-in; a list: just those parts (D-092). See `placeholderParts`. */
  placeholder?: boolean | ('map' | 'battle' | 'face' | 'portrait')[];
  body: { x: number; y: number; top: number };
}

export function characterArt(artId: string): CharacterArt {
  const c = artCatalog().characters[artId];
  if (!c) throw new Error(`unknown character art "${artId}"`);
  return c;
}

/** The stand-in parts of a character's art: the sprites it has that are still placeholders (`placeholder: true` = all of them). */
export function placeholderParts(c: CharacterArt): ('map' | 'battle' | 'face' | 'portrait')[] {
  const has = (['map', 'battle', 'face', 'portrait'] as const).filter((p) => !!c[p]);
  if (!c.placeholder) return [];
  return c.placeholder === true ? has : has.filter((p) => (c.placeholder as string[]).includes(p));
}

const needKey = (key: string | undefined, what: string, id: string): string => {
  if (!key) throw new Error(`character art "${id}" has no ${what} sprite`);
  return key;
};
export const mapKey = (artId: string): string => needKey(characterArt(artId).map, 'map', artId);
export const battleKey = (artId: string): string => needKey(characterArt(artId).battle, 'battle', artId);
export const faceKey = (artId: string): string => needKey(characterArt(artId).face, 'face', artId);
/** Large dialogue portrait, or undefined if the art has none. */
export const portraitKey = (artId: string): string | undefined => artCatalog().characters[artId]?.portrait;

/** Art id of a hero or monster. */
export function unitArt(kind: 'hero' | 'monster', defId: string): string {
  const c = campaign();
  return kind === 'hero' ? heroArtId(defId) : c.monsters[defId].art;
}

export const tilesetKey = (): string => artCatalog().tilesetKey;

/** Tileset strip index of a tile art id. */
export function tileIndex(tileId: string): number {
  const i = artCatalog().tiles[tileId];
  if (i === undefined) throw new Error(`unknown tile art "${tileId}"`);
  return i;
}

/** Tileset index for a terrain id (its first animation frame if it animates). */
export const terrainTileIndex = (terrainId: string): number => tileIndex(terrainOf(terrainId).tile);

/** Animation frames (tileset indices) for a terrain id, or null if it doesn't animate. */
export function terrainFrames(terrainId: string): number[] | null {
  const a = terrainOf(terrainId).animate;
  return a ? a.map(tileIndex) : null;
}

/** 8x8 icon texture key for a condition id ('' if the catalog has none: the panel draws a letter). */
export function conditionIconKey(conditionId: string): string {
  const def = campaign().conditions[conditionId];
  if (!def) return '';
  return artCatalog().icons[def.icon] ?? '';
}

export function objectArt(artId: string): { key: string; width: number; height: number } {
  const o = artCatalog().objects[artId];
  if (!o) throw new Error(`unknown object art "${artId}"`);
  return o;
}

export function backdropArt(artId: string): { key: string; ground: string } {
  const b = artCatalog().backdrops[artId];
  if (!b) throw new Error(`unknown backdrop art "${artId}"`);
  return b;
}

/** Fx texture for an fx art id, or null for 'none' / unknown. */
export function fxArt(fxId: string): { key: string; size: number } | null {
  return artCatalog().fx[fxId] ?? null;
}

export const overlayKey = (overlayId: string): string | undefined => artCatalog().overlays[overlayId];

/** A full-screen illustration texture: an illustration id, or a backdrop id until the art exists. */
export function illustrationKey(artId: string): string {
  const c = artCatalog();
  return c.illustrations[artId] ?? c.backdrops[artId]?.key ?? artId;
}

/** The motion layers an illustration with `motion: drift` draws over its picture (falling leaves, water shimmer), if the pack has them. */
export const illustrationLayers = (artId: string): { leaves?: string; shimmer?: string } => artCatalog().illustrationLayers?.[artId] ?? {};

/** Condition display name in caps for the cutaway ("SLOWED"). */
export const conditionLabel = (id: string): string => getCondition(id).name.toUpperCase();

/** Every texture key the catalog names (for the boot check against the generated textures). */
export function catalogKeys(c: ArtCatalog = artCatalog()): string[] {
  const keys = new Set<string>([c.tilesetKey]);
  for (const ch of Object.values(c.characters)) for (const k of [ch.map, ch.battle, ch.face, ch.portrait]) if (k) keys.add(k);
  for (const o of Object.values(c.objects)) keys.add(o.key);
  for (const b of Object.values(c.backdrops)) {
    keys.add(b.key);
    keys.add(b.ground);
  }
  for (const f of Object.values(c.fx)) keys.add(f.key);
  for (const k of [...Object.values(c.icons), ...Object.values(c.overlays), ...Object.values(c.illustrations)]) keys.add(k);
  for (const l of Object.values(c.illustrationLayers ?? {})) for (const k of [l.leaves, l.shimmer]) if (k) keys.add(k);
  return [...keys];
}

/** Catalog keys with no generated texture. Empty = the art pack and its catalog agree. */
export const missingTextures = (exists: (key: string) => boolean, c: ArtCatalog = artCatalog()): string[] =>
  catalogKeys(c).filter((k) => !exists(k));
