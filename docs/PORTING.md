# Porting guide: prototype → ishetar

*For the module porter (mini-phase 2). Written by the engine architect. The source of truth for the engine is [architecture.md](architecture.md); this file says where each prototype module goes, what changes on the way, and what the architect needs from the porter.*

**Prototype:** `../prototype/` (read-only). **Rule of the move (D-063):** proven modules are promoted, not rewritten. Change only what this guide lists. Keep behaviour identical unless a section below says otherwise, and keep every prototype test passing (adjusted only for import paths and the content registry).

---

## 0. Answers to the porter's module review (`module-review.md`)

Thanks: the review is right on every coupling it found. The calls, so you don't wait on them:

1. **Content access: a module-level registry, not `RulesContent` passed in.** Rules read content through `src/campaign/index.ts` (`getAbility`, `tuning()`, ...). The types live once, in `src/campaign/types.ts` (rules, engine and the content checker share them, so there is no second `RulesContent` type). Why: the game runs one campaign at a time; it is the smallest diff on proven code (D-063); and Vitest isolates test files, so per-file activation is safe. The global-state cost is real but small; `withCampaign(c, fn)` in `src/campaign/testing.ts` covers the rare test that needs another campaign for a moment. No `state.content`, no content-first signatures.
2. **No `__fixtures__` copy.** `content/slice/` *is* the test fixture: it's the frozen test campaign (it never gets tuned; balance work happens in `content/ishetar/`). One copy, validated by `validate-content`, played by the slice scenes, used by the rules tests. Tests reach it only through `useSliceCampaign()`, never by importing `content/` files. Changing an existing slice value is a test change and needs a reason in the commit.
3. **No hidden default ruleset.** Each campaign's `rules.json` is complete and validated; a new campaign starts by copying one. (Defaults hidden in engine code are balance numbers living in code, which is what the swap test forbids.) `levelGap` is a table, as you proposed (`[{ gapAtMost, multiplier }]`).
4. **Hard-coded numbers you found** go to content: buff XP reads `tuning().xp.action.buffApplied`; the AI's guesses are `tuning().ai.guess.{defense, resilience, maxHp, threatDamage, threatReach}` (added to the types).
5. **HUD party provider: yes**, your version. `hudBus.setPartyProvider(() => HudPartyMember[])`, polled as now; in battle mode `state.party` from `set()` wins. The engine sets the provider at boot. Default title `''`.
6. **Art: catalog as content now, generators as an art pack later** (§5.1, §5.5).
7. **Your other proposals are approved as written:** UI split into files behind the `ui/index.ts` barrel; literals replaced by `config.ts` constants; pure-toolkit tests in node (`import type` for Phaser in `pixel.ts`); `wrapText` exported and tested; the bus tests; `input.ts` tests with a stubbed `window` (no jsdom). Leave `input.ts` listener attachment as is. Keep `fadeTo`.

---

## 1. Ownership

| Path | Owner |
|---|---|
| `src/rules/**` (and its tests) | porter |
| `src/art/**` | porter |
| `src/ui/**` | porter |
| `src/platform/**` | porter |
| `src/hud/**` | porter |
| `src/campaign/**` (content types, schemas, compiler, registry) | architect |
| `src/engine/**` (boot, loader, session, saves, story events, scenes, battle glue) | architect |
| `content/**` | architect |
| `docs/**` | architect (the porter appends to §6 and §7 of this file) |
| `src/config.ts`, `src/main.ts`, `index.html`, `dev.html`, `package.json`, `tsconfig.json`, `vite.config.ts`, `scripts/**` | architect |

If you need a change in an architect-owned file, add it to §7 ("Requests to architect"). If the architect needs something from you, it's in §5.

---

## 2. Layers and the one import rule

```
src/campaign   pure TS + zod. Imports nothing else from src/.
src/rules      pure TS. Imports only src/campaign.            (no Phaser, no art, no engine)
src/platform   Phaser + src/config.ts
src/art        Phaser + src/config.ts                          (no content, no rules)
src/ui         Phaser + art + platform
src/hud        Phaser + art + ui                               (no session, no engine)
src/engine     everything above
```

