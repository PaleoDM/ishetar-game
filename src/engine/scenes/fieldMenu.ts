/**
 * The field's pause menu (START): Party, Inventory, Guide, Settings, Close (the original's labels, plus Settings; saving is at Pelor's
 * shrine only). Promoted from the prototype's overworld and generalised to a party. Every message goes through the one box (D-060).
 */
import Phaser from 'phaser';
import { campaign, type CleanseSpec } from '../../campaign';
import { createRng, rollDice, type HeroProgress } from '../../rules';
import { Menu, UI_DEPTH, addText, addWindow, askDialogue, showDialogue } from '../../ui';
import { heroNameOf, listOf, textOf } from '../text';
import { openGuide } from './guideMenu';
import { SAVE_SLOTS, browserStorage, slotInfo, writeSave } from '../save';
import { activeSlot, partyMembers, session } from '../session';
import { isAheadInParty } from '../party';
import { heroStatus } from '../ui/heroStatus';
import { StatusPage } from '../ui/StatusPage';
import { formatSavedAt } from '../slots';
import { openSettingsMenu } from './settingsMenu';

const Z = UI_DEPTH + 10;

export interface FieldMenuHost {
  scene: Phaser.Scene;
  /** Route presses to a modal handler (null = back to the scene). */
  setModal(fn: ((a: string) => void) | null): void;
  /** Called before saving so the session holds the player's position. */
  syncPosition(): void;
  /** The arcanist's Relearn screen, offered in the pause menu while Sombra is in the party (D-411: she "grants" her menu item). */
  openRelearner?: () => Promise<void>;
}

const heroName = (h: HeroProgress) => campaign().heroes[h.id]?.name ?? h.id;
const poolName = (h: HeroProgress) => campaign().heroes[h.id]?.poolName ?? 'Mana';

/** Opens the pause menu. Resolves when it closes. `statusOf` opens straight to that hero's Status. */
export function openPauseMenu(host: FieldMenuHost, statusOf?: string): Promise<void> {
  const scene = host.scene;
  return new Promise((resolve) => {
    let menu: Menu | null = null;
    const close = () => {
      host.setModal(null);
      menu?.destroy();
      menu = null;
      resolve();
    };
    // START toggles the pause menu closed. Other actions go to the Menu through the input hub.
    const hotkey = (a: string) => {
      if (a === 'menu') close();
    };
    const back = () => {
      menu?.setEnabled(true);
      host.setModal(hotkey);
    };
    const base = listOf('menu.field');
    // Sombra grants her arcanist menu item while she is in the party (D-411): Relearn, before Settings.
    const relearn = session.guest?.id === 'sombra' && !!host.openRelearner;
    const items = relearn ? [...base.slice(0, 3), 'Relearn', ...base.slice(3)] : base;
    menu = new Menu(scene, 164, 8, items.map((label) => ({ label })), {
      width: 84,
      onCancel: close,
      onSelect: (i) => {
        menu?.setEnabled(false);
        host.setModal(null);
        const at = relearn && i > 3 ? i - 1 : i; // Relearn is slot 3 when granted; the rest keep their meaning
        if (relearn && i === 3) void host.openRelearner!().then(() => { menu?.setEnabled(true); host.setModal(hotkey); });
        else if (at === 0) openParty(host, back);
        else if (at === 1) openItems(host, back);
        else if (at === 2) openGuide(host, 'both', back);
        else if (at === 3) openSettings(host, back);
        else close();
      },
    });
    host.setModal(hotkey);
    if (statusOf) {
      const h = partyMembers().find((p) => p.id === statusOf);
      if (h) {
        menu.setEnabled(false);
        host.setModal(null);
        openStatus(host, h, back);
      }
    }
  });
}

/** Party: pick a hero, then their page; B from the page comes back to the list on that hero. Shared by the field menu and the NPC menus. */
export function openParty(host: FieldMenuHost, back: () => void, start = 0): void {
  const again = (id: string) => (partyMembers().length > 1 ? openParty(host, back, Math.max(0, partyMembers().findIndex((p) => p.id === id))) : back());
  pickHero(host, (h) => openStatus(host, h, again), back, start);
}

