/**
 * Battle -> cutaway glue: builds a CutawayRequest from a resolved action, resolving every name and
 * texture from content through the art catalog, and plays it per the contract.
 */
import type Phaser from 'phaser';
import { campaign, getAbility, getCondition, getItem, getZone } from '../../campaign';
import type { ActionResult, BattleState, TargetResult, Unit } from '../../rules';
import { backdropArt, battleKey, characterArt, conditionIconKey, fxArt, unitArt } from '../art';
import { CUTAWAY_DONE, type CutawayCombatant, type CutawayRequest } from '../scenes/cutawayContract';
import { SceneKey } from '../scenes/keys';
import { textOf } from '../text';
import { turnsText } from './messages';

export function combatantFor(u: Pick<Unit, 'name' | 'kind' | 'defId' | 'side' | 'maxHp'>, hpBefore: number, hpAfter: number): CutawayCombatant {
  const art = unitArt(u.kind, u.defId);
  return { name: u.name, battleKey: battleKey(art), body: characterArt(art).body, side: u.side, hpBefore, hpAfter, maxHp: u.maxHp };
}

function resultText(t: TargetResult): string {
  switch (t.outcome) {
    case 'crit':
      return 'CRITICAL!';
    case 'hit':
      return 'HIT!';
    case 'miss':
      return t.roll?.autoMiss ? 'MISS (natural 1)' : 'MISS';
    case 'saved':
      return 'SAVED: half damage';
    case 'fail':
      return 'FAILED SAVE';
    default:
      return '';
  }
}

const conditionOf = (t: TargetResult): CutawayRequest['outcome']['condition'] => {
  const c = t.conditionsApplied[0];
  return c ? { name: getCondition(c.id).name, turns: c.turns, iconKey: conditionIconKey(c.id) } : undefined;
};

/** Heals, buffs, restores and items: kind 'support'. Left and right are the same unit (one figure). */
function supportCutaway(s: BattleState, r: ActionResult, t: TargetResult): CutawayRequest | null {
  const target = s.units.find((u) => u.id === t.unitId);
  if (!target) return null;
  const name = r.abilityId ? getAbility(r.abilityId).name : r.itemId ? getItem(r.itemId).name : '';
  const cond = conditionOf(t);
  let headline = '';
  if (t.outcome === 'heal') headline = t.revived ? `REVIVED +${t.healed} HP` : `+${t.healed} HP`;
  else if (t.outcome === 'restore') headline = t.manaRestored ? `+${t.manaRestored} MP` : t.conditionsRemoved.length ? 'CURED' : 'NO EFFECT';
  // a buff that only places a zone (Spirit Guardians) is headed by the zone's name
  else headline = cond ? cond.name.toUpperCase() : r.zonePlaced ? getZone(r.zonePlaced.zoneId).name.toUpperCase() : 'NO EFFECT';
  const c = combatantFor(target, t.hpBefore, t.hpAfter);
  // The caster casts; an ally it helps stands opposite and takes the effect (playtest note 63). On itself, it stands alone.
  const actor = s.units.find((u) => u.id === r.actorId);
  const other = actor && actor.id !== target.id ? combatantFor(actor, actor.hp, actor.hp) : null;
  const casterLeft = !actor || actor.side === 'hero';
  return {
    left: other ? (casterLeft ? other : c) : c,
    right: other ? (casterLeft ? c : other) : { ...c },
    attackerSide: casterLeft ? 'left' : 'right',
    // the ability's own effect when it has one; a buff with none (fx "none") is as it always was
    ability: { name, kind: 'support', fx: r.fx ? fxArt(r.fx) : null },
    outcome: { rollText: '', resultText: headline, damage: 0, crit: false, missed: false, manaRestored: t.manaRestored || undefined, condition: cond, conditionsRemoved: t.conditionsRemoved.length ? t.conditionsRemoved.map((id) => getCondition(id).name) : undefined, zoneText: r.zonePlaced ? textOf('battle.zone-covers', { zone: getZone(r.zonePlaced.zoneId).name, turns: turnsText(r.zonePlaced.turns) }) : undefined },
    backdrop: backdropArt(s.backdrop),
  };
}

/**
 * One cutaway request for an action against one target, or null when there is no hero-vs-monster
 * exchange to show (friendly fire, zone placement). Left is the hero side, right the monster side.
 */