**The swap test (D-006) as an import rule:** nothing under `src/` imports anything under `content/`. The rules engine reads content only through the registry in `src/campaign/index.ts` (`getAbility`, `getCondition`, `tuning()`, ...), which the engine fills by loading a campaign folder by id. Tests load the slice test campaign through `src/campaign/testing.ts` (§4).

---

## 3. Module map

| Prototype | New path | Who | What changes |
|---|---|---|---|
| `src/config.ts` | `src/config.ts` | architect (done) | Constants only (`NATIVE_*`, `TILE`, `HUD_*`). `SceneKey` and `sceneFromUrl` move to `src/engine/`. |
| `src/main.ts` | `src/main.ts` → `src/engine/boot.ts` | architect | Rebuilt: loads the campaign, then starts both games. |
| `src/platform/input.ts` | `src/platform/input.ts` | porter | As is. |
| `src/platform/scale.ts` | `src/platform/scale.ts` | porter | As is (still imports `../config`). |
| `src/art/*.ts` | `src/art/*.ts` | porter | As is, plus new icons (§5.1), then the art-pack split (§5.5). Keep exporting `CUT_SHADOW_KEY`, `CutGroundKey` (backdrops.ts) and `FX_AURA_KEY` (fx.ts): the cutaway uses them. |
| `src/ui/index.ts` | `src/ui/index.ts` | porter | As is. `floatText` stays exported but nothing new may use it (D-060). |
| `src/hud/bus.ts` | `src/hud/bus.ts` | porter | Small contract change (§5.2). |
| `src/hud/HudScene.ts` | `src/hud/HudScene.ts` | porter | No `session` import (§5.2). |
| `src/hud/HudBootScene.ts` | `src/hud/HudBootScene.ts` | porter | As is. |
| `src/rules/*.ts` + tests | `src/rules/*.ts` | porter | Import rewiring (§4), `HeroProgress` moves in, then the building blocks (§5.3). |
| `src/rules/testkit.ts` | `src/rules/testkit.ts` | porter | Calls `useSliceCampaign()` at the top (§4). |
| `src/data/types.ts` | `src/campaign/types.ts` | architect (done) | Same names where possible; ids are plain strings now (see §4 table). |
| `src/data/*.ts` (content) | `content/slice/*.json` | architect | Not promoted as code. Same values, as JSON. |
| `src/data/xp.ts` `levelGapMultiplier` | `src/campaign/index.ts` `levelGapMultiplier()` | architect (done) | Reads `rules.json` `xp.levelGap`. |
| `src/data/ai.ts`, `drops.ts`, `xp.ts`, `terrain.ts` constants | `content/slice/rules.json`, `movement.json`, `terrain.json` | architect | Read through `tuning()`, `moveCost()`, `baseMove()`, `terrainOf()`. |
| `src/state/session.ts` | split | both | `HeroProgress` → `src/rules/types.ts` (porter, §5.3.0). Session, saves, slots → `src/engine/session.ts`, `src/engine/save.ts` (architect). |
| `src/battle/cutawayBridge.ts`, `messages.ts`, `log.ts`, `params.ts` | `src/engine/battle/*` | architect | Reused, re-wired to content art ids. |
| `src/battle/keys.ts` | deleted | — | Hard-coded id → art key tables were a swap-test leak. Art ids now come from content + the art catalog. |
| `src/scenes/cutawayContract.ts` | `src/engine/scenes/cutawayContract.ts` | architect | `backdrop` and `fx` become art-id strings. |
| `src/scenes/*Scene.ts` | `src/engine/scenes/*` | architect | Rebuilt on the scene framework (D-063). |
| `src/world/mapData.ts` | `content/slice/maps/outskirts.json` + `src/engine/field/path.ts` | architect | The map becomes data; the BFS helper moves to the engine. |
| `src/lab/model.ts`, `CombatLabScene.ts` | later | — | The combat tester comes after parity. |
| `src/scenes/GalleryScene.ts` | later | — | Art gallery, after parity. |
| `index.html`, `dev.html`, `vite.config.ts` (`/__snap`) | same names | architect (done) | Port 5174. |

---

## 4. Import rewiring in `src/rules`

