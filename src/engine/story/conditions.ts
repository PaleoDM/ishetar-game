/** Story conditions (docs/architecture.md §7.3). Pure: evaluated against the session. */
import type { Condition } from '../../campaign';
import type { Session } from '../session';

export function evalCondition(c: Condition, s: Pick<Session, 'flags' | 'vars' | 'bag' | 'party' | 'guest'> & { leader?: string; chapter?: number }): boolean {
  if ('flag' in c) return !!s.flags[c.flag];
  if ('notFlag' in c) return !s.flags[c.notFlag];
  if ('var' in c) {
    const v = s.vars[c.var] ?? 0;
    if (c.eq !== undefined && v !== c.eq) return false;
    if (c.gte !== undefined && v < c.gte) return false;
    if (c.lte !== undefined && v > c.lte) return false;
    return true;
  }
  if ('item' in c) return (s.bag[c.item] ?? 0) >= c.atLeast;
  if ('inParty' in c) return s.party.some((h) => h.id === c.inParty) || s.guest?.id === c.inParty;
  if ('leader' in c) return (s.leader || s.party[0]?.id) === c.leader;
  if ('guestHasGear' in c) return !!(s.guest?.gear || s.guest?.rune);
  if ('chapterAtLeast' in c) return (s.chapter ?? 1) >= c.chapterAtLeast;
  if ('all' in c) return c.all.every((x) => evalCondition(x, s));
  if ('any' in c) return c.any.some((x) => evalCondition(x, s));
  if ('not' in c) return !evalCondition(c.not, s);
  return false;
}