export function cutawayFor(s: BattleState, r: ActionResult, t: TargetResult): CutawayRequest | null {
  if (!r.ok) return null;
  if (!t.roll && (t.outcome === 'heal' || t.outcome === 'restore' || t.outcome === 'buff')) return supportCutaway(s, r, t);
  if (!r.abilityId) return null;
  const ability = getAbility(r.abilityId);
  // An ability that never rolls but deals damage (Magic Missile, D-461) still plays its exchange: it always hits, so no roll line.
  const sureHit = !t.roll && ability.roll === 'none' && t.damage > 0;
  if (!t.roll && !sureHit) return null;
  const actor = s.units.find((u) => u.id === r.actorId);
  const target = s.units.find((u) => u.id === t.unitId);
  if (!actor || !target || actor.side === target.side) return null;
  const heroAttacks = actor.side === 'hero';
  const hero = heroAttacks ? actor : target;
  const monster = heroAttacks ? target : actor;
  const actorHp = actor.hp; // the attacker's HP does not change in a damaging exchange
  const left = heroAttacks ? combatantFor(hero, actorHp, actorHp) : combatantFor(hero, t.hpBefore, t.hpAfter);
  const right = heroAttacks ? combatantFor(monster, t.hpBefore, t.hpAfter) : combatantFor(monster, actorHp, actorHp);
  return {
    left,
    right,
    attackerSide: heroAttacks ? 'left' : 'right',
    // a sure hit plays as an attack when it's the free attack (cost 0), else as a spell
    ability: { name: ability.name, kind: t.roll ? (t.roll.kind === 'attack' ? 'attack' : 'spell') : ability.cost === 0 ? 'attack' : 'spell', fx: fxArt(r.fx) },
    outcome: {
      rollText: t.roll?.text ?? '',
      resultText: resultText(t),
      damage: t.damage,
      crit: t.outcome === 'crit',
      missed: t.outcome === 'miss',
      saved: t.outcome === 'saved',
      condition: conditionOf(t),
    },
    backdrop: backdropArt(s.backdrop),
  };
}

/**
 * Play a cutaway per the contract: pause the battle scene, launch the cutaway, resume when
 * CUTAWAY_DONE arrives. A guard resumes anyway if the cutaway never starts (it never times out
 * once running: it waits on the player, D-061 press to advance).
 */
export function playCutaway(scene: Phaser.Scene, req: CutawayRequest): Promise<void> {
  return new Promise((resolve) => {
    const events = scene.game.events;
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      window.clearTimeout(guard);
      events.off(CUTAWAY_DONE, finish);
      if (scene.scene.isActive(SceneKey.Cutaway) || scene.scene.isPaused(SceneKey.Cutaway)) scene.scene.stop(SceneKey.Cutaway);
      scene.scene.resume();
      resolve();
    };
    const guard = window.setTimeout(() => {
      if (!scene.scene.isActive(SceneKey.Cutaway)) finish();
    }, 1000);
    events.once(CUTAWAY_DONE, finish);
    scene.scene.pause();
    scene.scene.launch(SceneKey.Cutaway, req);
  });
}

/**
 * Demo requests for ?scene=cutaway with no battle: built from the active campaign (its first hero
 * and first two monsters), so the dev playlist works for any campaign.
 */
