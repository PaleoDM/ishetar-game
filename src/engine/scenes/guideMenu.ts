/**
 * THE COMBAT GUIDE SCREENS (D-144, D-147; playtest notes 3, 4 and 7): a list of sections, then either
 *  - one of Hrothgar's pages, read by pressing through its screens (A or right = next, left = back, B = out): bullets and tables
 *    laid out by `ui/guidePages.ts`, or
 *  - a hero's status page (`ui/StatusPage.ts`): up and down move through the abilities, A opens the ability card for the row under
 *    the cursor (up and down then turn through the cards; A or B closes it), left and right turn to the next hero, B goes back to the
 *    list on that hero.
 * The words come from `engine/guide.ts` (guide.json plus the data) and `text.json`; nothing here knows a rule. Reached from
 * Hrothgar (the general pages), Sombra (the hero pages) and the field menu (both).
 */
import Phaser from 'phaser';
import { Menu, UiColor, UI_DEPTH, addText, addWindow } from '../../ui';
import { generalSections, heroSections, type GuideSection } from '../guide';
import { campaign } from '../../campaign';
import { session } from '../session';
import { drawLayout } from '../ui/draw';
import { paginate } from '../ui/guidePages';
import { heroStatus } from '../ui/heroStatus';
import { StatusPage } from '../ui/StatusPage';
import { words } from '../ui/words';
import type { FieldMenuHost } from './fieldMenu';

const Z = UI_DEPTH + 10;
/** The guide window and its text area (native px). */
const WIN = { x: 4, y: 4, w: 248, h: 216 } as const;
const BODY = { x: 12, y: 27, w: 232, h: 176 } as const;

export type GuideWhich = 'general' | 'heroes' | 'both';

export function guideSections(which: GuideWhich): GuideSection[] {
  const c = campaign();
  return [...(which !== 'heroes' ? generalSections(c) : []), ...(which !== 'general' ? heroSections(c) : [])];
}

/** The level a hero's status page shows: theirs when they travel with the party, else level 1. */
const levelOf = (heroId: string): number => [...session.party, ...(session.guest ? [session.guest] : [])].find((h) => h.id === heroId)?.level ?? 1;

/** Opens the guide. `back` runs when the player leaves it. */
export function openGuide(host: FieldMenuHost, which: GuideWhich, back: () => void): void {
  const scene = host.scene;
  const c = campaign();
  const sections = guideSections(which);
  if (!sections.length) {
    back();
    return;
  }
  let menu: Menu | null = null;
  const list = (start: number) => {
    menu = new Menu(scene, 8, 8, sections.map((s) => ({ label: s.title })), {
      width: 160,
      startIndex: start,
      maxVisible: 8,
      onCancel: () => {
        menu?.destroy();
        back();
      },
      onSelect: (i) => {
        menu?.destroy();
        const s = sections[i];
        if (s.kind === 'hero') status(i, (at) => list(at));
        else read(s, () => list(i));
      },
    });
    menu.setDepth(Z);
  };
  list(0);

  /** Leave a screen: drop the modal, then run `done` a frame later so this same press doesn't also reach the list. */
  const leave = (parts: Phaser.GameObjects.GameObject[], done: () => void) => {
    parts.forEach((p) => p.destroy());
    host.setModal(null);
    scene.time.delayedCall(0, done);
  };

  function read(sec: GuideSection, done: () => void): void {
    const screens = paginate(sec, BODY.w, BODY.h);
    const parts: Phaser.GameObjects.GameObject[] = [];
    let at = 0;
    const draw = () => {
      parts.splice(0).forEach((p) => p.destroy());
      parts.push(addWindow(scene, WIN.x, WIN.y, WIN.w, WIN.h).setDepth(Z));
      parts.push(addText(scene, BODY.x, 11, sec.title, { color: UiColor.gold }).setDepth(Z + 1));
      parts.push(addText(scene, WIN.x + WIN.w - 8, 11, `${at + 1}/${screens.length}`, { align: 'right', color: UiColor.gray }).setDepth(Z + 1));
      const body = scene.add.container(0, 0).setDepth(Z + 1).setScrollFactor(0);
      parts.push(body);
      for (const b of screens[at]?.blocks ?? []) drawLayout(scene, body, b.layout, BODY.x, BODY.y + b.y);
      parts.push(addText(scene, 128, 207, words(c, at < screens.length - 1 ? 'guide.hint.more' : 'guide.hint.last'), { align: 'center', color: UiColor.gray }).setDepth(Z + 1));
    };
    draw();
    host.setModal((a) => {
      if (a === 'confirm' || a === 'right') {
        if (at < screens.length - 1) {
          at++;
          draw();
        } else leave(parts, done);
      } else if (a === 'left') {
        if (at > 0) {
          at--;
          draw();
        }
      } else if (a === 'cancel') leave(parts, done);
    });
  }

  /** A hero's status page; left and right turn to the other heroes in the list. `done` gets the list index to return to. */
  function status(start: number, done: (at: number) => void): void {
    const heroes = sections.map((s, i) => ({ s, i })).filter((x) => x.s.kind === 'hero');
    let k = Math.max(0, heroes.findIndex((x) => x.i === start));
    const page = new StatusPage(scene, Z);
    const showHero = () => {
      const id = heroes[k].s.hero as string;
      page.show(heroStatus(c, id, levelOf(id)), 0);
    };
    showHero();
    host.setModal((a) => {
      if (a === 'up' || a === 'down') page.move(a === 'up' ? -1 : 1);
      else if (a === 'confirm') page.toggleCard();
      else if (a === 'left' || a === 'right') {
        if (heroes.length < 2) return;
        k = (k + (a === 'left' ? -1 : 1) + heroes.length) % heroes.length;
        showHero();
      } else if (a === 'cancel') {
        if (page.isCardOpen) page.toggleCard(false);
        else leave([page], () => done(heroes[k].i));
      }
    });
  }
}
