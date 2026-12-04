/**
 * Shared pieces of the field's NPC service menus (the blacksmith and the relearner): the layout, the NPC's
 * voice in the one text box, a promise-shaped menu, and the hero picker. Everything is built from the UI kit
 * (SNES windows, the pixel font) and driven by the input hub, so the keyboard and the touch pad both work.
 */
import type Phaser from 'phaser';
import { campaign } from '../../campaign';
import type { HeroProgress } from '../../rules';
import { InfoPanel, Menu, UI_DEPTH, askDialogue, showDialogue, type MenuItem } from '../../ui';
import { partyMembers } from '../session';
import { resolveLine, type UiLine } from '../story/lines';

export interface ServiceHost {
  scene: Phaser.Scene;
  /** The NPC who opened the service (their name and portrait speak in the box), or null when an event with no NPC did. */
  npc: string | null;
}

/** Layout, native pixels: a list at the top, a read-out under it, both clear of the text box (y 168 and down). */
export const LIST_X = 8;
export const LIST_Y = 8;
export const LIST_W = 240;
export const LIST_ROWS = 5;
const INFO_GAP = 4;
const INFO_BOTTOM = 164;
const INFO_MAX_H = 80;
const MENU_Z = UI_DEPTH + 10;

export const heroName = (h: HeroProgress): string => campaign().heroes[h.id]?.name ?? h.id;
export const poolName = (h: HeroProgress): string => campaign().heroes[h.id]?.poolName ?? 'Mana';

/** A line in the NPC's voice. */
const line = (host: ServiceHost, text: string): UiLine => (host.npc ? resolveLine({ speaker: host.npc, text }) : { text });

export const say = (host: ServiceHost, text: string): Promise<void> => showDialogue(host.scene, [line(host, text)]);

/** A question in the box. The first choice is the cursor's start and B picks the last (the safe answer, "No"). */
export const ask = (host: ServiceHost, text: string, choices = ['Yes', 'No']): Promise<number> =>
  askDialogue(host.scene, line(host, text), choices, { cancel: choices.length - 1 });

/** Fit a name to the narrowest column it shares with a right-aligned detail. */
export const clip = (s: string, max: number): string => (s.length <= max ? s : `${s.slice(0, max - 1)}.`);

export interface ChooseOptions {
  rows?: number;
  width?: number;
  x?: number;
  y?: number;
  start?: number;
  onHighlight?: (index: number) => void;
  /** The NPC says this in the text box as the list appears, over the list; it takes input once the line is dismissed. */
  speak?: string | null;
}

/**
 * Open a list and wait for a choice. Resolves `{ index }` with the picked row, or -1 for B. The menu stays on
 * screen, switched off, so the caller can speak over it; the caller destroys it (or opens the next list).
 */
export function choose(host: ServiceHost, items: MenuItem[], o: ChooseOptions = {}): Promise<{ index: number; menu: Menu }> {
  return new Promise((resolve) => {
    const done = (index: number) => {
      menu.setEnabled(false);
      resolve({ index, menu });
    };
    const menu: Menu = new Menu(host.scene, o.x ?? LIST_X, o.y ?? LIST_Y, items, {
      width: o.width ?? LIST_W,
      startIndex: o.start,
      maxVisible: o.rows ?? LIST_ROWS,
      onHighlight: o.onHighlight,
      onSelect: done,
      onCancel: () => done(-1),
    });
    menu.setDepth(MENU_Z);
    if (o.speak) {
      menu.setEnabled(false);
      void say(host, o.speak).then(() => menu.setEnabled(true));
    }
  });
}

/** The read-out window under a list of `rows` rows (see LIST_*); `tag` names whose it is (the hero). */
export function infoPanelFor(host: ServiceHost, rows: number, tag = ''): InfoPanel {
  const y = LIST_Y + Math.min(rows, LIST_ROWS) * Menu.ROW_H + 12 + INFO_GAP;
  return new InfoPanel(host.scene, LIST_X, y, LIST_W, Math.min(INFO_MAX_H, INFO_BOTTOM - y), tag, UI_DEPTH + 5);
}

/**
 * Walk the roster: pick a hero, run `screen` for them, come back to the list. A party of one skips the list. B on the
 * list leaves the service.
 */
export async function eachHero(host: ServiceHost, screen: (hero: HeroProgress) => Promise<void>): Promise<void> {
  const roster = partyMembers();
  if (roster.length === 0) return;
  if (roster.length === 1) return screen(roster[0]);
  let cursor = 0;
  for (;;) {
    const r = await choose(host, roster.map((h) => ({ label: heroName(h), detail: `Lv${h.level}` })), { width: 120, start: cursor });
    r.menu.destroy();
    if (r.index < 0) return;
    cursor = r.index;
    await screen(roster[r.index]);
  }
}
