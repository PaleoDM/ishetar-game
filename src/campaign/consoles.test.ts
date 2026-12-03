import { describe, expect, it } from 'vitest';
import indexHtml from '../../index.html?raw';
import { contrastRatio, consoleThemeFor, consoleThemeProblems, cycleConsoleTheme } from './consoles';
import { ConsolesSchema, type ConsoleTheme } from './schema';

/** Every campaign's consoles.json, by campaign id. */
const files = import.meta.glob<unknown>('/content/*/consoles.json', { eager: true, import: 'default' });
const byCampaign = Object.fromEntries(Object.entries(files).map(([path, raw]) => [path.split('/')[2], ConsolesSchema.parse(raw).themes]));

const theme = (over: Partial<ConsoleTheme> = {}): ConsoleTheme => ({
  id: 't', name: 'T', console: '#2a2742', consoleLow: '#221f37', keys: '#7a73a6', keysPressed: '#a49dd0', hub: '#4a4570',
  ab: '#cc4f8a', abPressed: '#e27aab', abLetters: '#ffffff', labels: '#b9b3d9', ...over,
});

describe('the console themes (D-271, D-272)', () => {
  it('measures contrast the WCAG way', () => {
    expect(contrastRatio('#000000', '#ffffff')).toBeCloseTo(21, 5);
    expect(contrastRatio('#777777', '#777777')).toBe(1);
    expect(contrastRatio('#17151f', '#2a2742')).toBeCloseTo(1.26, 2); // the old D-pad on the old console, the complaint
  });

  it('fails a theme whose keys, A/B, labels or letters fall under the floor', () => {
    expect(consoleThemeProblems(theme())).toEqual([]);
    expect(consoleThemeProblems(theme({ keys: '#17151f' }))[0]).toMatch(/^keys against the console is 1\.\d\d:1, under 3:1$/);
    expect(consoleThemeProblems(theme({ ab: '#8f2f5e' }))[0]).toMatch(/^A\/B against the console/);
    expect(consoleThemeProblems(theme({ labels: '#5a5480' }))[0]).toMatch(/^labels against the console/);
    expect(consoleThemeProblems(theme({ abLetters: '#d65a95' }))[0]).toMatch(/^A\/B letters against A\/B/);
  });

  it("every campaign's themes pass", () => {
    expect(Object.keys(byCampaign)).toContain('ishetar');
    for (const [c, themes] of Object.entries(byCampaign)) for (const t of themes) expect([c, t.id, consoleThemeProblems(t)]).toEqual([c, t.id, []]);
  });

  it("Ishetar has the seven, its default first, and index.html's own colours are that default", () => {
    const themes = byCampaign.ishetar;
    expect(themes.map((t) => t.name)).toEqual(['Ishetar', 'Game Boy', 'Azrael', 'Lyra', 'Rooker', 'Thump', 'Vicas']);
    const cssVar = (name: string) => indexHtml.match(new RegExp(`${name}:\\s*(#[0-9a-fA-F]{6});`))?.[1];
    const d = themes[0];
    expect([cssVar('--module'), cssVar('--module-lo'), cssVar('--key'), cssVar('--key-hi'), cssVar('--hub'), cssVar('--ab'), cssVar('--ab-hi'), cssVar('--ab-text'), cssVar('--label')]).toEqual([
      d.console, d.consoleLow, d.keys, d.keysPressed, d.hub, d.ab, d.abPressed, d.abLetters, d.labels,
    ]);
  });

  it('picks the stored theme, else the default, and cycles both ways', () => {
    const themes = [theme({ id: 'a' }), theme({ id: 'b' }), theme({ id: 'c' })];
    expect(consoleThemeFor(themes, 'b')?.id).toBe('b');
    expect(consoleThemeFor(themes, null)?.id).toBe('a');
    expect(consoleThemeFor(themes, 'gone')?.id).toBe('a');
    expect(consoleThemeFor(undefined, 'b')).toBeNull();
    expect(cycleConsoleTheme(themes, 'c')).toBe('a');
    expect(cycleConsoleTheme(themes, 'a', -1)).toBe('c');
    expect(cycleConsoleTheme(themes, null)).toBe('b');
  });
});
