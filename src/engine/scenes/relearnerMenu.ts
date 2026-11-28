/**
 * THE RELEARNER (D-047, D-048, architecture §7.4 `service: "relearner"`): pick a hero, then a slot from 2 to 4, then
 * any ability the hero has learned. Slot 1 is the free attack and never moves. An ability already in another slot
 * trades places. The choice is stored as `HeroProgress.equipped`, which battles already read; the rules are
 * `assignSlot` and `slotChoices` in rules/units.ts. Messages are the NPC's, in the one text box (D-060).
 */
import { getAbility, getHero } from '../../campaign';
import { assignSlot, heroSlots, slotChoices, slotCountOf, type HeroProgress } from '../../rules';
import { UiColor, type InfoLine, type MenuItem } from '../../ui';
import { session } from '../session';
import { abilityShape, costText } from '../loadoutText';
import { RELEARNER } from './serviceText';
import { choose, clip, eachHero, heroName, infoPanelFor, poolName, say, type ServiceHost } from './serviceKit';

/** An ability as window lines: its name, its shape and reach, its cost, then what it does. */
function abilityLines(id: string, hero: HeroProgress): InfoLine[] {
  const a = getAbility(id);
  return [
    { text: a.name, color: UiColor.gold },
    { text: abilityShape(a), color: UiColor.blue },
    { text: `Cost: ${costText(a, poolName(hero))}`, color: UiColor.blue },
    { text: a.description, color: UiColor.gray, gap: 3 },
  ];
}

export async function openRelearner(host: ServiceHost): Promise<void> {
  if (session.party.length === 0) return say(host, RELEARNER.nobody);
  await say(host, RELEARNER.greet);
  await eachHero(host, (hero) => teach(host, hero));
}

/** One hero's slots: 1 to 4 and Done. */
async function teach(host: ServiceHost, hero: HeroProgress): Promise<void> {
  const def = getHero(hero.id);
  const count = slotCountOf(def, hero.level);
  if (count < 2) return say(host, RELEARNER.nothingYet(heroName(hero)));
  const panel = infoPanelFor(host, count + 1, heroName(hero));
  let cursor = 1;
  let note: string | null = null;
  for (;;) {
    const now = heroSlots(def, hero);
    const items: MenuItem[] = Array.from({ length: count }, (_, i) => {
      const id = now[i];
      if (!id) return { label: `${i + 1} (empty)` };
      const a = getAbility(id);
      return { label: `${i + 1} ${clip(a.name, 20)}`, detail: costText(a, poolName(hero)), disabled: i === 0 };
    });
    items.push({ label: 'Done' });
    const info = (i: number) => {
      const id = now[i];
      if (i >= count) return panel.show([{ text: `${heroName(hero)} is set.`, color: UiColor.gray }]);
      if (!id) return panel.show([{ text: 'Empty slot.', color: UiColor.gray }, { text: 'Pick an ability to fill it.', color: UiColor.gray }]);
      const lines = abilityLines(id, hero);
      if (i === 0) lines.push({ text: 'Slot 1 is always the free attack.', color: UiColor.orange });
      panel.show(lines);
    };
    const r = await choose(host, items, { rows: Math.min(count + 1, 5), start: cursor, onHighlight: info, speak: note });
    note = null;
    if (r.index < 0 || r.index === count) {
      r.menu.destroy();
      break;
    }
    cursor = r.index;
    r.menu.destroy();
    panel.setVisible(false); // the ability list brings its own read-out
    note = await fillSlot(host, hero, r.index);
    panel.setVisible(true);
  }
  panel.destroy();
}

/** The learned abilities that can go in one slot. Returns what the NPC says once the slot list shows the change, or null when nothing changed. */
async function fillSlot(host: ServiceHost, hero: HeroProgress, slot: number): Promise<string | null> {
  const def = getHero(hero.id);
  const now = heroSlots(def, hero);
  const list = slotChoices(def, hero, slot);
  const panel = infoPanelFor(host, Math.max(1, list.length), heroName(hero));
  const items: MenuItem[] = list.map((id) => {
    const a = getAbility(id);
    const at = now.indexOf(id);
    return { label: clip(at >= 0 ? `${a.name} (${at + 1})` : a.name, 26), detail: costText(a, poolName(hero)) };
  });
  const info = (i: number) => {
    const id = list[i];
    if (!id) return panel.show([{ text: 'Nothing else to put here.', color: UiColor.gray }]);
    const lines = abilityLines(id, hero);
    const at = now.indexOf(id);
    if (at >= 0) lines.push({ text: `Now in slot ${at + 1}. It trades places with ${getAbility(now[slot] ?? id).name}.`, color: UiColor.orange });
    panel.show(lines);
  };
  if (!items.length) items.push({ label: '(nothing else learned)', disabled: true });
  const r = await choose(host, items, { rows: Math.min(items.length, 5), onHighlight: info });
  r.menu.destroy();
  panel.destroy();
  const id = list[r.index];
  if (r.index < 0 || !id) return null;
  const next = assignSlot(def, hero, slot, id);
  if (!next) return null;
  const old = now[slot];
  const traded = now.indexOf(id) >= 0;
  hero.equipped = next;
  const name = getAbility(id).name;
  if (!old) return RELEARNER.filled(name, slot + 1);
  if (traded) return RELEARNER.traded(name, getAbility(old).name);
  return RELEARNER.replaced(name, getAbility(old).name, slot + 1);
}