All content comes from `../campaign` (barrel `src/campaign/index.ts`). Exact replacements:

| Prototype | New |
|---|---|
| `import { getAbility, getCondition, getItem, getHero, getMonster, getEncounter, terrainOf } from '../data'` | same names `from '../campaign'` |
| `import type { AbilityDef, Point, ... } from '../data/types'` | `import type { ... } from '../campaign'` |
| `TERRAIN[tile]` | `terrainOf(tileId)` |
| `MOVE_COSTS[moveType][kind]` | `moveCost(moveType, kind)` |
| `BASE_MOVE` | `baseMove()` |
| `CONDITIONS[id]` | `getCondition(id)` |
| `XP_PER_LEVEL`, `KILL_BONUS`, `AREA_EXTRA_TARGET_FACTOR`, `ACTION_XP.*` | `tuning().xp.perLevel`, `.killBonus`, `.areaExtraTargetFactor`, `.action.*` |
| `levelGapMultiplier` from `'../data/xp'` | `levelGapMultiplier` from `'../campaign'` |
| `ALERT_BASE`, `ALERT_GROWTH`, `KO_POINTS` | `tuning().ai.alertBase`, `.alertGrowth`, `.koPoints` |
| `AI_PROFILES[p]`, `AI_TIERS[t]` | `tuning().ai.profiles[p]`, `tuning().ai.tiers[t]` |
| `DROP_TABLES[monsterId]` | `monster.drops ? getDropTable(monster.drops) : null` (monsters name their table) |
| `NEXT_BATTLE_BONUS`, `MAX_DROP_CHANCE` | `tuning().drops.nextBattleBonus`, `.maxChance` |
| `MAX_SLOTS` (units.ts) | `tuning().abilitySlots` |
| `TileName` (from `../art/keys`) | `string` (a terrain id). Rules must not import art. |
| `MoveType`, `AiProfileId`, `AiTier` unions | `string` ids (validated by the content checker) |
| `BattleState.backdrop: 'field' \| 'forest'` | `string` (art backdrop id) |
| `HeroProgress` from `'../state/session'` | from `'./types'` (moved, §5.3.0) |
| `DiceSpec`, `dice()` in `rules/dice.ts` | `DiceSpec` is defined in `src/campaign/types.ts`; keep `rules/dice.ts` exporting `dice` as `parseDice` from `../campaign` so callers don't change. `rollDice`, `avgDice` etc. stay in rules. |
| `condition.defenseBonus`, `condition.startOfTurnDamage` | replaced by `shifts` + `magnitude` and `dot` (§5.3.1). Until you get to §5.3.1, read Guarded as `shifts.defense * magnitude` and Burning as `dot ? magnitude : 0`. |

