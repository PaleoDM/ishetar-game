/**
 * DOM OVERLAYS for the two jobs a Phaser canvas can't do: typing or pasting text, and picking or
 * saving a file. Styled to match the game windows (banded blue, light bevel, gold heading) and
 * built for phones: 16 px text (no zoom-on-focus), 44 px buttons, real DOM controls so the
 * keyboard, long-press paste and the file picker work on Android Chrome.
 *
 * The game's keyboard and touch-pad hub listens on `window` and swallows keys like Space and
 * Backspace; the overlay stops keydown (and the long-press menu block) at its own root so typing
 * and pasting behave normally. keyup is left alone: the key that opened the overlay is released
 * after it appears, and the hub must see that, or the key would stay "held" and go dead.
 * Scenes pause their own input while an overlay is open.
 */

import { input } from '../platform/input';

const STYLE_ID = 'ish-overlay-style';
const MAX_FILE_BYTES = 2_000_000;

const CSS = `
.ish-ov { position: fixed; inset: 0; z-index: 1000; display: flex; justify-content: center; align-items: flex-start;
  padding: max(10px, env(safe-area-inset-top)) 10px 10px; overflow: auto; background: rgba(8, 8, 32, 0.78);
  -webkit-user-select: text; user-select: text; touch-action: pan-y; }
.ish-win { box-sizing: border-box; width: 100%; max-width: var(--ish-w, 390px); margin: 0 auto; padding: 16px 14px 14px;
  color: #f8f8f8; font: 14px/1.4 ui-monospace, Menlo, Consolas, monospace; border-radius: 8px;
  background: linear-gradient(#283c98, #22348a 22%, #1c2c7c 45%, #18266e 68%, #101a52);
  box-shadow: 0 0 0 2px #080820, inset 0 0 0 2px #b8b8d8, inset 0 0 0 4px #080820, 0 8px 24px rgba(0, 0, 0, 0.6); }
.ish-win h2 { margin: 0 0 6px; font: 700 15px/1.2 ui-monospace, Menlo, Consolas, monospace; letter-spacing: 1px; color: #f8d860; text-transform: uppercase; text-shadow: 1px 1px 0 #080820; }
.ish-win p { margin: 0 0 10px; color: #b8b8d8; }
.ish-win textarea { box-sizing: border-box; display: block; width: 100%; height: 108px; margin: 0 0 10px; padding: 8px; resize: none;
  color: #f8f8f8; background: #080820; border: 2px solid #7070a0; border-radius: 4px; outline: none;
  font: 16px/1.3 ui-monospace, Menlo, Consolas, monospace; word-break: break-all; overflow-wrap: anywhere;
  -webkit-user-select: text; user-select: text; }
.ish-win textarea:focus { border-color: #f8d860; }
.ish-row { display: flex; flex-wrap: wrap; gap: 8px; }
.ish-row button { flex: 1 1 auto; min-height: 44px; padding: 8px 12px; color: #f8f8f8; background: #101848; border: 2px solid #b8b8d8; border-radius: 6px;
  font: 700 14px/1 ui-monospace, Menlo, Consolas, monospace; letter-spacing: 0.5px; touch-action: manipulation; }
.ish-row button:active { background: #283c98; }
.ish-row button.primary { color: #080820; background: #f8d860; border-color: #f0f0f8; }
.ish-row button.primary:active { background: #e8c040; }
.ish-row button:focus-visible { outline: 2px solid #f8d860; outline-offset: 2px; }
.ish-status { min-height: 1.4em; margin: 10px 0 0; color: #78e070; }
.ish-status.err { color: #f86060; }
`;

function ensureStyle(): void {
  if (document.getElementById(STYLE_ID)) return;
  const el = document.createElement('style');
  el.id = STYLE_ID;
  el.textContent = CSS;
  document.head.appendChild(el);
}

interface Panel {
  root: HTMLDivElement;
  win: HTMLDivElement;
  status: (text: string, error?: boolean) => void;
  close: () => void;
}

function buildPanel(title: string, hint: string, onEscape: () => void): Panel {
  ensureStyle();
  const root = document.createElement('div');
  root.className = 'ish-ov';
  root.setAttribute('role', 'dialog');
  root.setAttribute('aria-modal', 'true');
  root.setAttribute('aria-label', title);
  // The column's width right now (a phone keyboard may shrink the page later; the window keeps this width).
  const col = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--col-w'));
  if (col > 0) root.style.setProperty('--ish-w', `${Math.max(280, Math.round(col))}px`);
  const win = document.createElement('div');
  win.className = 'ish-win';
  const h = document.createElement('h2');
  h.textContent = title;
  const p = document.createElement('p');
  p.textContent = hint;
  win.append(h, p);
  root.appendChild(win);

  // Keep the game's input hub (listening on window) out of the way while typing.
  const stop = (e: Event) => e.stopPropagation();
  root.addEventListener('keydown', (e) => {
    e.stopPropagation();
    if ((e as KeyboardEvent).key === 'Escape') onEscape();
  });
  root.addEventListener('contextmenu', stop);
  root.addEventListener('dblclick', stop);

  const statusEl = document.createElement('div');
  statusEl.className = 'ish-status';
  statusEl.setAttribute('aria-live', 'polite');
  win.appendChild(statusEl);
  document.body.appendChild(root);
  return {
    root,
    win,
    status: (text, error = false) => {
      statusEl.textContent = text;
      statusEl.className = `ish-status${error ? ' err' : ''}`;
    },
    close: () => {
      root.remove();
      input.releaseAll();
    },
  };
}