export function demoCutaways(): { caption: string; req: CutawayRequest }[] {
  const c = campaign();
  const heroId = c.manifest.start.party[0].hero;
  const hero = c.heroes[heroId];
  const mons = Object.values(c.monsters).slice(0, 2);
  const m1 = mons[0];
  const m2 = mons[1] ?? mons[0];
  const enc = Object.values(c.encounters)[0];
  const bd = backdropArt(enc?.backdrop ?? Object.keys(c.encounters)[0]);
  const row = hero.growth[Math.min(2, hero.growth.length - 1)];
  const H = (hp: number, after = hp): CutawayCombatant => ({ ...combatantFor({ name: hero.name, kind: 'hero', defId: hero.id, side: 'hero', maxHp: row.maxHp }, hp, after) });
  const M = (m: typeof m1, hp: number, after = hp): CutawayCombatant => combatantFor({ name: m.name, kind: 'monster', defId: m.id, side: 'enemy', maxHp: m.stats.maxHp }, hp, after);
  const abilities = hero.learnset.map((l) => c.abilities[l.abilityId]);
  const attack = abilities.find((a) => a.roll === 'attack') ?? abilities[0];
  const spell = abilities.find((a) => a.roll === 'save') ?? attack;
  const buff = abilities.find((a) => a.verb === 'buff');
  const mAttack = c.abilities[m1.abilities[0]];
  const mSpell = m2.abilities.map((id) => c.abilities[id]).find((a) => a.roll === 'save') ?? mAttack;
  const out = (o: Partial<CutawayRequest['outcome']> & { rollText: string; resultText: string }): CutawayRequest['outcome'] => ({ damage: 0, crit: false, missed: false, ...o });
  const ab = (a: typeof attack, kind: CutawayRequest['ability']['kind']) => ({ name: a.name, kind, fx: fxArt(a.fx) });
  const hp = row.maxHp;
  const list: { caption: string; req: CutawayRequest }[] = [
    { caption: 'Attack hit', req: { left: H(hp), right: M(m1, m1.stats.maxHp, m1.stats.maxHp - 6), attackerSide: 'left', ability: ab(attack, 'attack'), outcome: out({ rollText: `d20 14 +${row.attack} = ${14 + row.attack} vs DEF ${m1.stats.defense}`, resultText: 'HIT!', damage: 6 }), backdrop: bd } },
    { caption: 'Attack crit', req: { left: H(hp), right: M(m1, m1.stats.maxHp, 2), attackerSide: 'left', ability: ab(attack, 'attack'), outcome: out({ rollText: `d20 20 +${row.attack} = ${20 + row.attack} vs DEF ${m1.stats.defense}`, resultText: 'CRITICAL!', damage: m1.stats.maxHp - 2, crit: true }), backdrop: bd } },
    { caption: 'Miss', req: { left: H(hp), right: M(m2, m2.stats.maxHp), attackerSide: 'left', ability: ab(attack, 'attack'), outcome: out({ rollText: `d20 4 +${row.attack} = ${4 + row.attack} vs DEF ${m2.stats.defense}`, resultText: 'MISS', missed: true }), backdrop: bd } },
    { caption: 'Spell, failed save', req: { left: H(hp), right: M(m2, m2.stats.maxHp, m2.stats.maxHp - 7), attackerSide: 'left', ability: ab(spell, 'spell'), outcome: out({ rollText: `SAVE d20 6 +${m2.stats.resilience} = ${6 + m2.stats.resilience} vs MAG ${row.magic}`, resultText: 'FAILED SAVE', damage: 7, condition: spell.condition ? { name: c.conditions[spell.condition.id].name, turns: spell.condition.turns, iconKey: conditionIconKey(spell.condition.id) } : undefined }), backdrop: bd } },
    { caption: 'Spell, saved', req: { left: H(hp), right: M(m1, m1.stats.maxHp, m1.stats.maxHp - 3), attackerSide: 'left', ability: ab(spell, 'spell'), outcome: out({ rollText: `SAVE d20 15 +${m1.stats.resilience} = ${15 + m1.stats.resilience} vs MAG ${row.magic}`, resultText: 'SAVED: half damage', damage: 3, saved: true }), backdrop: bd } },
    { caption: 'Enemy spell', req: { left: H(hp, hp - 5), right: M(m2, m2.stats.maxHp), attackerSide: 'right', ability: ab(mSpell, mSpell.roll === 'attack' ? 'attack' : 'spell'), outcome: out({ rollText: `SAVE d20 8 +${row.resilience} = ${8 + row.resilience} vs MAG ${m2.stats.magic}`, resultText: 'FAILED SAVE', damage: 5 }), backdrop: bd } },
    { caption: 'Enemy attack', req: { left: H(hp - 5, hp - 9), right: M(m1, m1.stats.maxHp), attackerSide: 'right', ability: ab(mAttack, 'attack'), outcome: out({ rollText: `d20 15 +${m1.stats.attack} = ${15 + m1.stats.attack} vs DEF ${row.defense}`, resultText: 'HIT!', damage: 4 }), backdrop: bd } },
    { caption: 'KO + XP', req: { left: H(hp), right: M(m2, 4, 0), attackerSide: 'left', ability: ab(spell, 'spell'), outcome: out({ rollText: `SAVE d20 5 +${m2.stats.resilience} = ${5 + m2.stats.resilience} vs MAG ${row.magic}`, resultText: 'FAILED SAVE', damage: 6, xp: textOf('battle.xp', { name: hero.name, gains: '+10' }) }), backdrop: bd } },
  ];
  if (buff?.condition) {
    const cond = c.conditions[buff.condition.id];
    list.push({ caption: 'Support', req: { left: H(hp - 9), right: H(hp - 9), attackerSide: 'left', ability: { name: buff.name, kind: 'support', fx: null }, outcome: out({ rollText: '', resultText: cond.name.toUpperCase(), condition: { name: cond.name, turns: buff.condition.turns, iconKey: conditionIconKey(cond.id) } }), backdrop: bd } });
  }
  const heal = Object.values(c.items).find((i) => i.heal);
  if (heal) list.push({ caption: 'Item', req: { left: H(9, 19), right: H(9, 19), attackerSide: 'left', ability: { name: heal.name, kind: 'support', fx: null }, outcome: out({ rollText: '', resultText: '+10 HP' }), backdrop: bd } });
  return list;
}
