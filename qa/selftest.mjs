// Self-test of the gate's own logic (runs inside `npm run verify` as part of the static step): a gate that cannot
// tell a pass from a fail is worse than no gate. Pure Node, well under a second.
import assert from 'node:assert/strict';
import { PNG } from 'pngjs';
import { compare } from './screens/compare.mjs';
import { judge, resolveTarget } from './balance/run.mjs';
import { toDice } from './balance/fixtures/powercurve.mjs';
import { wilson } from './balance/stats.mjs';

const targets = {
  tiers: { normal: { winRate: [0.95, 1], hpLeft: [0.6, 0.78], hpTolerance: 0.1, kos: [0.4, 1.3] } },
  campaigns: { c: { a: { tier: 'normal' }, b: { winRate: [0.5, 0.6] }, m: { note: 'measure-only' } } },
};
const sum = (o) => ({ n: 100, wins: 90, winRate: 0.97, timeouts: 0, kos: 1, hpLeftWins: 0.7, ...o });

// balance: tiers, overrides, measure-only, tolerance
assert.equal(resolveTarget(targets, 'c', 'm'), null, 'an encounter with no band is measure-only');
assert.equal(resolveTarget(targets, 'c', 'unlisted'), null);
assert.equal(judge(sum(), null).status, 'measure');
assert.equal(resolveTarget(targets, 'c', 'unlisted', 'normal')?.tier, 'normal', "an encounter's difficulty field picks its tier with no targets.json entry");
assert.equal(resolveTarget(targets, 'c', 'unlisted', undefined), null, 'no difficulty and no entry is measure-only');
assert.equal(judge(sum(), resolveTarget(targets, 'c', 'a')).status, 'pass');
assert.equal(judge(sum({ winRate: 0.9 }), resolveTarget(targets, 'c', 'a')).status, 'fail', 'win rate below the band fails');
assert.equal(judge(sum({ hpLeftWins: 0.5 }), resolveTarget(targets, 'c', 'a')).status, 'pass', 'HP left inside the tolerance passes');
assert.equal(judge(sum({ hpLeftWins: 0.45 }), resolveTarget(targets, 'c', 'a')).status, 'fail', 'HP left outside the tolerance fails');
assert.equal(judge(sum({ kos: 3 }), resolveTarget(targets, 'c', 'a')).status, 'pass', 'KOs only warn');
assert.ok(judge(sum({ kos: 3 }), resolveTarget(targets, 'c', 'a')).warnings.length === 1);
assert.equal(judge(sum({ winRate: 0.55 }), resolveTarget(targets, 'c', 'b')).status, 'pass', 'an explicit band works without a tier');
assert.throws(() => resolveTarget({ ...targets, campaigns: { c: { x: { tier: 'nope' } } } }, 'c', 'x'), /unknown tier/);
const [lo, hi] = wilson(50, 100);
assert.ok(lo < 0.5 && hi > 0.5 && lo > 0.39 && hi < 0.61);

// dice strings for the fixture stay parseable and near their average
for (const avg of [3.2, 4.5, 9, 17.5, 40]) {
  const m = /^(?:(\d+)\+)?(\d+)d(\d+)$/.exec(toDice(avg));
  assert.ok(m, `toDice(${avg}) = ${toDice(avg)}`);
  const mean = Number(m[1] ?? 0) + (Number(m[2]) * (Number(m[3]) + 1)) / 2;
  assert.ok(Math.abs(mean - avg) <= 1.3, `toDice(${avg}) averages ${mean}`);
}

// screenshots: identical passes, a change fails, a mask hides it, a size change fails, tolerance admits a speck
const png = (w, h, paint) => { const p = new PNG({ width: w, height: h }); for (let i = 0; i < w * h; i++) { p.data[i * 4] = p.data[i * 4 + 1] = p.data[i * 4 + 2] = 40; p.data[i * 4 + 3] = 255; } paint?.(p); return PNG.sync.write(p); };
const dot = (x, y, n) => (p) => { for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = ((y + j) * p.width + x + i) * 4; p.data[k] = 255; p.data[k + 1] = 0; p.data[k + 2] = 255; } };
const base = png(100, 100);
assert.equal(compare(base, png(100, 100)).ok, true);
assert.equal(compare(png(100, 100, dot(10, 10, 5)), base).ok, false, 'a visible change fails');
assert.equal(compare(png(100, 100, dot(10, 10, 5)), base, {}, [[5, 5, 20, 20]]).ok, true, 'a masked change is ignored');
assert.equal(compare(png(100, 120), base).ok, false, 'a size change fails');
assert.equal(compare(png(100, 100, dot(10, 10, 2)), base, { maxDiffRatio: 0.001 }).ok, true, 'a speck inside the tolerance passes');
assert.equal(compare(png(100, 100, dot(10, 10, 5)), base, { maxDiffRatio: 0.001 }).ok, false, 'a patch outside it fails');
console.log('qa selftest: ok');