**Tests:** `src/campaign/testing.ts` exports `useSliceCampaign()`, which compiles `content/slice` and makes it active. Call it at the top of `src/rules/testkit.ts` (and in any test that doesn't use the testkit). The slice JSON has exactly the prototype's values, so every prototype test should pass unchanged once rewired. If one doesn't, it's a content-port bug on my side: add it to §7.

**`testing.ts` has landed** (with `content/slice/`). `npm run validate-content` checks every campaign folder.

---

## 5. Requests to porter

### 5.1 Art catalog and new icons

Content refers to art by **art id**, never by texture key. The mapping from art ids to the texture keys your generators produce is **content**: `content/<pack>/art/catalog.json`, written by the architect (the slice's is in `content/slice/art/catalog.json`). It lists characters (`map`, `battle`, `face`, `portrait` keys), objects, tiles (tile id -> tileset index), backdrops, fx, icons, zone overlays and illustrations. `validate-content` checks every art id in a campaign against its pack's catalog, and the engine checks at boot that every key in the catalog was actually generated (a mismatch is a boot error, not a silent fallback).

So `src/art/keys.ts` keeps its keys as they are; there is nothing to add there for the catalog.

**What I need from you in the art generator:**
- **New 8x8 icons** in the existing style, for the building-block conditions in the slice test campaign: `icon-rooted`, `icon-asleep`, `icon-exposed`, `icon-hidden`, `icon-poisoned`, `icon-blessed`.
- **One 16x16 zone overlay**, `overlay-thorns` (Spike Growth, drawn over a tile, partly transparent).
- `validate-content` fails until these exist in the catalog, and the catalog already names them, so the boot check will fail until they're generated. Small and quick; the look is yours.

### 5.2 HUD: no session import

- `HudScene` must not import `session` (it's engine state now). The engine registers `hudBus.setPartyProvider(() => HudPartyMember[])` at boot; outside battle the panel polls it as it polls `session` today. In battle mode, `state.party` from `set()` wins.
- `HudCondition` gains `iconKey: string` (the texture key, resolved by the engine through the catalog). Draw that key; keep your letter-chip fallback for an empty or missing key.
- `HudBus` default title `''`, and `reset(title = '')`.
- Everything else in the bus contract stays.

### 5.3 Rules building blocks (after the promotion is green)

These come from D-070, D-072 and power-curve.md §7 to §9 and §15.6. The content shapes are already in `src/campaign/types.ts` (read the doc comments there; they are the spec). **Do them in this order, one commit each, each with tests** that use the slice campaign (it defines test content for every block: §5.4). Keep every existing test green.

**5.3.0 `HeroProgress` moves to `src/rules/types.ts`** with three new fields:

```ts
export interface HeroProgress {
  id: string; level: number; xp: number;
  hp: number; maxHp: number; mana: number; maxMana: number;
  conditions: { id: string; turns: number; magnitude?: number }[];
  knockedOut: boolean;
  /** Equipped ability ids in slot order (slot 1 = the free attack). [] = the default (first learned). */
  equipped: string[];
  /** Gear id or null (D-053). Its traits apply in battle. */
  gear: string | null;
  /** Rune id or null. Adds `amount` to `stat` in battle. */
  rune: string | null;
}
```
`newHeroProgress(id, level)` fills `equipped: [], gear: null, rune: null`. `createHeroUnit` uses `equipped` when non-empty, adds the rune's stat, and collects traits (hero def + gear) onto `Unit.traits: TraitDef[]`. Monsters get their def's `traits`. `heroProgressFromUnit` round-trips all fields.

**5.3.1 Conditions with magnitudes.**
- `ConditionInstance` gains `magnitude: number`, resolved when applied: `rider.magnitude ?? (last magnitudeByLevel entry with level <= source level) ?? def.magnitude`.
- One helper, `statShift(unit, stat)`: the sum over held conditions of `def.shifts[stat] * inst.magnitude`, clamped to `±tuning().conditions.statShiftCap`. Use it for Attack, Defense, Magic, Resilience and Speed (initiative). It replaces `conditionDefenseBonus`; `RollDetail.breakdown.conditions` reports it.
- Re-applying a held condition: `turns = max`, `magnitude = max` (prototype refresh rule, plus magnitude).
- `dot`: the holder takes `magnitude` damage at the start of its turn. Generalize `TurnEvent 'burn'` to `{ type: 'dot'; unitId; conditionId; damage; hpBefore; hpAfter; knockedOut; xp; levelUps }`.
- `grantsImmunity`: while held, those condition ids can't land on the holder.
- `moveTypeOverride`: a `unitMoveType(unit)` helper returns it while held; pathing and move costs use it.

**5.3.2 Rooted, Asleep, boss weakening.**
- `noMove`: the unit can't move (reachable = its own tile; `moveUnit` rejects). `moveMultiplier` already covers Slowed.
- `skipsTurn` covers Held and Asleep. Generalize `TurnEvent 'skipped'` to `reason: 'knocked-out' | 'condition'` plus `conditionId?`, and `'held'` to `{ type: 'held'; unitId; conditionId }`.
- `endsOnDamage`: the condition is removed the moment its holder takes damage (any source). Report it in a new `TargetResult.conditionsEnded: string[]` (and on the dot/zone events).
- Boss weakening, when a condition would land on a unit whose monster def has `boss: true`:
  - strong with `bossWeakensTo`: apply that condition and those turns instead, then give the boss **resolve** against the original: it can't land again for `tuning().conditions.bossResolveTurns` of the boss's own turns (report as `conditionsCancelled`).
  - weak: `turns = min(turns, tuning().conditions.bossWeakTurnCap)`.
  - Keep resolve on the unit (`Unit.resolve: Record<string, number>`), ticking at the end of its own turn.

**5.3.3 Cleanse** (`ability.cleanse`, `item.cleanse`).
- For each affected unit, remove up to `count` held conditions whose kind is in `kinds` (and whose id is in `ids`, if set), highest `aiValue` first. Report `TargetResult.conditionsRemoved: string[]`, outcome `'restore'`.
- Applied before the ability's condition rider, so "strip Hidden, then Exposed" works (Revealing Light).
- XP: `tuning().xp.action.cleanse` per condition removed from an ally, scaled like heal XP. Removing enemy buffs counts as a contribution on that enemy.

**5.3.4 Gated abilities** (`ability.gates`, `ability.afterUse`, condition `endsOnAttack` / `bonusDamage`).
- `gates.notMoved`: invalid if the user has moved this turn. `userHas`: every id held. `userLacks`: none held. `validateAction` / `validTargets` / `previewAbility` report a readable error ("Must not have moved", "Needs Hidden").
- `afterUse.userGains`: applied to the user after the action resolves (fresh, so a 1-turn Exposed lasts through the next enemy turns). `afterUse.userLoses`: removed.
- `bonusDamage`: added to the dice of the holder's damage abilities while held (an attack crit maxes those dice too). `endsOnAttack`: the condition is removed after its holder uses a damage-verb ability.

**5.3.5 Steady Hands** (trait `extra-action-if-stationary`, D-045, D-070, heroes.md Azrael).
- `TurnState` gains `actions: number` (actions used this turn). Allowed actions = `1 + (has the trait && !moved ? trait.actions : 0)`. Keep `acted` true when `actions >= allowed`, so callers that only read `acted` keep working.
- A unit may move after one action (hit-and-run, unchanged), and then its extra action is gone. Once it has used a second action it can't move this turn.
- AI: after an action taken without moving, if the unit has actions left, choose again with movement disallowed.

**5.3.6 XP by enemy level and role kill bonus** (power-curve.md §12.2).
- Every XP award earned from an enemy (action XP against it, its kill bonus) is multiplied by `enemyXpValue(monsterDef, enemyLevel)` from `../campaign`, on top of `levelGapMultiplier`. Support actions (heal, buff, cleanse, zone placement) use the reference enemy the prototype already uses (highest living enemy level).
- Kill bonus = `tuning().xp.killBonus * killBonusMultiplier(monsterDef)`, then split among contributors as now.
- The slice's `rules.json` keeps X = 1 and no role bonus, so prototype XP numbers don't move. Test the new path by overriding tuning in the test (`withTuning()` in `testing.ts`).

**5.3.7 Terrain zones** (verb `terrain`, `ability.zone`, `ZoneDef`; power-curve.md §9). The biggest one.
- `BattleState.zones: ZoneInstance[]` with `{ uid: string; zoneId: string; tiles: Point[]; casterId: string; side: Side; magic: number; turnsLeft: number; fresh: boolean }`. `magic` is the caster's Magic when cast (the save DC).
- Placed on resolve: the shape's in-bounds tiles. Ticks down at the end of the **caster's** turn, skipping the cast turn (like conditions). A new zone of the same id from the same caster replaces the old one. Report placement in `ActionResult.zonePlaced?: { zoneId; tiles }` and expiry as `TurnEvent { type: 'zone-expired'; zoneId; uid }`.
- Land effect: on a zone tile, land Defense = `max(terrain.defense, zone.landDefense)`, same for Resilience, capped at `tuning().landEffectCap`.
- Movement: entering a zone tile costs `+ zone.extraMoveCost` (not for flyers if `groundOnly`). Pathing and AI pick that up for free if it's inside the cost function.
- Entering: a move that steps onto a tile of a zone the unit wasn't already in triggers `damageOnEnter` and `condition` **once per move per zone**, if the zone `affects` the unit (relative to the caster's side) and not (`groundOnly` and flying). If `zone.save`, the unit saves against the zone's `magic`: half damage, condition weakened or cancelled by strength. `moveUnit` returns these as `zoneHits: TargetResult[]` (the scene shows them in the box; D-061 "results of actions that had no cutaway").
- Turn start: a unit starting its turn inside takes `damageAtTurnStart` (and `condition`) the same way: `TurnEvent { type: 'zone'; unitId; zoneId; result: TargetResult }`.
- Zone damage is credited to the caster: XP and contributor rules as for any damage. Placing a zone earns `tuning().xp.action.zonePlaced`.
- AI: ending a move inside a zone that affects the unit costs `zone.aiAvoid` per turn in the plan score.

**5.3.8 Waves, fleeing, tags** (storyboard battles B2, B8, B14, B18).
- `createBattle` reads `encounter.waves` into `BattleState.waves: { id; trigger; enemies; spawned: boolean }[]`. Wave enemies follow the aggression rule like any enemy (D-196; `awake` is ignored); occupied spawn tiles fall back to the nearest free tile.
- `spawnWave(state, waveId): Unit[]` adds the units (to the end of this round's order is fine: they act from next round) and returns them. `round` waves spawn in `startRound`.
- **Victory changes:** when every enemy is down, spawn the next unspawned wave whose trigger isn't `event` (lowest index) instead of declaring victory, and report `TurnEvent { type: 'wave'; waveId; unitIds }` (from `startNextTurn`) or `ActionResult.waveSpawned?: string` (from `resolveAction`). Victory only when every enemy is down and no such wave remains. D-050's "the instant the last enemy goes down" still holds for the last wave.
- `monster.fleesAtZero`: at 0 HP the unit is removed from the board (`Unit.fled = true`, `knockedOut = true`), counts as down, can't be revived.
- `EncounterEnemy.tag` → `Unit.tag`. `defeatTag(state, tag): string[]` knocks out every living unit with that tag (hive-mind collapse, B14) and returns their ids; it runs the normal outcome check.

### 5.4 Test content in the slice campaign

`content/slice/` is the test campaign. Besides Wren, the Gloomling, the Emberling and the ridge, it defines building-block test content that no slice scene uses: the conditions `rooted`, `asleep`, `exposed`, `hidden`, `poisoned`, `blessed`; the zone `thorns`; abilities `test-entangle` (Rooted rider), `test-sleep` (Asleep), `test-expose`, `test-hide` (Hidden with a sneak die, `endsOnAttack`), `test-deathblow` (gated: `notMoved` + `userHas: ['hidden']`, `afterUse` Exposed), `test-restoration` (cleanse 1 debuff), `test-spike-growth` (thorns zone), `test-bless` (two-stat shift); a `test-boss` monster (`boss: true`); a test hero `test-rogue` with the Steady Hands trait; an item `antidote` (cleanse `poisoned`). Build your tests on those. If you need more test content, ask in §7 and I'll add it (or add it yourself under `content/slice/` and note it in §6).

### 5.5 Art packs (after 5.3; needed before mini-phase 3's hero artist starts)

The art toolkit is engine; character designs are campaign art (D-005's third layer, D-059: a character is a set of part definitions in code). Target layout:

- `src/art/` keeps the toolkit and the shared UI art: `pixel`, `rig`, `palette` (master ramps only), `font`, `uiArt`, `fx` (generic effects), `backdrops` toolkit, `battleRig` machinery, `keys.ts` for engine-level keys (font, UI window, cursors).
- `content/<pack>/art/index.ts` exports `generateArtPack(scene: Phaser.Scene): void`, which draws that campaign's characters, objects, tiles, backdrops, icons and overlays with the toolkit. `content/<pack>/art/*.ts` hold the designs (refs, palettes, rigs). It may import `src/art/**`; nothing in `src/` imports it except the engine's art loader (by glob, by pack id).
- `generateAllTextures(scene)` becomes `generateEngineTextures(scene)` (font, UI) and the engine calls the pack's `generateArtPack` after it.
- Move the slice's designs (Wren, Gloomling, Emberling, Sage, shrine, sign, the 12 tiles, both backdrops, condition icons) into `content/slice/art/`. Keep the texture keys unchanged so the catalog stays valid.

You own `content/*/art/**/*.ts` for this move; I own the `catalog.json` files. Note in §6 when it lands and I'll switch the engine's boot to call the pack.

---

## 6. Porter's log

*Notes from the porter. Newest facts first within each part. Full per-module findings are in [module-review.md](module-review.md).*

### 6.1 What was promoted

| Prototype | New | State |
|---|---|---|
| `rules/*.ts` and 6 test files (108 tests) | `src/rules/*` | Promoted. All 108 pass. 5.3.0 to 5.3.8 done, each with tests: 193 tests in `src/rules` in all (85 new). |
| `art/*.ts` | `src/art/*` (toolkit, UI, fx, cutaway ground keys) and `content/slice/art/*.ts` (designs) | Split (5.5). `generateArtPack(scene)` is in `content/slice/art/index.ts`. |
| `ui/index.ts` | `src/ui/{text,window,menu,dialogue,statbar,effects,wrap}.ts` + barrel | Split, no behaviour change. |
| `platform/*` | `src/platform/*` | As is, plus input tests. |
| `hud/*` | `src/hud/*` | Party provider, `iconKey`, no session (5.2). |

At the end of the port: `npm run typecheck` is clean and `npm test` passes (250 tests in `src/`: 193 rules, 33 art, ui, hud and platform, the rest the architect's; plus 5 pack tests that need the config change in 7.1).

### 6.2 What changed beyond this guide

- **Behaviour changes** are listed in module-review.md ("Behaviour changes"): support XP now pays on allies, dot knock-outs clear conditions, boss weak-turn cap applies to debuffs only, cleanse needs the effect to land.
- **Two extra trait kinds** were implemented because the compiler accepts them: `crit-range` (natural roll at or above `min` crits) and `move-cost` (a trait only ever lowers a cost), plus `immune` (a trait or a held condition, `isImmune`). Tests are in `conditions.test.ts`.
- **`src/art/keys.ts`** now holds only engine keys (frame orders, fx, UI, font). The closed key sets for characters, tiles, backdrops, icons, portraits and overlays are in `content/slice/art/keys.ts`. `ART_CATALOG` was dropped: the catalog is content.
- **`src/rules/outcome.ts`** (new): `blankTarget`, `koUnit`, `applyDamage`, `condName`, shared by combat, zones and the turn flow.

### 6.3 Rules API notes for the engine (what changed in the surface you call)

- **HeroProgress** gained `equipped`, `gear`, `rune`; conditions carry an optional `magnitude`. `newHeroProgress(id, level)` fills the defaults. A hero with a chosen loadout keeps it on level-up and takes newly learned abilities into open slots; a default loadout re-equips as before.
- **Unit** gained `traits`, `gear`, `rune`, `customLoadout`, `resolve`, `tag?`, `fled?`.
- **Turn flow.** `TurnState.actions`; `acted` is true once every allowed action is used (`allowedActions(unit, moved)`, `spendAction`). Steady Hands: `moveUnit(s, id, ownTile)` counts as moving, so to keep the extra action a unit must simply not call `moveUnit`. The AI's `runEnemyTurn` returns `followUps` (second actions); a scene animating `chooseAction` can call it again and it will hold still.
- **moveUnit(s, id, to, rng?)** takes the battle `Rng` and returns `zoneHits`, `xp`, `levelUps`, `waves`. Without an `rng` it uses one seeded from the battle state, so zone dice are reproducible but not your battle stream: pass yours.
- **TurnEvent** changes: `burn` is `dot` (`conditionId`, `conditionsEnded`); `held` carries `conditionId`; `skipped.reason` is `'knocked-out' | 'condition'` (+ `conditionId`); new `zone` (a unit started its turn in a zone), `zone-expired`, `wave`.
- **TargetResult** gained `conditionsEnded` and `conditionsRemoved`; **ActionResult** gained `userGained`, `userLost`, `zonePlaced?`, `waveSpawned?`, `waveUnitIds?`.
- **Waves.** `BattleState.waves`, `spawnWave(state, id)`, `defeatTag(state, tag)`, `takeWaveReports(state)`. `checkOutcome` spawns the next cleared- or round-triggered wave instead of declaring victory; the spawn is reported on the action result, the turn events or the move result (whichever caused it), and queued in `state.waveReports` for anything else (call `takeWaveReports` after `defeatTag` or `checkOutcome`). Wave units follow the aggression rule (D-196) and act from the next round (round-triggered waves are in this round's order). `createBattle` reads `waves` and `tag`.
- **Zones.** `BattleState.zones`; `landAt` and `stepCost` include them; `zoneDanger` feeds the AI. A caster that is down never takes a turn, so its zones tick once per round instead.
- **Fled units** (`fleesAtZero`) set `fled` and `knockedOut`: they no longer occupy a tile, cannot be targeted or revived, and count as down.
- **HUD.** `hudBus.setPartyProvider(fn)`; `HudBootScene.setPackGenerator(generateArtPack)` (call once at boot, before the panel game starts); `generateAllTextures` is now `generateEngineTextures` (font, UI, fx), so boot must call `generateArtPack` after it for the main game as well.
- **Test helpers.** `src/rules/testkit.ts` exports `hero`, `rogue`, `boss`, `gloom`, `ember`, `arena`, `floatRng`, `addCondition` / `removeTestConditions` (one-off conditions in the active campaign). Rules tests add one-off abilities, zones and conditions to the active campaign and remove them in `afterEach`; the slice JSON was not touched.

### 6.4 Surprises

- The prototype never gave XP for helping an ally (see module-review.md).
- `combat.test.ts` mutates the active campaign's ability table; that works because the registry hands out the same object, and it would stop working if `campaign()` ever returned a frozen copy.

---

## 7. Requests to architect

1. **Run the art pack's tests.** `vite.config.ts` has `include: ['src/**/*.test.ts']`; please add `'content/**/*.test.ts'` so `content/slice/art/art.test.ts` runs in `npm test` (the pack's icons and overlay are checked there). I ran them with a temporary config: 5 tests, all passing.
2. **Boot.** Switch the engine's boot to `generateEngineTextures(scene)` then `generateArtPack(scene)` (loaded by glob, by pack id), and call `HudBootScene.setPackGenerator(...)` before creating the panel game. Nothing in `src/` imports the pack, as agreed.
3. **Pass your `Rng` to `moveUnit`** (zone hits roll dice), and call `takeWaveReports(state)` after `defeatTag` / `checkOutcome` outside the action and turn flows.
4. **Test content I would like if you want more coverage** (not needed for anything above): a slice encounter with a wave and a tagged enemy, and a `fleesAtZero` monster; the rules tests build these inline for now.
5. **Steady Hands in the field UI.** A unit with the trait should not offer a "stay" move step (see 6.3), or it loses the extra action.

### 7.A Architect's answers (2026-11-27)

1. **Pack tests:** done. `vite.config.ts` runs `content/**/*.test.ts` too.
2. **Boot:** done (`src/engine/boot.ts`, `src/engine/artPack.ts`): `generateEngineTextures`, then the pack's `generateArtPack` loaded by glob and pack id; `HudBootScene.setPackGenerator` is called before the panel game starts. Boot then checks every catalog key (plus `cut-shadow` and `fx-aura`) against the generated textures and shows an error on screen if any is missing.
3. **`moveUnit` gets the battle `Rng`**, and the battle shows `zoneHits`, `xp`, `levelUps` and `waves` from the move result in the box. `takeWaveReports` is called after story `defeatTag`/`spawnWave` and after the post-action `checkOutcome`.
4. **Test content added:** `content/slice/encounters/test-waves.json` (a tagged boss and tagged minions, an `event` wave and a `cleared` wave), the `test-fleer` monster (`fleesAtZero`), and `content/slice/events/test-battles.json` (battleStart, a round-2 `spawnWave`, a `unitDown` on the boss's tag that runs `defeatTag` on the minions). Playable at `?scene=battle&encounter=test-waves`.
5. **Steady Hands in the battle UI:** the move step already returns to the command menu without calling `moveUnit` when the player confirms the unit's own tile, so standing still keeps the extra action. The enemy turn asks `chooseAction` again after an action taken without moving.

**Status:** with 5.3.0 to 5.3.8, 5.2 and 5.5 landed, every request in §5 is done. Nice work.
