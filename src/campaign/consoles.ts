/**
 * THE CONSOLE THEMES (D-271, D-272), pure: the contrast rule every theme keeps, and picking and cycling a theme by id.
 * The themes are content (`consoles.json`); platform/console.ts paints the page with one.
 */
import type { ConsoleTheme } from './schema';

/** WCAG relative luminance of a `#rrggbb` colour. */
function luminance(hex: string): number {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
}

/** WCAG contrast ratio between two `#rrggbb` colours, 1 to 21. */
export function contrastRatio(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

/** The floor for controls against what's behind them (D-271), and for the small START/PAD labels. */
export const CONTROL_CONTRAST = 3;
export const LABEL_CONTRAST = 4.5;

/** What a theme fails, in words; empty when it passes. The console is a gradient, so each pair is checked against both ends. */
export function consoleThemeProblems(t: ConsoleTheme): string[] {
  const out: string[] = [];
  const check = (what: string, fg: string, bgs: string[], floor: number) => {
    const worst = Math.min(...bgs.map((bg) => contrastRatio(fg, bg)));
    if (worst < floor) out.push(`${what} is ${worst.toFixed(2)}:1, under ${floor}:1`);
  };
  const shell = [t.console, t.consoleLow];
  check('keys against the console', t.keys, shell, CONTROL_CONTRAST);
  check('A/B against the console', t.ab, shell, CONTROL_CONTRAST);
  check('labels against the console', t.labels, shell, LABEL_CONTRAST);
  check('A/B letters against A/B', t.abLetters, [t.ab], CONTROL_CONTRAST);
  return out;
}

/** The theme with this id, else the campaign's default (the first); null when the campaign has none. */
export function consoleThemeFor(themes: readonly ConsoleTheme[] | undefined, id: string | null): ConsoleTheme | null {
  if (!themes?.length) return null;
  return themes.find((t) => t.id === id) ?? themes[0];
}

/** The id after (or before) the current theme's, wrapping. */
export function cycleConsoleTheme(themes: readonly ConsoleTheme[], id: string | null, step: 1 | -1 = 1): string {
  const i = Math.max(0, themes.findIndex((t) => t.id === id));
  return themes[(i + step + themes.length) % themes.length].id;
}
