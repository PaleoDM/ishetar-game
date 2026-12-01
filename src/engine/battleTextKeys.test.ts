/**
 * Every `battle.*` text key the battle scene and its helpers read by a literal id must exist in each campaign's text.json, or a gap
 * shows as the raw key on screen (the slice lacked "battle.cmd.look" once). Keys built at run time are not found here.
 */
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

const root = join(__dirname, '..', '..');
const read = (p: string) => readFileSync(join(root, p), 'utf8');
const files = ['src/engine/scenes/BattleScene.ts', ...readdirSync(join(root, 'src/engine/battle')).filter((f) => f.endsWith('.ts') && !f.includes('.test.')).map((f) => `src/engine/battle/${f}`)];
const keys = new Set(files.flatMap((f) => [...read(f).matchAll(/textOf\('(battle\.[a-z0-9.-]+)'/g)].map((m) => m[1])));

describe('the battle text keys', () => {
  it('finds the keys the scene reads', () => {
    expect(keys.has('battle.cmd.look')).toBe(true);
    expect(keys.has('battle.info-hero-nomp')).toBe(true);
  });

  for (const campaign of ['ishetar', 'slice']) {
    it(`${campaign}'s text.json has every one of them`, () => {
      const text = JSON.parse(read(`content/${campaign}/text.json`)) as Record<string, unknown>;
      expect([...keys].filter((k) => !(k in text))).toEqual([]);
    });
  }
});
