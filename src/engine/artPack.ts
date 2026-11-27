/**
 * The art-pack loader: a campaign's art designs live in content/<pack>/art/index.ts (D-005's third
 * layer, D-059), which exports `generateArtPack(scene)`. Like the content loader, this is chosen by
 * id at run time; nothing in src/ imports a pack directly.
 */
import type Phaser from 'phaser';

type PackModule = { generateArtPack: (scene: Phaser.Scene) => void };
const packs = import.meta.glob<PackModule>('/content/*/art/index.ts');

export async function loadArtPack(packId: string): Promise<PackModule['generateArtPack'] | null> {
  const load = packs[`/content/${packId}/art/index.ts`];
  if (!load) return null;
  const mod = await load();
  return mod.generateArtPack;
}
