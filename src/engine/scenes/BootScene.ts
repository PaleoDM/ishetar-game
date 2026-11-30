/**
 * BOOT: generates the engine's textures and the campaign's art pack, checks the art catalog
 * against what was generated (a mismatch is an error on screen, never a silent fallback), then
 * routes to the first scene (URL shortcuts, docs/architecture.md §6.5).
 */
import Phaser from 'phaser';
import { NATIVE_WIDTH } from '../../config';
import { generateEngineTextures } from '../../art';
import { CUT_SHADOW_KEY } from '../../art/backdrops';
import { FX_AURA_KEY } from '../../art/fx';
import { missingTextures } from '../art';
import type { CheckpointStart } from '../devCheckpoints';
import type { Route } from '../routes';
import type { FieldData } from './FieldScene';
import { SceneKey } from './keys';

export interface BootData {
  route: Route;
  generatePack: ((scene: Phaser.Scene) => void) | null;
  /** True when a save was loaded (so the field doesn't run newGame events). */
  loaded: boolean;
  /** Dev only (`?debug=1&at=<id>`): the checkpoint to open straight into; its session is already in place. */
  checkpoint?: CheckpointStart | null;
}

export class BootScene extends Phaser.Scene {
  private static data: BootData | null = null;

  /** Set by engine/boot.ts before the game starts. */
  static configure(d: BootData): void {
    BootScene.data = d;
  }

  constructor() {
    super(SceneKey.Boot);
  }

  create(): void {
    const d = BootScene.data;
    if (!d) throw new Error('BootScene.configure() was not called');
    generateEngineTextures(this);
    d.generatePack?.(this);
    const missing = missingTextures((k) => this.textures.exists(k));
    for (const k of [CUT_SHADOW_KEY, FX_AURA_KEY]) if (!this.textures.exists(k)) missing.push(k);
    if (missing.length || !d.generatePack) {
      const msg = !d.generatePack ? ['No art pack found for this campaign.'] : ['Art catalog names textures the art pack', `did not generate: ${missing.slice(0, 6).join(', ')}`];
      console.error('[ishetar] boot:', msg.join(' '), missing);
      msg.forEach((m, i) => this.add.text(4, 4 + i * 12, m, { fontFamily: 'monospace', fontSize: '8px', color: '#ff8080', wordWrap: { width: NATIVE_WIDTH - 8 } }));
      return;
    }
    const r = d.route;
    if (d.checkpoint) {
      if (d.checkpoint.scene === 'battle') this.scene.start(SceneKey.Battle, { encounterId: d.checkpoint.encounter });
      else this.scene.start(SceneKey.Field, { map: d.checkpoint.map, spot: d.checkpoint.spot, newGame: d.checkpoint.newGame } satisfies FieldData);
      return;
    }
    switch (r.scene) {
      case 'title':
        this.scene.start(SceneKey.Title);
        break;
      case 'saves':
        this.scene.start(SceneKey.Saves);
        break;
      case 'heroes':
        this.scene.start(SceneKey.Heroes, {});
        break;
      case 'battle':
        this.scene.start(SceneKey.Battle, { encounterId: r.encounter ?? undefined });
        break;
      case 'cutaway':
        this.scene.start(SceneKey.Cutaway);
        break;
      case 'cutscene':
        this.scene.start(SceneKey.Cutscene, { id: r.illustration ?? undefined, standalone: true });
        break;
      default: {
        const data: FieldData = { newGame: !d.loaded };
        if (r.map) {
          data.map = r.map;
          if (r.spot) data.spot = r.spot;
        }
        this.scene.start(SceneKey.Field, data);
      }
    }
  }
}
