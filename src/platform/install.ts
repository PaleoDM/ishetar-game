/**
 * THE INSTALL OFFER (D-269, D-270). A phone's browser can clear a site's saves (an iPhone after about a week away); a game added
 * to the Home Screen keeps its own. So on a touchscreen in the browser, PRESS START first asks whether to add the game there.
 * - Android's Chrome hands the page its own install box (`beforeinstallprompt`); Yes opens it.
 * - An iPhone allows no such box, only written steps (Share, then Add to Home Screen, in Safari).
 * - No hides the offer for the rest of the visit; it comes back on the next, until the game is installed.
 * - Never inside the installed game, and never in automated browsers (the screenshot gate) unless the page asks with
 *   `?install=1` (or `?install=ios` for the iPhone steps).
 */

/** Chrome's install box, held from `beforeinstallprompt` until the player says Yes. */
interface InstallPromptEvent extends Event {
  prompt(): Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

/** How Yes installs: Chrome's own box, the iPhone's written steps, or the general steps (any other browser). */
export type InstallWay = 'prompt' | 'ios' | 'other';

export interface InstallEnv {
  touch: boolean;
  /** Running as the installed app (display-mode standalone, or Safari's `navigator.standalone`). */
  standalone: boolean;
  /** Already offered this visit, whatever the answer. */
  offered: boolean;
  /** Chrome reported the install (remembered on the device). */
  installed: boolean;
  /** A test browser (navigator.webdriver). */
  automated: boolean;
  /** `?install=1` or `?install=ios`. */
  forced: boolean;
}

/** Whether PRESS START should ask. Pure, for the tests. */
export function offerWanted(env: InstallEnv): boolean {
  if (env.offered || env.standalone || env.installed || !env.touch) return false;
  return !env.automated || env.forced;
}

/** Which way Yes goes. Pure, for the tests. */
export function wayFor(env: { hasPrompt: boolean; ios: boolean }): InstallWay {
  if (env.hasPrompt) return 'prompt';
  return env.ios ? 'ios' : 'other';
}

const INSTALLED_KEY = 'ishetar:installed';

let deferred: InstallPromptEvent | null = null;
let offered = false;

/** Listen for Chrome's install box and for the install itself, from boot on (the box can come at any time). */
export function captureInstallPrompt(w: Window = window): void {
  w.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault(); // keep Chrome's own bar away: the title asks instead
    deferred = e as InstallPromptEvent;
  });
  w.addEventListener('appinstalled', () => {
    deferred = null;
    try {
      w.localStorage.setItem(INSTALLED_KEY, '1');
    } catch {
      // storage refused: the offer may come back, which is harmless
    }
  });
}

const param = (): string | null => new URLSearchParams(window.location.search).get('install');

function readEnv(): InstallEnv {
  let installed = false;
  try {
    installed = window.localStorage.getItem(INSTALLED_KEY) === '1';
  } catch {
    installed = false;
  }
  const nav = navigator as Navigator & { standalone?: boolean };
  const p = param();
  return {
    touch: document.body.classList.contains('touch'),
    standalone: window.matchMedia('(display-mode: standalone)').matches || nav.standalone === true,
    offered,
    installed,
    automated: !!nav.webdriver,
    forced: p === '1' || p === 'ios',
  };
}

/** Whether PRESS START should ask, here and now. */
export function installOfferWanted(): boolean {
  return offerWanted(readEnv());
}

/** The offer has been made this visit (Yes or No): it doesn't come back until the next. */
export function markInstallOffered(): void {
  offered = true;
}

export function installWay(): InstallWay {
  const ua = navigator.userAgent;
  // iPadOS reports itself as a Mac; its touch points give it away.
  const ios = param() === 'ios' || /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  return wayFor({ hasPrompt: !!deferred, ios });
}

/** Open Chrome's install box. Resolves true when the player installed. Called from the Yes press, which the box needs. */
export async function promptInstall(): Promise<boolean> {
  const box = deferred;
  if (!box) return false;
  deferred = null; // Chrome's box can be shown once
  try {
    await box.prompt();
    return (await box.userChoice).outcome === 'accepted';
  } catch {
    return false;
  }
}