function button(label: string, onClick: () => void, primary = false): HTMLButtonElement {
  const b = document.createElement('button');
  b.type = 'button';
  b.textContent = label;
  if (primary) b.className = 'primary';
  b.addEventListener('click', onClick);
  return b;
}

const coarsePointer = () => window.matchMedia?.('(pointer: coarse)').matches ?? false;

/** Copy text: the Clipboard API where allowed, else select it and use the old command. */
async function copyText(text: string, field: HTMLTextAreaElement): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    field.focus();
    field.select();
    try {
      return document.execCommand('copy');
    } catch {
      return false;
    }
  }
}

/** Offer a text file to the browser's save flow. */
export function downloadTextFile(filename: string, text: string, type = 'application/json'): void {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.style.display = 'none';
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 10_000);
}

export interface ExportOverlayOptions {
  title: string;
  hint: string;
  /** The copyable text code. */
  code: string;
  /** The file's contents and its name for "Save file". */
  fileText: string;
  filename: string;
}

/** Shows a save code to copy, with a button to save the file instead. Resolves when closed. */
export function openExportOverlay(o: ExportOverlayOptions): Promise<void> {
  return new Promise((resolve) => {
    let panel: Panel;
    const done = () => {
      panel.close();
      resolve();
    };
    panel = buildPanel(o.title, o.hint, done);
    const field = document.createElement('textarea');
    field.readOnly = true;
    field.value = o.code;
    field.setAttribute('aria-label', 'Save code');
    field.addEventListener('focus', () => field.select());
    const row = document.createElement('div');
    row.className = 'ish-row';
    const copy = button('Copy code', async () => (await copyText(o.code, field)) ? panel.status('Copied. Paste it somewhere safe.') : panel.status('Select the text and copy it by hand.', true), true);
    const save = button('Save file', () => {
      downloadTextFile(o.filename, o.fileText);
      panel.status(`Saving ${o.filename}`);
    });
    const close = button('Close', done);
    row.append(copy, save, close);
    panel.win.insertBefore(field, panel.win.querySelector('.ish-status'));
    panel.win.insertBefore(row, panel.win.querySelector('.ish-status'));
    (coarsePointer() ? copy : field).focus();
  });
}

export interface ImportOverlayOptions {
  title: string;
  hint: string;
}

/**
 * Asks for a save: pasted text, or a file's contents. Resolves with the text, or null when
 * cancelled. It does not judge the text; the caller does (importSaveText).
 */
export function openImportOverlay(o: ImportOverlayOptions): Promise<string | null> {
  return new Promise((resolve) => {
    let panel: Panel;
    const finish = (text: string | null) => {
      panel.close();
      resolve(text);
    };
    panel = buildPanel(o.title, o.hint, () => finish(null));
    const field = document.createElement('textarea');
    field.placeholder = 'Paste your save code here';
    field.maxLength = 1_000_000;
    field.setAttribute('aria-label', 'Save code');
    field.setAttribute('autocapitalize', 'off');
    field.setAttribute('autocomplete', 'off');
    field.setAttribute('spellcheck', 'false');

    const picker = document.createElement('input');
    picker.type = 'file';
    picker.accept = '.json,.txt,application/json,text/plain';
    picker.style.display = 'none';
    picker.addEventListener('change', async () => {
      const f = picker.files?.[0];
      if (!f) return;
      if (f.size > MAX_FILE_BYTES) return panel.status('That file is too big to be a save.', true);
      try {
        finish(await f.text());
      } catch {
        panel.status('That file could not be read.', true);
      }
    });

    const row = document.createElement('div');
    row.className = 'ish-row';
    const paste = button('Paste', async () => {
      try {
        const t = await navigator.clipboard.readText();
        if (!t) return panel.status('The clipboard is empty.', true);
        field.value = t;
        panel.status('Pasted. Press Import.');
      } catch {
        panel.status('Press and hold in the box, then choose Paste.', true);
        field.focus();
      }
    });
    const choose = button('Choose file', () => picker.click());
    const go = button('Import', () => (field.value.trim() ? finish(field.value) : panel.status('Paste a code first, or choose a file.', true)), true);
    const cancel = button('Cancel', () => finish(null));
    row.append(paste, choose, go, cancel);
    const status = panel.win.querySelector('.ish-status');
    panel.win.insertBefore(field, status);
    panel.win.insertBefore(row, status);
    panel.win.appendChild(picker);
    if (!coarsePointer()) field.focus();
  });
}
