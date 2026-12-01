/** Accumulates what happened in a battle for the end-of-battle lines (promoted from the prototype). */
import { getAbility } from '../../campaign';
import { type ActionResult, type Drop, type LevelUpInfo, dropName } from '../../rules';
import { textOf } from '../text';

export class BattleLog {
  xp = new Map<string, { name: string; total: number }>();
  levelUps: LevelUpInfo[] = [];
  lines: string[] = [];

  add(r: ActionResult, nameOf: (id: string) => string): void {
    if (r.summary) this.lines.push(r.summary);
    for (const a of r.xp) this.addXp(a.unitId, nameOf(a.unitId), a.amount);
    this.levelUps.push(...r.levelUps);
  }

  addXp(id: string, name: string, amount: number): void {
    const cur = this.xp.get(id) ?? { name, total: 0 };
    cur.total += amount;
    this.xp.set(id, cur);
  }

  /** Message-box lines for the end of the battle, in order: XP, then the levels it bought (D-208), then what dropped. */
  resultLines(outcome: 'victory' | 'defeat' | 'left', partyName: string, drops: Drop[]): string[] {
    const many = / and |,/.test(partyName);
    const head = outcome === 'victory' ? 'battle.victory' : outcome === 'left' ? (many ? 'battle.left-many' : 'battle.left-one') : many ? 'battle.fallen-many' : 'battle.fallen-one';
    const out: string[] = [textOf(head, { party: partyName })];
    for (const { name, total } of this.xp.values()) if (total > 0) out.push(textOf('battle.xp-total', { name, xp: total }));
    for (const l of this.levelUps) {
      const g = l.gains;
      const parts = [`HP+${g.maxHp}`, `MP+${g.maxMana}`, g.attack ? `ATK+${g.attack}` : '', g.defense ? `DEF+${g.defense}` : '', g.magic ? `MAG+${g.magic}` : '', g.resilience ? `RES+${g.resilience}` : '', g.speed ? `SPD+${g.speed}` : ''].filter(Boolean);
      out.push(textOf('battle.level-now', { name: l.name, level: l.to, gains: parts.join(' ') }));
      for (const a of l.learned) out.push(textOf('battle.learned', { name: l.name, ability: getAbility(a).name }));
    }
    if (outcome === 'victory') {
      for (const d of drops) {
        const n = dropName(d);
        out.push(textOf(/^[aeiou]/i.test(n) ? 'battle.found-an' : 'battle.found-a', { item: n }));
      }
    } else out.push(textOf('battle.xp-kept'));
    return out;
  }
}
