// @ts-nocheck -- a Node-only test (child processes and files); the project has no @types/node
/**
 * The story script tool (scripts/story-script.mjs): export a chapter to an editable script, import the edits back.
 * Runs the real CLI against a temp copy of the Ishetar content, so the real files are never touched.
 */
import { execFileSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterAll, beforeEach, describe, expect, it } from 'vitest';

const ROOT = process.cwd();
const TOOL = join(ROOT, 'scripts', 'story-script.mjs');
const tmp = mkdtempSync(join(tmpdir(), 'story-script-'));
afterAll(() => rmSync(tmp, { recursive: true, force: true }));

const dirs = { content: join(tmp, 'content'), out: join(tmp, 'out') };
const run = (...args: string[]) => execFileSync('node', [TOOL, ...args], { cwd: ROOT, encoding: 'utf8' });
const exportIt = () => run('export', 'ishetar', '1', '--out-dir', dirs.out, '--content-root', dirs.content);
const importIt = (file = join(dirs.out, 'chapter-1-script.md')) => run('import', 'ishetar', file, '--content-root', dirs.content, '--no-validate');
const script = () => join(dirs.out, 'chapter-1-script.md');
const report = () => readFileSync(join(dirs.out, 'chapter-1-script-changes.md'), 'utf8');

/** Every chapter-1 content file, by relative path, with its bytes. */
const snapshot = () => {
  const o: Record<string, string> = {};
  const walk = (sub: string) => { for (const f of readdirSync(join(dirs.content, 'ishetar', sub))) if (f.startsWith('c1-')) o[`${sub}/${f}`] = readFileSync(join(dirs.content, 'ishetar', sub, f), 'utf8'); };
  walk('dialogue'); walk('events');
  o['illustrations.json'] = readFileSync(join(dirs.content, 'ishetar', 'illustrations.json'), 'utf8');
  return o;
};

beforeEach(() => {
  rmSync(tmp, { recursive: true, force: true });
  mkdirSync(join(dirs.content, 'ishetar'), { recursive: true });
  for (const p of ['npcs.json', 'heroes', 'dialogue', 'events', 'illustrations.json']) cpSync(join(ROOT, 'content', 'ishetar', p), join(dirs.content, 'ishetar', p), { recursive: true });
});

type Action = { do: string; lines?: unknown[]; choices?: { then?: Action[] }[]; then?: Action[]; else?: Action[] };
const inlineCount = (a: Action[] = []): number => a.reduce((n, x) => n + (x.do === 'say' && x.lines ? x.lines.length : 0) + (x.do === 'ask' ? 1 + (x.choices ?? []).reduce((m, c) => m + 1 + inlineCount(c.then), 0) : 0) + (x.do === 'if' ? inlineCount(x.then) + inlineCount(x.else) : 0), 0);

