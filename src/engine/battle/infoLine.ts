import type { Unit } from '../../rules';
import { textOf } from '../text';

/** The battle info line for a hero: a hero with no mana pool shows no MP, not "0/0MP" (note 53). */
export function heroInfoLine(u: Pick<Unit, 'name' | 'level' | 'mana' | 'maxMana'>, hp: string): string {
  return u.maxMana > 0
    ? textOf('battle.info-hero', { name: u.name, level: u.level, hp, mana: `${u.mana}/${u.maxMana}` })
    : textOf('battle.info-hero-nomp', { name: u.name, level: u.level, hp });
}
