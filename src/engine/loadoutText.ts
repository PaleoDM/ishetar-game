/**
 * What the blacksmith's and relearner's windows say about a piece of gear, a rune or an ability, built from the
 * content's own fields so a new piece never needs a line written here. Pure.
 */
import { textOf } from './text';
import { getCondition, type AbilityDef, type GearDef, type RuneDef, type TraitDef } from '../campaign';

const cap = (s: string): string => s.charAt(0).toUpperCase() + s.slice(1);

/** One plain line for a trait (the same building blocks as architecture §3.6). A new trait kind fails to compile until it has a line. */
export function traitText(t: TraitDef): string {
  switch (t.kind) {
    case 'extra-action-if-stationary':
      return `+${t.actions} action on a turn you don't move`;
    case 'extra-turn':
      return `${t.slots} extra turn${t.slots === 1 ? '' : 's'} each round`;
    case 'immune':
      return `Immune: ${t.conditions.map((id) => getCondition(id).name).join(', ')}`;
    case 'move-cost':
      return `${cap(t.terrainKind)} ground costs ${t.cost} to enter`;
    case 'crit-range':
      return `Crits on ${t.min}-20`;
    case 'regenerate':
      return `Heals ${t.amount} HP each round until doused`;
    case 'first-attack-bonus':
      return textOf('menu.trait-first-attack-bonus', { amount: t.amount });
    case 'first-heal-bonus':
      return textOf('menu.trait-first-heal-bonus', { amount: t.amount });
    case 'first-save-bonus':
      return textOf('menu.trait-first-save-bonus', { amount: t.amount });
    case 'initiative-bonus':
      return textOf('menu.trait-initiative-bonus', { amount: t.amount });
    case 'first-kill-heal':
      return textOf('menu.trait-first-kill-heal', { amount: t.amount });
  }
}

/** What a piece of gear does: a line per trait. */
export const gearEffects = (g: GearDef): string[] => g.traits.map(traitText);

/** What a rune does: "+1 Attack". */
export const runeEffect = (r: RuneDef): string => `${r.amount >= 0 ? '+' : ''}${r.amount} ${cap(r.stat)}`; // a damage rune reads "+1 Damage"

const SHAPES: Record<AbilityDef['shape'], string> = {
  single: 'single target',
  cross: 'cross',
  diamond: 'big diamond',
  square: 'square',
  line: 'line',
  cone: 'cone',
  self: 'around self',
};

/** "Free" or "3 Mana" (the hero's own pool name; a hero with no pool has only free abilities). */
export const costText = (a: AbilityDef, pool: string): string => (a.cost > 0 ? `${a.cost} ${pool || 'MP'}` : 'Free');

/** The ability's verb, shape and reach on one line: "Damage, single target, range 4". */
export function abilityShape(a: AbilityDef): string {
  const reach = a.target === 'self' || a.range <= 0 ? '' : `, range ${a.range}`;
  return `${cap(a.verb)}, ${SHAPES[a.shape]}${reach}`;
}