/** One hero: go straight on. Several: a small menu to choose. */
function pickHero(host: FieldMenuHost, then: (h: HeroProgress) => void, back: () => void, start = 0): void {
  const members = partyMembers();
  if (members.length === 1) return then(members[0]);
  const m = new Menu(host.scene, 8, 24, members.map((h) => ({ label: heroName(h), detail: `Lv${h.level}` })), {
    width: 120,
    startIndex: start,
    onCancel: () => {
      m.destroy();
      back();
    },
    onSelect: (i) => {
      m.destroy();
      then(members[i]);
    },
  });
  m.setDepth(Z);
}

/**
 * A hero's page from the Party menu: the guide's status page (portrait, stats, abilities) with the hero as they stand now, their
 * HP, pool and XP (the user, 2026-12-02). Up and down move through the abilities, A opens the ability card, left and right turn
 * to the next hero, B goes back with the hero last shown.
 */
function openStatus(host: FieldMenuHost, h: HeroProgress, done: (heroId: string) => void): void {
  const scene = host.scene;
  const c = campaign();
  const members = partyMembers();
  let k = Math.max(0, members.findIndex((p) => p.id === h.id));
  const page = new StatusPage(scene, Z);
  const show = () => {
    const p = members[k];
    page.show(heroStatus(c, p.id, p.level, { progress: p, less: isAheadInParty(p) }), 0);
  };
  show();
  host.setModal((a) => {
    if (a === 'up' || a === 'down') page.move(a === 'up' ? -1 : 1);
    else if (a === 'confirm') page.toggleCard();
    else if (a === 'left' || a === 'right') {
      if (members.length < 2) return;
      k = (k + (a === 'left' ? -1 : 1) + members.length) % members.length;
      show();
    } else if (a === 'cancel') {
      if (page.isCardOpen) return void page.toggleCard(false);
      page.destroy();
      host.setModal(null);
      // Defer so this same press does not also reach the menu underneath.
      scene.time.delayedCall(0, () => done(members[k].id));
    }
  });
}

/** Removes every matching condition from a hero outside battle (D-261); returns their names. */
function cleanseHero(h: HeroProgress, spec: CleanseSpec): string[] {
  const c = campaign();
  const take = h.conditions
    .filter((x) => {
      const def = c.conditions[x.id];
      return def && spec.kinds.includes(def.kind) && (!spec.ids || spec.ids.includes(x.id));
    })
    .sort((a, b) => c.conditions[b.id].aiValue - c.conditions[a.id].aiValue);
  h.conditions = h.conditions.filter((x) => !take.includes(x));
  return take.map((x) => c.conditions[x.id].name);
}

