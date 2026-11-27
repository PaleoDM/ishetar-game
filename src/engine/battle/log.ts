/** Accumulates what happened in a battle for the end-of-battle lines (promoted from the prototype). */
import type { ActionResult, Drop, LevelUpInfo } from '../../rules';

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

  /** Message-box lines for the end of the battle, in order. */
  resultLines(outcome: 'victory' | 'defeat', partyName: string, drops: Drop[], itemName: (id: string) => string): string[] {
    const out: string[] = [outcome === 'victory' ? 'Victory!' : `${partyName} ${/ and |,/.test(partyName) ? 'have' : 'has'} fallen...`];
    for (const { name, total } of this.xp.values()) if (total > 0) out.push(`${name} gained ${total} XP.`);
    for (const l of this.levelUps) {
      const g = l.gains;
      const parts = [`HP+${g.maxHp}`, `MP+${g.maxMana}`, g.attack ? `ATK+${g.attack}` : '', g.defense ? `DEF+${g.defense}` : '', g.magic ? `MAG+${g.magic}` : '', g.resilience ? `RES+${g.resilience}` : '', g.speed ? `SPD+${g.speed}` : ''].filter(Boolean);
      out.push(`${l.name} is now level ${l.to}! ${parts.join(' ')}`);
    }
    if (outcome === 'victory') {
      for (const d of drops) {
        const n = itemName(d.itemId);
        out.push(`Found ${/^[aeiou]/i.test(n) ? 'an' : 'a'} ${n}.`);
      }
    } else out.push('The XP earned is kept.');
    return out;
  }
}
