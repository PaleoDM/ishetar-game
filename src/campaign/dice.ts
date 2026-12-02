import type { AbilityDef, DiceSpec, StatKey } from './types';

/**
 * Parse "1d8", "4+1d4", "2d6+3", "10" into a DiceSpec. Content files write dice as strings;
 * the compiler parses them once. (Promoted from the prototype's rules/dice.ts `dice()`.)
 * Mixed die sizes and negative dice are rejected: every damage roll is fixed + NdS.
 */
export function parseDice(input: string | DiceSpec): DiceSpec {
  if (typeof input !== 'string') return { ...input };
  const s = input.replace(/\s+/g, '').toLowerCase();
  const terms = s.match(/[+-]?[^+-]+/g);
  if (!s || !terms || terms.join('') !== s) throw new Error(`bad dice "${input}"`);
  let fixed = 0;
  let count = 0;
  let sides = 0;
  for (const t of terms) {
    const sign = t.startsWith('-') ? -1 : 1;
    const body = t.replace(/^[+-]/, '');
    const m = /^(\d*)d(\d+)$/.exec(body);
    if (m) {
      const sd = Number(m[2]);
      if (sign < 0 || (sides && sides !== sd)) throw new Error(`unsupported dice "${input}"`);
      count += m[1] === '' ? 1 : Number(m[1]);
      sides = sd;
    } else if (/^\d+$/.test(body)) fixed += sign * Number(body);
    else throw new Error(`bad dice "${input}"`);
  }
  return { fixed, count, sides };
}

/** True if the string parses as dice. */
export function isDice(input: string): boolean {
  try {
    parseDice(input);
    return true;
  } catch {
    return false;
  }
}

/**
 * An ability's heal for its caster (D-253). A heal that grows (`healPerLevel`) rolls its dice once per caster level and adds the
 * caster's stat, the stat itself (buffs and debuffs on the caster don't count). Any other heal is as written.
 */
export function abilityHeal(a: Pick<AbilityDef, 'heal' | 'healPerLevel'>, level: number, stats?: Partial<Record<StatKey, number>>): DiceSpec | undefined {
  if (!a.heal) return undefined;
  const g = a.healPerLevel;
  if (!g) return { ...a.heal };
  const lv = Math.max(1, Math.floor(level));
  return { count: a.heal.count * lv, sides: a.heal.sides, fixed: a.heal.fixed * lv + (g.plus ? (stats?.[g.plus] ?? 0) : 0) };
}
