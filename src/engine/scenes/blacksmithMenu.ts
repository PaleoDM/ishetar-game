/**
 * THE BLACKSMITH (D-053, architecture §7.4 `service: "blacksmith"`): pick a hero, then their gear slot or rune
 * slot, then a piece from the party's pack (or take it off). Gear is unique, so a piece another hero holds moves
 * after a confirmation. The rules are in engine/loadout.ts; this file is only the screens. Every message is the
 * NPC's, in the one text box (D-060); the windows show state, the box shows what just happened (D-061).
 */
import { campaign, getGear, getRune } from '../../campaign';
import type { HeroProgress } from '../../rules';
import { UiColor, type InfoLine, type MenuItem } from '../../ui';
import { equip, offers, poolCount, unequip, type LoadoutSlot } from '../loadout';
import { gearEffects, runeEffect } from '../loadoutText';
import { partyMembers, session } from '../session';
import { SMITH } from './serviceText';
import { ask, choose, clip, eachHero, heroName, infoPanelFor, say, type ServiceHost } from './serviceKit';

const SLOT_LABEL: Record<LoadoutSlot, string> = { gear: 'Gear', rune: 'Rune' };
const heldId = (h: HeroProgress, slot: LoadoutSlot): string | null => (slot === 'gear' ? h.gear : h.rune);

const pieceName = (slot: LoadoutSlot, id: string): string => (slot === 'gear' ? getGear(id).name : getRune(id).name);

/** What a piece does, as window lines: its name, one line per effect, then its description. */
function pieceLines(slot: LoadoutSlot, id: string): InfoLine[] {
  const c = campaign();
  if (slot === 'gear') {
    const g = c.gear[id];
    return [{ text: g.name, color: UiColor.gold }, ...gearEffects(g).map((text) => ({ text, color: UiColor.blue })), { text: g.description, color: UiColor.gray, gap: 3 }];
  }
  const r = c.runes[id];
  return [{ text: r.name, color: UiColor.gold }, { text: runeEffect(r), color: UiColor.blue }, { text: r.description, color: UiColor.gray, gap: 3 }];
}

export async function openBlacksmith(host: ServiceHost): Promise<void> {
  if (partyMembers().length === 0) return say(host, SMITH.nobody);
  await say(host, SMITH.greet);
  await eachHero(host, (hero) => fitHero(host, hero));
}

/** One hero: Gear, Rune, Done. */
async function fitHero(host: ServiceHost, hero: HeroProgress): Promise<void> {
  const panel = infoPanelFor(host, 3, heroName(hero));
  const slots: LoadoutSlot[] = ['gear', 'rune'];
  const info = (i: number) => {
    const slot = slots[i];
    if (!slot) return panel.show([{ text: `${heroName(hero)} is set.`, color: UiColor.gray }]);
    const id = heldId(hero, slot);
    if (id) return panel.show(pieceLines(slot, id));
    const n = offers(session, hero.id, slot).length;
    panel.show([
      { text: `No ${SLOT_LABEL[slot].toLowerCase()} fitted.`, color: UiColor.gray },
      { text: n ? `${n} to choose from.` : 'Nothing in the pack for this slot.', color: UiColor.gray },
    ]);
  };
  let cursor = 0;
  let note: string | null = null;
  for (;;) {
    const items: MenuItem[] = [
      ...slots.map((slot) => {
        const id = heldId(hero, slot);
        return { label: SLOT_LABEL[slot], detail: id ? clip(pieceName(slot, id), 24) : 'None' };
      }),
      { label: 'Done' },
    ];
    const r = await choose(host, items, { rows: 3, start: cursor, onHighlight: info, speak: note });
    note = null;
    if (r.index < 0 || r.index === slots.length) {
      r.menu.destroy();
      break;
    }
    cursor = r.index;
    r.menu.destroy();
    panel.setVisible(false); // the pack list brings its own read-out
    note = await pickPiece(host, hero, slots[r.index]);
    panel.setVisible(true);
  }
  panel.destroy();
}

/** The pack for one slot: Take off (when something is fitted), then every piece that can go on. */
/** Returns what the smith says once the slot screen is back showing the change, or null when nothing changed. */
async function pickPiece(host: ServiceHost, hero: HeroProgress, slot: LoadoutSlot): Promise<string | null> {
  const name = heroName(hero);
  let cursor = 0;
  for (;;) {
    const now = heldId(hero, slot);
    const list = offers(session, hero.id, slot);
    const rows = (now ? 1 : 0) + Math.max(1, list.length);
    const panel = infoPanelFor(host, rows, name);
    const items: MenuItem[] = [];
    if (now) items.push({ label: 'Take off', detail: clip(pieceName(slot, now), 24) });
    for (const o of list) {
      const copies = slot === 'rune' ? poolCount(session, 'rune', o.id) : 0;
      const detail = o.heldBy ? clip(heroName(partyMembers().find((h) => h.id === o.heldBy) as HeroProgress), 10) : copies > 1 ? `x${copies}` : '';
      items.push({ label: clip(pieceName(slot, o.id), 26), detail });
    }
    if (!items.length) items.push({ label: `(no ${SLOT_LABEL[slot].toLowerCase()} to fit)`, disabled: true });
    const offset = now ? 1 : 0;
    const info = (i: number) => {
      if (now && i === 0) return panel.show([{ text: `Take off ${pieceName(slot, now)}`, color: UiColor.gold }, { text: 'It goes back in the pack.', color: UiColor.gray, gap: 3 }]);
      const o = list[i - offset];
      if (!o) return panel.show([{ text: `Nothing in the pack fits ${name}'s ${SLOT_LABEL[slot].toLowerCase()} slot.`, color: UiColor.gray }]);
      const lines = pieceLines(slot, o.id);
      if (o.heldBy) lines.push({ text: `${heroName(partyMembers().find((h) => h.id === o.heldBy) as HeroProgress)} has it now. Taking it leaves them without.`, color: UiColor.orange, gap: 3 });
      panel.show(lines);
    };
    const r = await choose(host, items, { rows: Math.min(rows, 5), start: Math.min(cursor, items.length - 1), onHighlight: info });
    if (r.index < 0) {
      r.menu.destroy();
      panel.destroy();
      return null;
    }
    cursor = r.index;
    let note: string | null = null;
    if (now && r.index === 0) {
      const id = unequip(session, hero.id, slot) as string;
      note = SMITH.removed(pieceName(slot, id));
    } else if (list[r.index - offset]) {
      const o = list[r.index - offset];
      const from = o.heldBy ? partyMembers().find((h) => h.id === o.heldBy) : undefined;
      if (from) {
        panel.setVisible(false); // the question's choices open over the read-out's corner
        if ((await ask(host, SMITH.take(pieceName(slot, o.id), heroName(from)))) !== 0) {
          r.menu.destroy();
          panel.destroy();
          continue; // declined: the pack list again, cursor where it was
        }
      }
      const res = equip(session, hero.id, slot, o.id);
      if (res.ok) note = SMITH.fitted(name, pieceName(slot, o.id), { from: from ? heroName(from) : undefined, returned: res.returned ? pieceName(slot, res.returned) : undefined });
    }
    r.menu.destroy();
    panel.destroy();
    // A piece went on or off: back to the slot screen, which shows the new state while the smith says so.
    return note;
  }
}
