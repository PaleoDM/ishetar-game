/**
 * THE COMBAT GUIDE SCREENS (D-144, D-147): a list of sections, then one section's screens, read by pressing through them (A or right =
 * next, left = back, B = out), in the one-window style. The text comes from `engine/guide.ts` (guide.json plus the heroes' data);
 * nothing here knows a rule. Reached from Hrothgar (the general pages), Sombra (the hero pages) and the field menu (both).
 */
import Phaser from 'phaser';
import { Menu, UiColor, UI_DEPTH, addText, addWindow } from '../../ui';
import { generalSections, heroSections, type GuideSection } from '../guide';
import { campaign } from '../../campaign';
import type { FieldMenuHost } from './fieldMenu';

const Z = UI_DEPTH + 10;

export type GuideWhich = 'general' | 'heroes' | 'both';

export function guideSections(which: GuideWhich): GuideSection[] {
  const c = campaign();
  return [...(which !== 'heroes' ? generalSections(c) : []), ...(which !== 'general' ? heroSections(c) : [])];
}

/** Opens the guide. `back` runs when the player leaves it. */
export function openGuide(host: FieldMenuHost, which: GuideWhich, back: () => void): void {
  const scene = host.scene;
  const sections = guideSections(which);
  if (!sections.length) {
    back();
    return;
  }
  const split = which === 'both' ? generalSections(campaign()).length : -1;
  let menu: Menu | null = null;
  const list = (start: number) => {
    menu = new Menu(scene, 8, 8, sections.map((s, i) => ({ label: s.title, detail: i === split ? '' : '' })), {
      width: 160,
      startIndex: start,
      maxVisible: 8,
      onCancel: () => {
        menu?.destroy();
        back();
      },
      onSelect: (i) => {
        menu?.destroy();
        read(sections[i], 0, () => list(i));
      },
    });
    menu.setDepth(Z);
  };
  list(0);

  function read(sec: GuideSection, at: number, done: () => void): void {
    const parts: Phaser.GameObjects.GameObject[] = [];
    const draw = () => {
      parts.splice(0).forEach((p) => p.destroy());
      const s = sec.screens[at];
      parts.push(addWindow(scene, 4, 4, 248, 216).setDepth(Z));
      parts.push(addText(scene, 12, 11, sec.title, { color: UiColor.gold }).setDepth(Z + 1));
      parts.push(addText(scene, 244, 11, `${at + 1}/${sec.screens.length}`, { align: 'right', color: UiColor.gray }).setDepth(Z + 1));
      let y = 27;
      for (const line of s.lines) {
        if (!line) {
          y += 4;
          continue;
        }
        const t = addText(scene, 12, y, line, { maxWidth: 232 }).setDepth(Z + 1);
        parts.push(t);
        y += t.textHeight + 5;
      }
      parts.push(addText(scene, 128, 207, at < sec.screens.length - 1 ? 'A: next   B: back' : 'B: back', { align: 'center', color: UiColor.gray }).setDepth(Z + 1));
    };
    draw();
    host.setModal((a) => {
      if (a === 'confirm' || a === 'right') {
        if (at < sec.screens.length - 1) {
          at++;
          draw();
        } else leave();
      } else if (a === 'left') {
        if (at > 0) {
          at--;
          draw();
        }
      } else if (a === 'cancel') leave();
    });
    function leave(): void {
      parts.forEach((p) => p.destroy());
      host.setModal(null);
      // Defer so this same press does not also reach the list.
      scene.time.delayedCall(0, done);
    }
  }
}
