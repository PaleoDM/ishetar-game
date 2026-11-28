/**
 * Battle message lines for the one box (D-060, D-061). Promoted from the prototype; reads names
 * from content. Whatever a cutaway already showed is left out of the map's lines.
 */
import { getAbility, getCondition, getItem, getZone } from '../../campaign';
import type { ActionResult, TargetResult } from '../../rules';

/** Greedy word wrap for the fixed-width font (explicit line breaks, so typewriter text never reflows). */
export function wrapLines(text: string, perLine: number): string[] {
  const out: string[] = [];
  let line = '';
  for (let word of text.split(' ')) {
    while (word.length > perLine) {
      if (line) {
        out.push(line);
        line = '';
      }
      out.push(word.slice(0, perLine));
      word = word.slice(perLine);
    }
    if (!line) line = word;
    else if (line.length + 1 + word.length <= perLine) line += ' ' + word;
    else {
      out.push(line);
      line = word;
    }
  }
  if (line) out.push(line);
  return out.length ? out : [''];
}

/** Cut to `max` characters, ending in "." when shortened. */
export function fit(text: string, max: number): string {
  return text.length <= max ? text : `${text.slice(0, Math.max(0, max - 1))}.`;
}

const condName = (id: string) => getCondition(id).name;
const turnsText = (n: number) => `${n} turn${n === 1 ? '' : 's'}`;

/** Lines for one target's result (also used for zone hits, which never have a cutaway). */
export function targetLines(actorName: string, t: TargetResult): string[] {
  const n = t.name;
  const out: string[] = [];
  switch (t.outcome) {
    case 'hit':
      out.push(`${n} took ${t.damage} damage.`);
      break;
    case 'crit':
      out.push(`Critical hit! ${n} took ${t.damage} damage!`);
      break;
    case 'miss':
      out.push(t.roll?.autoMiss ? `${actorName} fumbled. The attack missed ${n}.` : `The attack missed ${n}.`);
      break;
    case 'fail':
      out.push(t.damage > 0 ? `${n} failed the save and took ${t.damage} damage.` : `${n} failed the save.`);
      break;
    case 'saved':
      out.push(t.damage > 0 ? `${n} resisted, taking only ${t.damage} damage.` : `${n} resisted.`);
      break;
    case 'heal':
      out.push(t.healed > 0 ? `${n} recovered ${t.healed} HP.` : `${n} is already healthy.`);
      if (t.revived) out.push(`${n} is back on their feet!`);
      break;
    case 'douse':
      out.push(`${n} can no longer regenerate.`);
      break;
    case 'restore':
      if (t.manaRestored > 0) out.push(`${n} recovered ${t.manaRestored} MP.`);
      else if (!t.conditionsRemoved.length) out.push(`${n} has nothing to restore.`);
      break;
    default:
      if (t.damage > 0) out.push(`${n} took ${t.damage} damage.`);
      break;
  }
  for (const id of t.conditionsRemoved) out.push(`${n} is no longer ${condName(id)}.`);
  for (const id of t.conditionsEnded) out.push(`${n}'s ${condName(id)} ended.`);
  for (const c of t.conditionsApplied) out.push(`${n} is ${condName(c.id)} for ${turnsText(c.turns)}.`);
  for (const id of t.conditionsCancelled) out.push(`${n} shrugged off ${condName(id)}.`);
  if (t.knockedOut) out.push(`${n} was knocked out!`);
  return out;
}

export function xpLines(xp: { unitId: string; amount: number }[], nameOf: (id: string) => string): string[] {
  const per = new Map<string, number>();
  for (const a of xp) per.set(a.unitId, (per.get(a.unitId) ?? 0) + a.amount);
  return [...per].filter(([, n]) => n > 0).map(([id, n]) => `${nameOf(id)} gained ${n} XP.`);
}

export function levelUpLines(r: Pick<ActionResult, 'levelUps'>): string[] {
  const out: string[] = [];
  for (const l of r.levelUps) {
    out.push(`${l.name} reached level ${l.to}!`);
    const g = l.gains;
    out.push([`HP+${g.maxHp}`, `MP+${g.maxMana}`, g.attack ? `ATK+${g.attack}` : '', g.defense ? `DEF+${g.defense}` : '', g.magic ? `MAG+${g.magic}` : '', g.resilience ? `RES+${g.resilience}` : '', g.speed ? `SPD+${g.speed}` : ''].filter(Boolean).join(' '));
    for (const a of l.learned) out.push(`${l.name} learned ${getAbility(a).name}!`);
  }
  return out;
}

/**
 * Map message lines for an action. Whatever a cutaway already showed is left out:
 * `shown` = targets a cutaway played (their roll, damage, conditions, KO and heal results are in it),
 * `xpShown` = the cutaway also carried the action's XP. Level-ups stay as map lines.
 */
export function messagesFor(r: ActionResult, nameOf: (id: string) => string, shown: Set<string> = new Set(), xpShown = false): string[] {
  if (!r.ok || r.action.type === 'wait') return [];
  const out: string[] = [];
  const rest = r.targets.filter((t) => !shown.has(t.unitId));
  if (rest.length > 0 || r.targets.length === 0) {
    if (r.itemId) out.push(`${r.actorName} used ${getItem(r.itemId).name}.`);
    else if (r.abilityId) out.push(`${r.actorName} used ${getAbility(r.abilityId).name}!`);
  }
  if (r.zonePlaced) out.push(`${getZone(r.zonePlaced.zoneId).name} covers the ground for ${turnsText(r.zonePlaced.turns)}.`);
  for (const t of rest) {
    if (t.roll) out.push(`${t.name}: ${t.roll.text}`);
    out.push(...targetLines(r.actorName, t));
  }
  for (const id of r.userLost) out.push(`${r.actorName} is no longer ${condName(id)}.`);
  for (const c of r.userGained) out.push(`${r.actorName} is ${condName(c.id)} for ${turnsText(c.turns)}.`);
  if (!xpShown) out.push(...xpLines(r.xp, nameOf));
  out.push(...levelUpLines(r));
  return out;
}
