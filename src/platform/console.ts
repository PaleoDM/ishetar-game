/**
 * THE PHONE CONSOLE'S THEME (D-271, D-272). The console is the page's controls module (index.html), drawn with CSS variables;
 * a theme from the campaign's `consoles.json` sets them on the page. With no theme the page keeps index.html's own colours,
 * which match Ishetar's default theme.
 */
import type { ConsoleTheme } from '../campaign/schema';

/** The CSS variable each theme colour sets (index.html's :root). */
const VARS: Readonly<Record<Exclude<keyof ConsoleTheme, 'id' | 'name'>, string>> = {
  console: '--module',
  consoleLow: '--module-lo',
  keys: '--key',
  keysPressed: '--key-hi',
  hub: '--hub',
  ab: '--ab',
  abPressed: '--ab-hi',
  abLetters: '--ab-text',
  labels: '--label',
};

/** Paint the console with a theme, or go back to index.html's colours with null. */
export function applyConsoleTheme(theme: ConsoleTheme | null, root: HTMLElement = document.documentElement): void {
  for (const [key, cssVar] of Object.entries(VARS) as [keyof typeof VARS, string][]) {
    if (theme) root.style.setProperty(cssVar, theme[key]);
    else root.style.removeProperty(cssVar);
  }
}

/** Whether this device shows the console (a touchscreen, or `?pad=1`): the Settings line is offered only then. */
export function consoleShown(): boolean {
  return document.body.classList.contains('touch');
}
