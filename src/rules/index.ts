/**
 * ISHETAR RULES ENGINE: pure TypeScript, no Phaser. Content lives in src/data.
 * Everything random goes through an injectable `Rng`, so battles are reproducible.
 *
 * ## Quick start (battle scene)
 *   const rng = createRng(seed);
 *   const state = createBattle('ridge', session.hero, session.bag);   // round 0
 *   let t = startNextTurn(state, rng);                                  // rolls initiative, picks the first unit
 *   // player turn:
 *   reachableTiles(state, unit) -> highlight;  moveUnit(state, id, tile)
 *   validTargets(state, id, abilityId) -> highlight;  previewAbility(state, id, abilityId, aim) -> draw tiles
 *   const r = resolveAction(state, id, { type: 'ability', abilityId, target: aim }, rng);
 *   r.readouts / r.targets[i].roll.text feed the cutaway; r.summary is the log line.
 *   // enemy turn:  const c = chooseAction(state, id, rng)  (animate c.moveTo, c.action)  or  runEnemyTurn(...)
 *   // advance:     t = startNextTurn(state, rng)  (ends the open turn, ticks conditions, burns, skips Held/KO'd)
 *   // finish:      if (state.outcome !== 'ongoing') concludeBattle(state, rng) -> heroes[], bag, drops
 *
 * ## Public API
 * RNG / dice
 *   createRng(seed)            seedable mulberry32 Rng {float, d(sides), int, pick}
 *   scriptedRng(rolls)         tests: queued d() results (d20 first, then damage dice; see rng.ts)
 *   constantRng(v)             every die shows v (clamped)
 *   dice('4+1d4')              parse to {fixed,count,sides}; rollDice, avgDice, maxDice, formatDice, probAtLeast
 * Creating battles / units
 *   createBattle(encId, hero(es), bag)       from data encounter + persisted HeroProgress
 *   createBattleFromUnits({width,height,tiles?,units})   raw parts for tests and the tester
 *   createHeroUnit(progress, pos) / createMonsterUnit(id, pos, opts) / newHeroProgress(id, level)
 *   heroProgressFromUnit(unit)               back to the session shape
 * Turn flow
 *   startRound(state, rng)     re-roll initiative (d20+Speed; ties: Speed, then heroes)
 *   startNextTurn(state, rng)  advance: new rounds, Burning, skips Held/KO'd; returns TurnStart with TurnEvent[]
 *   endTurn(state)             tick conditions (startNextTurn calls it for you)
 *   moveUnit(state, id, to)    validated move, one per turn
 *   checkOutcome(state)        victory the instant all enemies are down; defeat when all heroes are down
 * Grid
 *   reachableTiles(state, unit) end-able tiles with cost;  reachable(...) Dijkstra map;  findPath(state, unit, to)
 *   unitMove(unit) (Slowed halves), landAt(state,x,y), terrainAt, manhattan, distanceField
 * Areas
 *   shapeTiles(dims, shape, caster, aim, length)   single, cross, diamond, square, line, cone, self
 *   previewAbility(state, id, abilityId, aim) -> {tiles, unitIds, enemyIds, allyIds, valid, error}
 *   validTargets(state, id, abilityId) legal aim tiles;  validateAction(state, id, action) -> error|null
 * Actions
 *   resolveAction(state, id, action, rng) -> ActionResult (rolls, damage, conditions, KOs, XP, level-ups,
 *       summary line, readouts). Actions: {type:'ability',abilityId,target?} | {type:'item',itemId,targetId?} | {type:'wait'}
 *   attackOdds / saveOdds      probabilities used by the AI and the tester
 * Progression / loot
 *   addXp(unit, amount)        bank XP during a battle (no level-up, D-208);  levelUp(unit) pays the levels out;  grantXp = both
 *   actionXp / killXp / moveTogether / settleAwards   XP as D-207 (systems-spec 1): per action, per kill; the party moves together (D-249)
 *   rollDrops(state, rng, carryBonus, ownedGear) / concludeBattle(state, rng, carryBonus, ownedGear)  -> heroes[] (levelled), bag, drops, gear[], levelUps[]
 * Enemy AI
 *   chooseAction(state, unitId, rng) -> {idle, moveTo, ability, target, action, reason, considered}
 *   runEnemyTurn(state, unitId, rng)  decide + apply (it holds its square until a hero is within its leash, D-250; it grows bolder each round, D-212)
 * Tester
 *   simulate(attacker, abilityId, defender, n, rng, {landDefense, landResilience, defenderConditions})
 *
 * ## Rule interpretations (see also tests)
 *  - Spells always roll a save; attacks: nat 1 misses, nat 20 crits (always hits), otherwise total >= DEF hits.
 *    A save passes on total >= caster Magic. Saves have no auto-pass or auto-fail faces.
 *  - Crit damage = fixed + dice maxed + the dice rolled again. Every hit does at least 1.
 *  - Passed save: damage floor(full/2), min 1. Rider after a pass: strong conditions cancelled, weak
 *    halved (min 1) unless the ability sets `savedTurns` (Frost Lance: 0, per the README; Hold: 1, Poison: 2).
 *  - A rider's duration may be dice rolled each time it lands ("1d4", "1d4+2"), or "until-broken" (Hidden, Exposed: no
 *    counter, ends by `endsOnAttack` / `endsOnDamage` / `endsOnHit`); a magnitude may be dice rolled once and kept (Poison).
 *  - Conditions tick down at the end of the holder's own turn. One applied during its own turn
 *    (Guard on yourself) skips that first tick, so "2 turns" means two full turns of the effect.
 *  - Burning hits at turn start and can knock the unit out (the kill XP still splits among contributors).
 *    Knocked-out units lose their conditions, stay on the board, do not block movement, but
 *    cannot be ended on. Damage areas skip them; heals can revive them.
 *  - 'self' shape covers the 8 tiles around the caster. friendlyFire 'allies' includes the caster;
 *    'all' includes the caster if standing in the area (Flame Cross can burn Wren); 'enemies' never.
 *  - XP (D-207): an action that works earns 5, a miss or a resist 3, +2 per MP/Ki spent, +3 per extra target of an area, 10 at most;
 *    a kill earns every hero who helped 5 (20 for a boss); +50% on everything for a hero below the party's top level; an enemy 3+ levels
 *    below a hero earns it nothing. A heal or buff that did nothing earns nothing. Hitting a foe counts as helping only if it did damage
 *    or landed a condition. Friendly fire earns nothing. A zone's hit is not an action: no action XP, but it counts as helping.
 *    XP piles up live; levels are paid out after the battle (concludeBattle).
 *  - A turn is one move and one action in either order (moveUnit / resolveAction enforce it while a turn is active).
 *  - Drops (D-211): each downed enemy rolls its own chance (encounter `dropChance`, else its table's); at least one item drops per battle;
 *    a piece of gear the party owns is off the table.
 *  - The leash (D-250): an enemy advances once a hero is within `rules.ai.leash.base` (or the encounter's) + the round; until then it
 *    acts from its square. Aggression (D-212): no idle enemies, no waking. Round by round, `rules.ai.aggression` lowers the weight on safety and cover, raises
 *    the pull toward the party, the share of Move spent advancing and the focus on the best target, until the commit round.
 */
export * from './rng';
export * from './dice';
export * from './types';
export * from './grid';
export * from './shapes';
export * from './units';
export * from './roll';
export * from './xp';
export * from './battle';
export * from './combat';
export * from './ai';
export * from './drops';
export * from './zones';
export * from './waves';
export * from './hidden';
export * from './sim';
