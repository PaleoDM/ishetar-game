/**
 * The Combat Guide (D-144 to D-147; playtest notes 3, 4 and 7): Hrothgar's pages are bullets and tables whose every number is a
 * token resolved from the data, stamped against it; a page written ahead of its data leaves those lines out until the data comes;
 * Sombra's pages are status pages read live from the heroes' data.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import type { Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles } from '../campaign/testing';
import { arrivedPending, generalSections, heroFingerprint, heroSections, missingRoles, pageFingerprint, resolveTokens, screenBlocks, waitingPending, type GuideBlock } from './guide';
import { guideDraft } from './guideDraft';
import { paginate } from './ui/guidePages';
import { guideHeroIds, heroAbilityCard, heroStatus } from './ui/heroStatus';
import { CH } from './ui/layout';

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
const text = (blocks: GuideBlock[]): string =>
  blocks.map((b) => (b.kind === 'table' ? [...(b.header ?? []), ...b.rows.flat()].join(' ') : b.kind === 'gap' ? '' : b.text)).join('\n');

describe("Hrothgar's pages", () => {
  it('are bullets and tables, every token resolved from the data', () => {
    const pages = generalSections(c);
    expect(pages.map((p) => p.id)).toEqual(['stats', 'hit-and-save', 'tactics', 'movement', 'conditions', 'experience', 'hp']);
    const all = pages.flatMap((p) => p.screens.flatMap((s) => s.blocks));
    expect(text(all)).not.toMatch(/\{[a-z]/);
    for (const p of pages) expect(p.screens.flatMap((s) => s.blocks).some((b) => b.kind === 'bullet' || b.kind === 'table'), p.id).toBe(true);
    // plain lines are allowed (the user's wording, D-239), one short sentence each: no prose paragraphs
    for (const b of all) if (b.kind === 'text') expect(b.text.split(/[.!?](\s|$)/).filter((x) => x && x.trim()).length, b.text).toBeLessThanOrEqual(1);
    expect(resolveTokens('{manifest.partySize} heroes, level {manifest.levelCap}', c)).toBe(`${c.manifest.partySize} heroes, level ${c.manifest.levelCap}`);
    expect(resolveTokens('{rules.landEffectCap:pct}', c)).toBe(`${c.tuning.landEffectCap * 100}%`);
    expect(() => resolveTokens('{rules.nope}', c)).toThrow(/not a value/);
  });

  it('build their data tables from the data: every condition, every way of moving, the ground that helps', () => {
    const tables = (id: string) => generalSections(c).find((p) => p.id === id)!.screens.flatMap((s) => s.blocks).filter((b): b is Extract<GuideBlock, { kind: 'table' }> => b.kind === 'table');
    const conds = tables('conditions')[0];
    expect(conds.rows.map((r) => r[0])).toEqual(Object.values(c.conditions).map((d) => d.name));
    const moves = tables('movement')[0];
    expect(moves.rows.length).toBe(Object.keys(c.movement.cost).length);
    expect(moves.rows.every((r) => r.slice(1).every((v) => /^(\d+|-)$/.test(v)))).toBe(true);
    const land = tables('movement')[1];
    // one row per kind of cover (D-241), never one per tile: Stone +1 Defense, Plants +1 Resilience
    expect(land.rows).toEqual([['Stone', `+${c.tuning.cover.stone.defense} Defense`], ['Plants', `+${c.tuning.cover.plants.resilience} Resilience`]]);
  });

  it('are stamped, and a change to the data under a page changes its fingerprint', () => {
    for (const p of c.guide!.general) expect(p.stamp, `page "${p.id}" needs npm run guide:stamp`).toBe(pageFingerprint(p, c));
    expect(c.guide!.heroStamp).toBe(heroFingerprint(c));
    const moved = build((f) => {
      (f['movement.json'] as { baseMove: number }).baseMove = 7;
    });
    const move = c.guide!.general.find((p) => p.id === 'movement')!;
    expect(pageFingerprint(move, moved)).not.toBe(pageFingerprint(move, c));
    const tactics = c.guide!.general.find((p) => p.id === 'tactics')!;
    expect(pageFingerprint(tactics, moved)).toBe(pageFingerprint(tactics, c)); // a page that does not cite it is untouched
  });

  it('leave out the lines that wait on data not built yet, and show them the moment it arrives', () => {
    const page = { id: 'ahead', title: 'Ahead', watch: [], stamp: '', pending: ['rules.xp.notYet', 'rules.xp.alsoNot'], screens: [['- Now {manifest.levelCap}', '## Soon', '| Later | {rules.xp.notYet} |', '- Bonus {rules.xp.alsoNot:pct}']] };
    expect(text(screenBlocks(page.screens[0], c, page.pending))).toBe(`Now ${c.manifest.levelCap}`); // the heading with nothing under it goes too
    expect(waitingPending(page, c)).toEqual(page.pending);
    const arrived = structuredClone(c);
    Object.assign(arrived.tuning.xp as object, { notYet: 7, alsoNot: 0.5 });
    expect(text(screenBlocks(page.screens[0], arrived, page.pending))).toContain('50%');
    expect(arrivedPending(page, arrived)).toEqual(page.pending);
    expect(pageFingerprint(page, arrived)).not.toBe(pageFingerprint(page, c));
    expect(() => screenBlocks(['- {rules.xp.notPending}'], c, page.pending)).toThrow(/not a value/); // only listed paths may wait
    for (const p of c.guide!.general) expect(waitingPending(p, c), `page "${p.id}" still waits on data`).toEqual([]);
  });

  it('fit the guide window: long tables split onto more screens, nothing runs past the edge', () => {
    for (const sec of generalSections(c)) {
      for (const s of paginate(sec, 232, 176)) {
        for (const b of s.blocks) {
          expect(b.y + b.layout.height, sec.id).toBeLessThanOrEqual(176 + 10);
          for (const r of b.layout.runs) expect(r.align === 'right' ? r.x : r.x + r.text.length * CH - 1, `${sec.id}: ${r.text}`).toBeLessThanOrEqual(232);
        }
      }
    }
  });
});

describe("Sombra's pages", () => {
  it('give every hero a status page: role, two columns of stats, and one row per ability in the learnset', () => {
    expect(heroSections(c).map((s) => s.hero)).toEqual(guideHeroIds(c));
    expect(missingRoles(c)).toEqual([]);
    for (const id of guideHeroIds(c)) {
      const h = c.heroes[id];
      const m = heroStatus(c, id, 1);
      expect(m.role.length * CH - 1, `${id}'s role fits one line`).toBeLessThanOrEqual(167);
      expect(m.left.map((s) => s.label)).toEqual(['Level', 'HP', ...(h.poolName ? [h.poolName] : []), 'Speed']);
      expect(m.right.map((s) => s.label)).toEqual(['Attack', 'Defense', 'Magic', 'Resilience']);
      expect(m.left[1].value).toBe(String(h.growth[0].maxHp));
      expect(m.abilities.map((a) => [a.level, a.name])).toEqual(h.learnset.filter((l) => c.abilities[l.abilityId]).map((l) => [l.level, c.abilities[l.abilityId].name]));
      expect(m.abilities.filter((a) => a.learned).every((a) => a.level <= 1)).toBe(true);
      for (const a of m.abilities) expect(heroAbilityCard(c, id, a.id).rows.at(-1)!.value).toBe(`At level ${a.level}`);
    }
  });

  it('read the learnset and the traits live', () => {
    const withTrait = guideHeroIds(c).find((id) => c.heroes[id].traits.length);
    if (withTrait) expect(heroStatus(c, withTrait).special.length).toBeGreaterThan(0);
    const first = guideHeroIds(c)[0];
    const moved = build((f) => {
      const key = `heroes/${first}.json`;
      const h = f[key] as { learnset: { level: number; ability: string }[] };
      h.learnset[1].level = 4;
    });
    expect(heroStatus(moved, first).abilities[1].level).toBe(4);
    expect(heroFingerprint(moved)).not.toBe(heroFingerprint(c));
  });
});

describe('the draft', () => {
  it('exports every section for review', () => {
    const md = guideDraft(c);
    for (const t of ["Hrothgar's pages", "Sombra's pages", 'Hitting and Saving', c.heroes[guideHeroIds(c)[0]].name, '| ---']) expect(md).toContain(t);
  });
});
