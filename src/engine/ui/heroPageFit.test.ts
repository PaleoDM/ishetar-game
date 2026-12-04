/**
 * "Information appears only where it fits": every row of every hero's ability table (the status page's list, for each level the page
 * can show) fits its column, so no cell is clipped to "Spirit G." or "Se." (piece 6, fix 3). The page lays the table out with
 * `layoutTable` over the whole learnset, and clips a cell to its column.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { campaign } from '../../campaign';
import { useTestCampaign } from '../../campaign/testing';
import { words } from './words';
import { heroStatus } from './heroStatus';
import { CH, layoutTable, textW } from './layout';

beforeAll(() => void useTestCampaign('ishetar'));

// StatusPage.ts: X = 4, W = 248, padding 6: the table is W - 2 * PAD - 8 wide, with a gap of 5.
const TABLE_W = 248 - 6 * 2 - 8;

describe('the hero pages\' ability tables', () => {
  for (const id of ['vicas', 'azrael', 'lyra', 'thump', 'rooker']) {
    for (const level of [1, 3, 5]) {
      it(`${id} at level ${level}: every cell fits its column`, () => {
        const c = campaign();
        const m = heroStatus(c, id, level);
        const head = [words(c, 'status.col.level'), words(c, 'status.col.ability'), m.pool || words(c, 'status.col.cost'), words(c, 'status.col.range'), words(c, 'status.col.effect')];
        const rows = m.abilities.map((a) => [String(a.level), a.name, a.costShort, a.range, a.effect]);
        const table = layoutTable(0, 0, TABLE_W, head, rows, { gap: 5 });
        const headRuns = table.runs.filter((r) => r.y === 0);
        expect(headRuns).toHaveLength(5);
        // the width each column gives its cells: from its left edge to the next column's, less the gap (the last runs to the table's edge)
        const room = headRuns.map((r, i) => {
          const next = headRuns[i + 1];
          const left = r.align === 'right' ? r.x - CH * 2 : r.x;
          const end = next ? (next.align === 'right' ? next.x - CH * 2 : next.x) - 5 : TABLE_W;
          return Math.max(1, Math.floor((end - left + 1) / CH)) * CH - 1;
        });
        for (const row of rows) row.forEach((cell, i) => expect(textW(cell), `${id} L${level} "${cell}" in column ${i}`).toBeLessThanOrEqual(room[i]));
      });
    }
  }

  it('shows a self-cast zone by its damage, and Uncanny Dodge by a short label', () => {
    const c = campaign();
    const effect = (hero: string, ability: string) => heroStatus(c, hero, 5).abilities.find((a) => a.name === c.abilities[ability].name)?.effect;
    expect(effect('lyra', 'spirit-guardians')).toBe('2d6 dmg');
    expect(effect('azrael', 'uncanny-dodge')).toBe('Half dmg');
  });

  it('a condition\'s short label is never longer than the column can hold', () => {
    for (const cd of Object.values(campaign().conditions)) if (cd.shortName) expect(cd.shortName.length).toBeLessThanOrEqual(9);
  });
});
