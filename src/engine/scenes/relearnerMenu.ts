/**
 * THE RELEARNER (D-047, D-048, architecture §7.4 `service: "relearner"`): pick a hero, then a slot from 2 to 4, then
 * any ability the hero has learned. Slot 1 is the free attack and never moves. An ability already in another slot
 * trades places. The choice is stored as `HeroProgress.equipped`, which battles already read; the rules are
 * `assignSlot` and `slotChoices` in rules/units.ts. Messages are the NPC's, in the one text box (D-060).
 * The ability under the cursor shows the shared ability card (playtest note 4), with what choosing it would do here under it.
 */
import { campaign, getAbility, getHero } from '../../campaign';
import { assignSlot, heroSlots, slotChoices, slotCountOf, type HeroProgress } from '../../rules';
import { Menu, UI_DEPTH, type MenuItem } from '../../ui';
import { session } from '../session';
import { textOf } from '../text';
import { abilityCard, abilitySummary } from '../ui/abilityText';
import { statsAt } from '../ui/heroStatus';
import { AbilityCard, cardHeight, type CardShowOptions } from '../ui/AbilityCard';
import { RELEARNER } from './serviceText';
import { LIST_ROWS, LIST_W, LIST_X, LIST_Y, choose, clip, eachHero, heroName, poolName, say, type ServiceHost } from './serviceKit';

/** The text box starts at y 168; the card keeps clear of it. */
const CARD_BOTTOM = 164;

/** The card under a list of `rows` rows, with the hero's name in its corner. */
function cardUnder(host: ServiceHost, rows: number): AbilityCard {
  const y = LIST_Y + Math.min(rows, LIST_ROWS) * Menu.ROW_H + 12 + 4;
  return new AbilityCard(host.scene, LIST_X, y, LIST_W, UI_DEPTH + 5);
}

/** Show an ability on the card, with its title when there is room for it, and a footer line about this slot. */
function showAbility(card: AbilityCard, id: string, hero: HeroProgress, footer?: string): void {
  const m = abilityCard(getAbility(id), campaign(), { pool: poolName(hero), level: hero.level, stats: statsAt(getHero(hero.id), hero.level) });
  const room = CARD_BOTTOM - card.y;
  const full: CardShowOptions = { tag: heroName(hero), footer };
  card.show(m, cardHeight(m, card.w, full) <= room ? full : { ...full, title: false });
}

const costOf = (id: string, hero: HeroProgress): string => abilitySummary(getAbility(id), campaign(), { pool: poolName(hero) }).cost;

export async function openRelearner(host: ServiceHost): Promise<void> {
  if (session.party.length === 0) return say(host, RELEARNER.nobody);
  await eachHero(host, (hero) => teach(host, hero));
}

/** One hero's slots: 1 to 4 and Done. */
async function teach(host: ServiceHost, hero: HeroProgress): Promise<void> {
  const def = getHero(hero.id);
  const count = slotCountOf(def, hero.level);
  if (count < 2) return say(host, RELEARNER.nothingYet(heroName(hero)));
  const card = cardUnder(host, count + 1);
  let cursor = 1;
  let note: string | null = null;
  for (;;) {
    const now = heroSlots(def, hero);
    const items: MenuItem[] = Array.from({ length: count }, (_, i) => {
      const id = now[i];
      if (!id) return { label: textOf('relearn.empty-slot', { n: i + 1 }) };
      return { label: `${i + 1} ${clip(getAbility(id).name, 20)}`, detail: costOf(id, hero), disabled: i === 0 };
    });
    items.push({ label: textOf('relearn.done') });
    const info = (i: number) => {
      const id = now[i];
      if (i >= count) return card.showMessage([{ text: textOf('relearn.is-set', { name: heroName(hero) }) }], { tag: heroName(hero) });
      if (!id) return card.showMessage([{ text: textOf('relearn.empty') }, { text: textOf('relearn.pick') }], { tag: heroName(hero) });
      showAbility(card, id, hero, i === 0 ? textOf('relearn.slot1') : undefined);
    };
    const r = await choose(host, items, { rows: Math.min(count + 1, 5), start: cursor, onHighlight: info, speak: note });
    note = null;
    if (r.index < 0 || r.index === count) {
      r.menu.destroy();
      break;
    }
    cursor = r.index;
    r.menu.destroy();
    card.setVisible(false); // the ability list brings its own card
    note = await fillSlot(host, hero, r.index);
    card.setVisible(true);
  }
  card.destroy();
}

/** The learned abilities that can go in one slot. Returns what the NPC says once the slot list shows the change, or null when nothing changed. */
async function fillSlot(host: ServiceHost, hero: HeroProgress, slot: number): Promise<string | null> {
  const def = getHero(hero.id);
  const now = heroSlots(def, hero);
  const list = slotChoices(def, hero, slot);
  const card = cardUnder(host, Math.max(1, list.length));
  const items: MenuItem[] = list.map((id) => {
    const a = getAbility(id);
    const at = now.indexOf(id);
    return { label: clip(at >= 0 ? textOf('relearn.in-slot', { name: a.name, n: at + 1 }) : a.name, 26), detail: costOf(id, hero) };
  });
  const info = (i: number) => {
    const id = list[i];
    if (!id) return card.showMessage([{ text: textOf('relearn.nothing') }], { tag: heroName(hero) });
    const at = now.indexOf(id);
    showAbility(card, id, hero, at >= 0 ? textOf('relearn.trades', { n: at + 1, name: getAbility(now[slot] ?? id).name }) : undefined);
  };
  if (!items.length) items.push({ label: textOf('relearn.none-learned'), disabled: true });
  const r = await choose(host, items, { rows: Math.min(items.length, 5), onHighlight: info });
  r.menu.destroy();
  card.destroy();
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