describe('story-script tool', () => {
  it('every line of Chapter 1 appears exactly once, in scenes, with none unplaced', () => {
    const out = exportIt();
    expect(out).not.toMatch(/UNPLACED/);
    const md = readFileSync(script(), 'utf8');
    const ids = [...md.matchAll(/<!-- ((?:d|i|e):\S+) -->/g)].map((m) => m[1]);
    expect(new Set(ids).size).toBe(ids.length);
    const c = join(ROOT, 'content', 'ishetar');
    let expected = 0;
    for (const f of readdirSync(join(c, 'dialogue'))) if (f.startsWith('c1-')) for (const d of JSON.parse(readFileSync(join(c, 'dialogue', f), 'utf8'))) expected += d.lines.length;
    for (const i of JSON.parse(readFileSync(join(c, 'illustrations.json'), 'utf8'))) if (i.id.startsWith('c1-')) expected += i.narration.length;
    for (const f of readdirSync(join(c, 'events'))) if (f.startsWith('c1-')) for (const e of JSON.parse(readFileSync(join(c, 'events', f), 'utf8'))) expected += inlineCount(e.actions);
    expect(ids.length).toBe(expected);
    expect(md).not.toContain('# Unplaced lines');
    expect(md).toContain('## 1. ');
  });

  it('Chapter 2 exports with every line placed and an untouched import changes nothing', () => {
    expect(run('export', 'ishetar', '2', '--out-dir', dirs.out, '--content-root', dirs.content)).not.toMatch(/UNPLACED/);
    const md = readFileSync(join(dirs.out, 'chapter-2-script.md'), 'utf8');
    expect(md).not.toContain('# Unplaced lines');
    const ids = [...md.matchAll(/<!-- ((?:d|i|e):\S+) -->/g)].map((m) => m[1]);
    expect(new Set(ids).size).toBe(ids.length);
    expect(run('import', 'ishetar', join(dirs.out, 'chapter-2-script.md'), '--content-root', dirs.content, '--no-validate')).toContain('applied 0 reworded');
  });

  it('export then import with no edits changes nothing', () => {
    exportIt();
    const before = snapshot();
    const out = importIt();
    expect(out).toContain('applied 0 reworded');
    expect(snapshot()).toEqual(before);
    expect(report()).toContain('Lines reworded and applied: **0**');
  });

  it('one edited line round-trips into the JSON, and a second import is a no-op', () => {
    exportIt();
    const md = readFileSync(script(), 'utf8');
    const old = 'Nothing is a thing I\'ve yet to find on a body.';
    expect(md).toContain(old);
    writeFileSync(script(), md.replace(old, 'Nothing is a word I have never found on a body.'));
    const before = snapshot();
    expect(importIt()).toContain('applied 1 reworded');
    const after = snapshot();
    const changed = Object.keys(after).filter((k) => after[k] !== before[k]);
    expect(changed).toEqual(['dialogue/c1-vignettes.json']);
    const d = JSON.parse(after['dialogue/c1-vignettes.json']).find((x: { id: string }) => x.id === 'c1-vig-vicas');
    expect(d.lines[4].text).toBe('Nothing is a word I have never found on a body.');
    expect(report()).toContain('d:c1-vig-vicas.5');
    expect(importIt()).toContain('applied 0 reworded'); // the same file again
    // a fresh export carries the new wording
    exportIt();
    expect(readFileSync(script(), 'utf8')).toContain('Nothing is a word I have never found on a body.');
  });

  it('an inline event line and a choice label round-trip too', () => {
    exportIt();
    let md = readFileSync(script(), 'utf8');
    md = md.replace('The way north is barred for now.', 'The north road is closed.').replace('Pay in words', 'Pay in news');
    writeFileSync(script(), md);
    expect(importIt()).toContain('applied 2 reworded');
    const s = snapshot();
    expect(s['events/c1-02-town.json']).toContain('The north road is closed.');
    expect(s['events/c1-05-shrine-road.json']).toContain('"label": "Pay in news"');
  });

  it('notes, cuts, new lines and a changed speaker are reported, never applied', () => {
    exportIt();
    let md = readFileSync(script(), 'utf8');
    const rooker = '**Rooker:** Wonderful. A morning off, ruined by hell. <!-- d:c1-gate-alarm.5 -->';
    expect(md).toContain(rooker);
    md = md.replace(rooker, `~~${rooker.replace(' <!-- d:c1-gate-alarm.5 -->', '')}~~ <!-- d:c1-gate-alarm.5 -->\n\n> NOTE: Rooker is too chipper here`);
    md = md.replace('**Vicas:** Then be seen on the wall. Go. <!--', '**Lyra:** Then be seen on the wall. Go. <!--');
    md = md.replace('## 3. ', '**Vicas:** An invented line.\n\n## 3. ');
    const before = snapshot();
    writeFileSync(script(), md);
    expect(importIt()).toContain('applied 0 reworded');
    expect(snapshot()).toEqual(before);
    const r = report();
    expect(r).toContain('Notes: **1**');
    expect(r).toContain('Rooker is too chipper here');
    expect(r).toContain('cut the whole line');
    expect(r).toContain('Speaker or label changes (not applied): **1**');
    expect(r).toContain('An invented line.');
  });
});
