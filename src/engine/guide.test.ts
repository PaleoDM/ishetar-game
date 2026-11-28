/**
 * The Combat Guide (D-144 to D-147): tokens resolve from the data, the pages are stamped against it, the hero pages read the learnsets
 * live, and the battle line comes from the same ability data.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import type { Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles } from '../campaign/testing';
import { abilityInfoLine, generalSections, guideDraft, heroFingerprint, heroSections, pageFingerprint, resolveTokens } from './guide';

let c: Campaign;
const build = (patch?: (files: Record<string, unknown>) => void): Campaign => {
  const files = structuredClone(testCampaignFiles('ishetar')) as Record<string, unknown>;
  patch?.(files);
  const r = compileCampaign('ishetar', files as never, (files as { 'art/catalog.json': unknown })['art/catalog.json']);
  expect(r.errors).toEqual([]);
  return r.campaign!;
};
beforeAll(() => {
  c = build();
});

describe('the general pages', () => {
  it('resolve every token from the data, with no hand-typed rule left unresolved', () => {
    const pages = generalSections(c);
    expect(pages.map((p) => p.id)).toEqual(['stats', 'hit-and-save', 'tactics', 'movement', 'conditions', 'experience', 'hp']);
    const text = pages.flatMap((p) => p.screens.flatMap((s) => s.lines)).join('\n');
    expect(text).not.toMatch(/\{[a-z]/);
    expect(resolveTokens('{rules.xp.perLevel} XP, level {manifest.levelCap}', c)).toBe(`${c.tuning.xp.perLevel} XP, level ${c.manifest.levelCap}`);
    expect(resolveTokens('{items.potion.name} heals {items.potion.heal}', c)).toContain('Healing Potion');
    expect(() => resolveTokens('{rules.nope}', c)).toThrow(/not a value/);
  });

  it('are stamped, and a change to the data under a page changes its fingerprint', () => {
    for (const p of c.guide!.general) expect(p.stamp, `page "${p.id}" needs npm run guide:stamp`).toBe(pageFingerprint(p, c));
    expect(c.guide!.heroStamp).toBe(heroFingerprint(c));
    const moved = build((f) => {
      const rules = f['rules.json'] as { xp: { perLevel: number } };
      rules.xp.perLevel = 120;
    });
    const xp = c.guide!.general.find((p) => p.id === 'experience')!;
    expect(pageFingerprint(xp, moved)).not.toBe(pageFingerprint(xp, c));
    const stats = c.guide!.general.find((p) => p.id === 'tactics')!;
    expect(pageFingerprint(stats, moved)).toBe(pageFingerprint(stats, c)); // a page that does not cite it is untouched
  });
});

describe('the hero pages', () => {
  it('cover every ability of every hero, with its learn level, and read the learnset live', () => {
    const pages = heroSections(c);
    expect(pages.map((p) => p.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);
    for (const p of pages) {
      const h = c.heroes[p.id];
      const text = p.screens.flatMap((s) => s.lines).join('\n');
      for (const l of h.learnset) expect(text, `${h.id} ${l.abilityId}`).toContain(`Lv${l.level}  ${c.abilities[l.abilityId].name}`);
    }
    expect(pages[1].screens[1].lines.join(' ')).toContain("If Azrael doesn't move, Azrael can act 2 times."); // a trait in plain words
    const moved = build((f) => {
      const azrael = f['heroes/azrael.json'] as { learnset: { level: number; ability: string }[] };
      azrael.learnset.find((l) => l.ability === 'hide')!.level = 2;
    });
    expect(heroSections(moved)[1].screens.flatMap((s) => s.lines).join('\n')).toContain('Lv2  Hide');
    expect(heroFingerprint(moved)).not.toBe(heroFingerprint(c));
  });
});

describe('the battle line and the draft', () => {
  it('reads an ability as range, shape and effect from its data', () => {
    expect(abilityInfoLine(c.abilities.strike, c)).toMatch(/^Range 1, one target\. .*damage/);
    expect(abilityInfoLine(c.abilities['healing-hands'], c)).toContain('Heals');
  });

  it('exports every section as a review draft', () => {
    const md = guideDraft(c);
    for (const t of ["Hrothgar's pages", "Sombra's pages", 'Hitting and Saving', 'Vicas', 'The battle line']) expect(md).toContain(t);
  });
});