/** Inventory: the party bag, used on a hero. Shared by the field menu and the NPC menus. */
export function openItems(host: FieldMenuHost, back: () => void): void {
  const scene = host.scene;
  const c = campaign();
  const rng = createRng(Date.now());
  const info = addWindow(scene, 8, 150, 148, 22).setDepth(Z);
  const infoText = addText(scene, 14, 156, '').setDepth(Z + 1);
  const refreshInfo = () => {
    const h = partyMembers()[0];
    const pool = poolName(h);
    infoText.setText(`HP ${h.hp}/${h.maxHp}${pool ? `   ${pool} ${h.mana}/${h.maxMana}` : ''}`);
  };
  refreshInfo();
  let menu: Menu | null = null;
  const done = () => {
    menu?.destroy();
    info.destroy();
    infoText.destroy();
    back();
  };
  const say = (line: string, start: number) => {
    menu?.setEnabled(false);
    void showDialogue(scene, [{ text: line }]).then(() => build(start));
  };
  const useOn = (id: string, h: HeroProgress, keep: number) => {
    const def = c.items[id];
    const name = heroName(h);
    const needsHp = !!def.heal && (h.knockedOut ? def.revives : h.hp < h.maxHp);
    const needsMana = !!def.restoreMana && h.mana < h.maxMana;
    const curable = def.cleanse ? h.conditions.some((x) => def.cleanse!.kinds.includes(c.conditions[x.id]?.kind) && (!def.cleanse!.ids || def.cleanse!.ids.includes(x.id))) : false;
    if (!needsHp && !needsMana && !curable) {
      const why = h.knockedOut ? `${name} is down. Rest at a shrine.` : def.heal ? `${name}'s HP is already full.` : def.restoreMana ? `${name}'s ${poolName(h) || 'pool'} is already full.` : 'It would have no effect.';
      return say(why, keep);
    }
    session.bag[id]--;
    if (session.bag[id] <= 0) delete session.bag[id];
    let line = `${name} used a ${def.name}.`;
    if (def.heal && needsHp) {
      const amount = rollDice(def.heal, rng).total;
      const wasDown = h.knockedOut;
      if (wasDown) {
        h.knockedOut = false;
        h.hp = 0;
      }
      const gain = Math.min(amount, h.maxHp - h.hp);
      h.hp += gain;
      line += wasDown ? ` ${name} is back on their feet with ${h.hp} HP.` : ` Recovered ${gain} HP.`;
    }
    if (def.restoreMana && needsMana) {
      const gain = Math.min(rollDice(def.restoreMana, rng).total, h.maxMana - h.mana);
      h.mana += gain;
      line += ` Recovered ${gain} ${poolName(h)}.`;
    }
    if (def.cleanse) {
      const gone = cleanseHero(h, def.cleanse);
      if (gone.length) line += ` No longer ${gone.join(' or ')}.`;
    }
    refreshInfo();
    const left = Object.keys(session.bag).filter((k) => session.bag[k] > 0).length;
    say(line, Math.min(keep, Math.max(0, left - 1)));
  };
  const build = (start: number) => {
    const ids = Object.keys(session.bag).filter((id) => session.bag[id] > 0 && c.items[id]);
    const entries = ids.length ? ids.map((id) => ({ label: c.items[id].name, detail: `x${session.bag[id]}`, disabled: false })) : [{ label: '(empty)', disabled: true }];
    menu?.destroy();
    menu = new Menu(scene, 8, 24, entries, {
      width: 148,
      startIndex: start,
      onCancel: done,
      onSelect: (i) => {
        const id = ids[i];
        if (!id) return;
        const keep = Math.min(i, Math.max(0, ids.length - 1));
        menu?.setEnabled(false);
        pickHero(host, (h) => useOn(id, h, keep), () => menu?.setEnabled(true));
      },
    });
    menu.setDepth(Z);
  };
  build(0);
}

/** The save-slot menu, at Pelor's shrine (the `save` story action with no slot). The words are the original's (text.json `town.shrine.*`). */
export function openSave(host: FieldMenuHost, back: () => void): void {
  const scene = host.scene;
  const storage = browserStorage();
  const c = campaign();
  const entries = Array.from({ length: SAVE_SLOTS }, (_, i) => {
    const s = slotInfo(storage, c.id, i + 1);
    const detail = !s ? 'Empty' : 'error' in s ? `(${s.error})` : `Lv${s.summary.level} ${formatSavedAt(s.savedAt)}`;
    return { label: `Slot ${i + 1}`, detail, filled: !!s && !('error' in s) };
  });
  const shrine = (text: string) => ({ label: 'Shrine', text });
  const menu: Menu = new Menu(scene, 8, 24, entries, {
    width: 170,
    startIndex: activeSlot.value ? activeSlot.value - 1 : 0,
    onCancel: () => {
      menu.destroy();
      back();
    },
    onSelect: (i) => {
      menu.setEnabled(false);
      host.setModal(null);
      void (async () => {
        if (entries[i].filled) {
          const yes = await askDialogue(scene, { speaker: 'Shrine', text: textOf('town.shrine.overwrite', { n: i + 1, hero: heroNameOf() }) }, ['Yes', 'No'], { cancel: 1, start: 1 });
          if (yes !== 0) {
            menu.setEnabled(true);
            return;
          }
        }
        menu.destroy();
        let ok = true;
        try {
          host.syncPosition();
          writeSave(storage, session, c, i + 1);
          activeSlot.value = i + 1;
        } catch {
          ok = false;
        }
        await showDialogue(scene, [shrine(textOf(ok ? 'town.shrine.saved' : 'town.shrine.save-fail'))]);
        back();
      })();
    },
  });
  menu.setDepth(Z);
}

function openSettings(host: FieldMenuHost, back: () => void): void {
  openSettingsMenu(host.scene, 8, 24, back, Z);
}
