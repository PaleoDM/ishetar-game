/**
 * Battle message lines for the one box (D-060, D-061). Promoted from the prototype; reads names
 * from content. Whatever a cutaway already showed is left out of the map's lines.
 */
import { getAbility, getCondition, getGear, getItem, getZone, isUntilBroken } from '../../campaign';
import type { ActionResult, TargetResult } from '../../rules';
import { textOf } from '../text';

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
const turnsText = (n: number) => textOf(n === 1 ? 'battle.turns-one' : 'battle.turns-many', { n });
/** A condition landing: "for 3 turns", or, for one that lasts until something breaks it (Hidden, Exposed), no count at all. */
const condKey = (turns: number) => (isUntilBroken(turns) ? 'battle.cond-applied-until' : 'battle.cond-applied');

/** Lines for one target's result (also used for zone hits, which never have a cutaway). */
export function targetLines(actorName: string, t: TargetResult): string[] {
  const name = t.name;
  const out: string[] = [];
  const say = (id: string, v: Record<string, string | number> = {}) => out.push(textOf(id, { name, ...v }));
  switch (t.outcome) {
    case 'hit':
      say('battle.hit', { damage: t.damage });
      break;
    case 'crit':
      say('battle.crit', { damage: t.damage });
      break;
    case 'miss':
      say(t.roll?.autoMiss ? 'battle.miss-fumble' : 'battle.miss', { actor: actorName });
      break;
    case 'fail':
      say(t.damage > 0 ? 'battle.fail-damage' : 'battle.fail', { damage: t.damage });
      break;
    case 'saved':
      say(t.damage > 0 ? 'battle.saved-damage' : 'battle.saved', { damage: t.damage });
      break;
    case 'heal':
      if (t.healed > 0) say('battle.heal', { healed: t.healed });
      else say('battle.heal-full');
      if (t.revived) say('battle.revived');
      break;
    case 'douse':
      say('battle.douse');
      break;
    case 'restore':
      if (t.manaRestored > 0) say('battle.mana', { mana: t.manaRestored });
      else if (!t.conditionsRemoved.length) say('battle.restore-none');
      break;
    default:
      if (t.damage > 0) say('battle.hit', { damage: t.damage });
      break;
  }
  for (const id of t.conditionsRemoved) say('battle.cond-removed', { condition: condName(id) });
  for (const id of t.conditionsEnded) say('battle.cond-ended', { condition: condName(id) });
  for (const c of t.conditionsApplied) say(condKey(c.turns), { condition: condName(c.id), turns: turnsText(c.turns) });
  for (const id of t.conditionsCancelled) say('battle.cond-shrugged', { condition: condName(id) });
  if (t.knockedOut) say('battle.knocked-out');
  return out;
}

/** One line per hero, with every gain and its reason: "Vicas: +5 hit +4 Ki +5 kill XP" (D-207). */
export function xpLines(xp: { unitId: string; amount: number; label: string; ahead?: boolean }[], nameOf: (id: string) => string): string[] {
  const per = new Map<string, string[]>();
  const ahead = new Set<string>();
  for (const a of xp) {
    if (a.amount <= 0) continue;
    per.set(a.unitId, [...(per.get(a.unitId) ?? []), `+${a.amount} ${a.label}`]);
    if (a.ahead) ahead.add(a.unitId);
  }
  // A hero ahead of the party earns less (D-238): its line says so, so the smaller number never looks like a mistake.
  return [...per].map(([id, gains]) => textOf('battle.xp', { name: nameOf(id), gains: gains.join(' ') }) + (ahead.has(id) ? ` ${textOf('battle.xp-ahead')}` : ''));
}

/** Once-a-battle gear that took effect (Ambusher's Ring, Healer's Pendant, Wardstone, Bloodstone). */
export function gearLines(r: Pick<ActionResult, 'gear'>, nameOf: (id: string) => string): string[] {
  return r.gear.map((p) => textOf(`battle.gear-${p.kind}`, { name: nameOf(p.unitId), gear: getGear(p.gearId).name, amount: p.amount }));
}

export function levelUpLines(r: Pick<ActionResult, 'levelUps'>): string[] {
  const out: string[] = [];
  for (const l of r.levelUps) {
    out.push(textOf('battle.level-up', { name: l.name, level: l.to }));
    const g = l.gains;
    out.push([`HP+${g.maxHp}`, `MP+${g.maxMana}`, g.attack ? `ATK+${g.attack}` : '', g.defense ? `DEF+${g.defense}` : '', g.magic ? `MAG+${g.magic}` : '', g.resilience ? `RES+${g.resilience}` : '', g.speed ? `SPD+${g.speed}` : ''].filter(Boolean).join(' '));
    for (const a of l.learned) out.push(textOf('battle.learned', { name: l.name, ability: getAbility(a).name }));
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
    if (r.itemId) out.push(textOf('battle.used-item', { actor: r.actorName, item: getItem(r.itemId).name }));
    else if (r.abilityId) out.push(textOf('battle.used-ability', { actor: r.actorName, ability: getAbility(r.abilityId).name }));
  }
  if (r.zonePlaced) out.push(textOf('battle.zone-covers', { zone: getZone(r.zonePlaced.zoneId).name, turns: turnsText(r.zonePlaced.turns) }));
  for (const t of rest) {
    if (t.roll) out.push(`${t.name}: ${t.roll.text}`);
    out.push(...targetLines(r.actorName, t));
  }
  for (const id of r.userLost) out.push(textOf('battle.cond-removed', { name: r.actorName, condition: condName(id) }));
  for (const c of r.userGained) out.push(textOf(condKey(c.turns), { name: r.actorName, condition: condName(c.id), turns: turnsText(c.turns) }));
  out.push(...gearLines(r, nameOf));
  if (!xpShown) out.push(...xpLines(r.xp, nameOf));
  out.push(...levelUpLines(r));
  return out;
}
