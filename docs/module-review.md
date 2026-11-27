# Module review: prototype to promoted engine (D-063)

*Written by the module porter, 2026-11-27, before porting. Source: `prototype/src/` (read-only). Baseline: 6 test files, 108 tests passing in the prototype.*

**Rule of the port:** behaviour stays identical unless this review justifies a change. Every change that alters behaviour is listed under "Behaviour changes" at the end and updated as the port lands.

## Status after the port

*Added when the port finished. The review below is kept as written, so it shows what was found; this section says what happened to each finding. Where the two disagree, this section is right.*

**Decisions on the review (PORTING.md section 0).** The architect chose a module-level content registry (`src/campaign/index.ts`) instead of the `RulesContent` object proposed below, no fixtures copy (`content/slice` is the test campaign), and no hidden default ruleset. Everything in "Proposed interface" and the "Test porting plan" about `__fixtures__` and `defineContent` was therefore dropped.

| Module | Moved to | Outcome |
|---|---|---|
| `rules/**` | `src/rules/**` | Reads content only through `../campaign`. No `data`, `art` or `state` imports. `HeroProgress` lives in `rules/types.ts`. `TileName`, `MoveType`, `AiProfileId` and the backdrop are plain strings. Buff XP reads `tuning().xp.action.buffApplied`; the AI guesses read `tuning().ai.guess`. |
| `art/**` | `src/art/**` (toolkit, UI, fx, cutaway ground keys) and `content/slice/art/**` (the designs) | Split per PORTING 5.5. Six new condition icons and the thorns overlay were drawn. `generateAllTextures` became `generateEngineTextures` plus the pack's `generateArtPack`. The closed key sets for characters, tiles, backdrops, icons and portraits moved into the pack. |
| `ui/**` | `src/ui/**` | Split into `text`, `window`, `menu`, `dialogue`, `statbar`, `effects`, `wrap` behind the `ui/index.ts` barrel. Screen geometry reads `config.ts`. `wrapText` is exported and tested. |
| `platform/**` | `src/platform/**` | As is, plus tests. (The review said listener attachment happens at module load; it does not, `attachKeyboard()` is explicit, so nothing needed moving.) |
| `hud/**` | `src/hud/**` | No `session` import and no campaign text. `hudBus.setPartyProvider` feeds the panel outside battle; `state.party` wins in battle. Conditions carry an `iconKey`; the letter fallback stays. |
| `state/session.ts` | `src/engine/session.ts`, `save.ts` (architect) | `HeroProgress` moved into the rules. |
| `scenes/cutawayContract.ts` | `src/engine/scenes/` (architect) | Not touched by the porter. |
| `data/**` | `content/slice/*.json` (architect) | Not touched by the porter. |

**What the review predicted and what was found.** Every coupling listed in the summary below was removed. The "dead code" list held up: `ACTION_XP.buffApplied` is now read, `Unit.move` stays, and the unused `pixel.ts` helpers (`shear`, `innerEdge`, `mirrorV`) were kept as toolkit functions. One thing the review missed: the prototype's friendly-fire filter in action XP also dropped heals and buffs on allies (see "Behaviour changes").

## Summary of what blocks the swap test (D-006)

The rules engine is pure TypeScript with no Phaser, which is right. It is **not** campaign-agnostic yet. Five couplings need fixing in the port:

1. **Direct imports of `src/data`.** Eleven of the engine files call `getAbility`, `getCondition`, `getHero` and similar, or read the `TERRAIN`, `CONDITIONS`, `AI_PROFILES`, `DROP_TABLES` and XP tables. Content must be passed in.
2. **`TileName` comes from `art/keys`.** Rules import the art contract's 12-tile union (`grass`, `forest`, and so on). A campaign with a new tile would need engine code. Rules should treat a tile as an opaque string id, with terrain looked up in content.
3. **`HeroProgress` lives in `state/session.ts`.** The engine imports from the save layer, which is backwards. The type belongs to the rules; the session imports it.
4. **A closed set of ids baked into types.** `AiProfileId`, `AiTier`, `MoveType` and `TerrainKind` are fixed unions, which is fine as engine vocabulary. `IconKey` (HUD) and `BattleSpriteKey` (art) are closed sets of the prototype's four conditions and three characters, which is not fine (see art and hud below).
5. **Hard-coded numbers.** `combat.ts` hard-codes buff XP as `6` while `data/xp.ts` defines `ACTION_XP.buffApplied = 6` and nothing reads it. `ai.ts` hard-codes the AI's guesses about unseen foes (`GUESS_DEFENSE` 12, `GUESS_RESILIENCE` 2, `GUESS_MAX_HP` 20) and the threat defaults (4 damage, 1 reach). Those are balance constants that belong in content.

### Proposed interface (for PORTING.md "Notes from porter")

A single `RulesContent` object, defined in `src/rules/content.ts`, holds everything the engine needs. The engine never imports content; the architect's loader builds a `RulesContent` from `content/<campaign>/` and passes it in.

- `createBattle(content, encounterOrId, heroes, bag)` and `createBattleFromUnits(content, parts)`. The state keeps `state.content`, so every function that already takes a `BattleState` (grid, combat, ai, battle, drops, xp) reads content from there with no signature change.
- Functions that run without a battle take content first: `createHeroUnit(content, ...)`, `createMonsterUnit(content, ...)`, `newHeroProgress(content, ...)`, `grantXp(content, unit, amount)`, `applyCondition(content, ...)`, `effectiveDefense(content, unit)`, `simulate(content, ...)`, and the pure roll helpers that look up a condition.
- Lookups are by id and throw on unknown ids, as `getAbility` does now, so content validation errors read the same.

If the architect prefers a module-level registry (`setRulesContent(c)`), say so under "Requests to porter". It is a smaller diff, but it is global state and it would stop two campaigns running in one test process.

---

## rules/ (`src/rules/**`)

**What it does.** Grid tactics on a d20 system (D-043 to D-056): initiative, movement with terrain costs, area shapes, attacks and saves, conditions, heals, items, XP and level-ups, drops, fog-of-awareness AI with three intelligence tiers, and a Monte Carlo simulator. Seedable RNG, so every battle is reproducible.

**Files and roles.** `rng`, `dice` (pure, no content). `grid` (movement, terrain, units on tiles). `shapes` (area tiles). `units` (unit construction, XP and level-ups, conditions). `roll` (attack, save, damage maths). `battle` (creation, turn flow, awareness). `combat` (previews, validation, action resolution). `xp`, `drops`. `ai`. `sim`. `testkit` (test helpers). `types`. `index` (public surface plus a long rules-interpretation comment).

**Public API.** Documented in the header of `rules/index.ts`; it is accurate and is kept (trimmed of prototype names). Main entry points: `createBattle`, `startNextTurn`, `moveUnit`, `reachableTiles`, `previewAbility`, `validTargets`, `validateAction`, `resolveAction`, `chooseAction`, `runEnemyTurn`, `concludeBattle`, `simulate`, `createRng`, `scriptedRng`.

**Prototype-only hacks and stale text to remove**
- `combat.ts` `validateAction`: the message `'terrain abilities are not implemented in the prototype'`. The `terrain` verb exists in the types and the AI skips it. It is an engine gap (mini-phase step 3), so the message becomes a real implementation if the architect assigns it, otherwise a neutral "not supported yet" error.
- `rules/index.ts` header: the Wren/Frost Lance/Flame Cross examples in the "Rule interpretations" comment name prototype content. Reword to generic examples.
- `rules/testkit.ts` builds `hero('wren')`, `gloom`, `ember` from the prototype data. It becomes a fixture-backed helper (see tests below).
- No `window.*` globals, debug hooks, timeouts or `console` calls exist in `rules/`. (The `window.__battle` hack is in `scenes/BattleScene.ts`, which is the architect's.)

**Dead code and unused data**
- `ACTION_XP.buffApplied` is never read (combat hard-codes 6). Fix: read it.
- `Unit.move` is always `BASE_MOVE`; `unitMove` falls back to `BASE_MOVE` when it is 0. Keep (heroes and monsters may get per-unit Move later) but make base move content, not a constant import.
- `RollType 'none'` branch in `rollDamageEffect` is reachable only by a damage ability with `roll: 'none'`; no content uses it. Keep, add a test.
- `FxHint`, `ActionResult.fx` carry presentation hints into the engine. Acceptable (the cutaway needs them), keep.
- `MemoryKind 'saw-buff'` is written and never read by `perceive`. Keep (Cunning tier will use it); note as a gap.

**Cross-module reaching and campaign data in engine code**
- `types.ts`, `grid.ts`, `battle.ts`, `testkit.ts`: `TileName` from `art/keys`. Becomes `type TileId = string`.
- `units.ts`, `drops.ts`, `battle.ts`: `HeroProgress` from `state/session`. Moves into `rules/types.ts`.
- `battle.ts`: `getEncounter` and `EncounterDef`. `EncounterDef` includes `backdrop: 'field' | 'forest'` (an art key choice) and tiles typed to the art contract. Backdrop becomes a plain string id carried through to the scene.
- All of `roll.ts`, `ai.ts`, `combat.ts`, `sim.ts`, `grid.ts`, `units.ts`, `xp.ts`, `drops.ts`: direct `src/data` imports (see the summary).
- `data/types.ts` imports `DiceSpec` from `rules/dice` and `TileName` from `art/keys`: a circular rules and data dependency. The content type definitions (`AbilityDef`, `MonsterDef` and so on) are engine vocabulary and move into `src/rules/content.ts` (or wherever PORTING.md maps `data/types.ts`).

**Test coverage gaps** (108 tests: ai 24, combat 34, dice 7, grid 17, progression 30, sim 6)
- No direct tests for `shapes.ts` beyond the few in `grid.test.ts` (cone, line, diamond clipping at map edges, `self` ring).
- `battle.ts`: no test for `createBattle` naming duplicates (`Gloomling A/B`), pack waking by name, or `startNextTurn` with Burning kill that ends the battle on the hero side.
- `drops.ts`: `concludeBattle` on defeat and `applyDrops` into a bag with an existing count are thin.
- `roll.ts`: `riderTurnsOnSave` with `savedTurns` unset on a strong condition, and a damage ability with `roll: 'none'`.
- Items: using an item on a knocked-out ally (revive) and mana items at full mana.
- Nothing tests content integrity (every ability id in a learnset exists, every drop table item exists). That is the architect's schema validation (the `verify` gate), but the engine should expose `validateContent(content)` so it can be called from there.

---

## art/ (`src/art/**`)

**What it does.** Everything is drawn from code at boot, with no image files (D-007, D-058). `pixel.ts` is the toolkit (index-grid images, mirror, outline, palette swap, `Canvas`, `sheetFromFrames`). `rig.ts` is the parts-and-joints rig (capsule limbs, pinned stamps, wings, chains, `compose`). `battleRig.ts` builds the 64x64 cutaway sheets from the front reference at one 3/4 angle. `refs.ts` holds the approved front-facing references (model sheets). `mapSprites.ts`, `portraits.ts`, `tiles.ts`, `uiArt.ts`, `font.ts`, `backdrops.ts`, `fx.ts` generate the rest. `keys.ts` is the art contract (texture keys, sizes, frame orders). `palette.ts` is the master ramp table.

**Public API.** `generateAllTextures(scene)`; the contract constants in `keys.ts`; the toolkit exports above. `pixel.ts` mixes pure image functions with Phaser-bound `addSheet` and `sheetFromFrames`.

**Hacks and stale text to remove**
- `keys.ts`: comments `// placeholder hero "Wren"` and `// placeholder monster`.
- `index.ts`: the `generateAllTextures` body is a hard-coded list of three characters. It should become registration-driven (a campaign or art pack registers sheets), with the prototype's Wren, Gloomling and Emberling moved to a clearly labelled placeholder pack until the hero artist replaces them.
- `battleRig.ts` header and `WREN`/`wrenFrame`: prototype character names. Rename to the neutral hero-rig names only if the architect's PORTING.md says so; otherwise keep with a "placeholder" label (this is the proven rig; the hero artist replaces its content).

**Dead code**
- `generateRefs` and `RefKey` exist only for the gallery and model-sheet scenes. Keep (D-059's model sheets), but mark as dev-only.
- To be confirmed by a usage scan at port time: any exported `pixel.ts` helpers with no caller (`shear`, `innerEdge` and `mirrorV` have no callers; `rot90` and `wrapShift` are used by one file each). They are generic toolkit functions and cheap to keep, so I will keep them unless unused and untested, and then note them.

**Cross-module reaching / campaign data in engine code**
- `keys.ts` is a closed contract naming characters (`MapSpriteKey.hero`, `.gloomling`, `.emberling`, `.sage`), 12 fixed tiles, 3 backdrops, 4 condition icons, 3 FX. These are campaign art keys. For the swap test the toolkit and contract machinery stay in the engine, and the key sets become data registered by the content or art pack. The rules, UI and HUD must not import the closed key sets (see ui, hud).
- `art/palette.ts` has campaign palettes (`Fiend purple`, `Ember`) next to the master ramps.

**Test coverage gaps.** None exist. The pure parts (`Img`, `mirrorH`, `remap`, `outline`, `compose`, `capsule`, `blit`, `rng`) can be tested without Phaser, but `pixel.ts` imports Phaser at the top (a type-only use in `addSheet`). Split the Phaser-bound functions out, or use `import type`, so the pure toolkit runs under Vitest in node. I will add focused tests for the pure toolkit and a determinism test (same input produces the same pixel data).

---

## ui/ (`src/ui/index.ts`, 515 lines)

**What it does.** The UI kit: `PixelText` (bitmap font with shadow, alignment, wrap), `UiWindow` (9-slice banded window), `Menu` (cursor list driven by the unified input), `showDialogue` and `askDialogue` (the one text box, D-060, typewriter, paging, portrait), `StatBar`, `floatText`, `fadeTo`.

**Public API.** As listed; `TextOptions`, `MenuItem`, `MenuOptions`, `DialogueLine`, `UiColor`, `UI_DEPTH`, `addText`, `addWindow`, `wrapText`.

**Hacks and stale text to remove**
- Header comment says "UI KIT CONTRACT ... the art pass replaced the placeholder visuals". Reword as plain documentation.
- Hard-coded screen geometry: `const boxY = 224 - H - 4`, `DLG_W = 248`. The screen size lives in `config.ts` (`NATIVE_WIDTH`/`NATIVE_HEIGHT`). Replace the literals with the engine constants, or take the size from `scene.scale`. No behaviour change at 256x224.
- One file of 515 lines covers seven components. Split into `ui/text.ts`, `window.ts`, `menu.ts`, `dialogue.ts`, `statbar.ts`, `effects.ts` with `ui/index.ts` as the barrel, so imports stay `from '../ui'`. This is a structure change with no behaviour change.

**Dead code.** None found by inspection; confirm with a usage scan at port time.

**Cross-module reaching**
- Imports `platform/input` (the shared input hub), `art/keys` (`UiKey`, font constants), `art/font`, `art/uiArt`, `art/palette`, `art/pixel`. Reaching into art for the font and window textures is by design. The `input` singleton is a global (one hub per page); fine for one game, but note it for the "two Phaser games on one page" setup (the HUD game does not read input).
- `fadeTo(scene, next, ...)` takes a scene key string, so the UI kit navigates scenes. Acceptable; the architect's scene framework may want it to call the framework instead. Flag in PORTING.md.

**Test coverage gaps.** None. `wrapText` is a pure function (greedy wrap, hard-break of long words) and is the one piece that can be tested in node, so I will export it from its own file and test it. Phaser-bound components are covered by the architect's headless screenshot checks, not unit tests.

---

## platform/ (`src/platform/input.ts`, `scale.ts`)

**What it does.** `input` is one hub for keyboard and touch: seven actions (4 directions, confirm, cancel, menu), `onPress` with auto-repeat for directions, `heldDirection()` for walking. `attachTouchPad()` wires the HTML pad. `scale.ts` does integer device-pixel scaling for the main game and the HUD game, with `?dpr=` override, the `--col-w` and `--pad-k` CSS variables, and `detectTouchLayout()` (`?pad=1`, coarse pointer).

**Public API.** `input`, `Action`, `Direction`, `attachTouchPad`, `attachIntegerScaling`, `detectTouchLayout`.

**Hacks and stale text to remove.** None of the debug kind. Notes:
- `scale.ts` reads `#screen` and `#stack` by id, and throws if missing. The ids are the page contract with `index.html`, which the architect owns. Keep and document it.
- The `?dpr=` override is a deliberate dev feature (D-058), kept as is.
- `attachIntegerScaling` imports `HUD_*` and `NATIVE_*` from `config.ts`. That is the architect's file; the import path will follow PORTING.md.

**Dead code.** `Direction` and `Action` helpers: all used. `input.isHeld` has no caller in the prototype; keep, it is public API.

**Cross-module reaching.** Only `config`. Good.

**Test coverage gaps.** None. `input.ts` has pure state (held set, direction order, repeat timers) bound to `window` listeners at module load. I will make listener attachment explicit (`input.attach(window)`) only if the architect asks, because moving it would change when the listeners register; for now add unit tests with a fake `window` for press, release, direction priority and `releaseAll`, which need `vitest` jsdom or manual stubs. If jsdom is not in the architect's package.json, the tests stub `globalThis.window`.

---

## hud/ (`src/hud/HudScene.ts`, `HudBootScene.ts`, `bus.ts`)

**What it does.** The companion panel is its own small Phaser game under the main screen: a header (location, or turn order in battle) over a grid of party cards with portrait, level, conditions, and HP, MP and XP bars. `hudBus` is the only channel scenes use: `set`, `reset`, `subscribe`, `onCardTap`/`emitCardTap`.

**Public API.** `hudBus`, `HudState`, `HudPartyMember`, `HudTurnEntry`, `HudCondition`, `PARTY_SLOTS`, `HudMode`.

**Hacks and stale text to remove**
- `HudScene.current()`: `name: 'Wren'` hard-coded and `portraitKey: PortraitKey.hero`. This is the prototype's one-hero session. The panel should read the party from a provider the scene framework sets (for example `hudBus.setPartyProvider(() => HudPartyMember[])`), not from `session.hero`.
- `bus.ts`: default title `'Ishetar Outskirts'` (twice) is a campaign location. The default becomes an empty string, and the overworld scene sets its own title.
- `HudScene` imports `session` directly. Remove the import once the provider exists; behaviour in the slice is identical because the architect's overworld supplies the same party.
- Polling: `this.time.addEvent({ delay: 250, loop: true, callback: () => this.refresh() })` re-reads `session` every 250 ms because the panel has no change notification from the session. Keep the poll while a provider is polled, but the provider can also call `hudBus.set` to push. Document it; no behaviour change.
- `IconKey` (art contract) names exactly four conditions. `conditionChip` already falls back to a letter chip for unknown ids (`conditionChip`), so new conditions (Rooted, Asleep, stat shifts) work without art, and get icons when art adds them. I will add a test-free note in the file docs.
- `SIDE_COLOR`, card sizes and layout numbers are layout constants; keep.
- `HudBootScene` re-runs `generateAllTextures` for the panel's own copy of the textures, which doubles boot art cost. Not a hack, but a known cost: the architect may share a texture manager. Flag it.

**Dead code.** `HudMode 'other'` has no setter in the prototype; keep.

**Cross-module reaching.** `art/keys` (portrait and icon keys), `state/session`, `ui` (StatBar, text, window), `config`. After the change only `art`, `ui`, `config` remain.

**Test coverage gaps.** The bus is plain TypeScript and gets unit tests (merge on `set`, `reset`, unsubscribe, tap listeners). `HudScene` layout needs Phaser; it belongs to the screenshot checks.

---

## state/session.ts and scenes/cutawayContract.ts

These are mapped by the architect (PORTING.md). Review notes for them:

**`state/session.ts`** (save and session). `HeroProgress` should live in `rules/types.ts` (see above), and the session imports it. It is a one-hero session: `newSession()` hard-codes `wren`, level 3, HP 26, mana 12, the starting bag and the overworld start tile. Multi-hero party, party-wide `knockedOut`, a story-flag registry and the save `version` migrations are the architect's. Other notes: `SAVE_VERSION = 1` with an empty `migrate`; the localStorage key is `ishetar-slice-save-N` (campaign and slice name baked in; becomes a per-campaign key); `session` is a mutable module singleton; `loadFromSlot` swallows every error including a too-new save, so the UI cannot tell "empty" from "corrupt" from "newer version". The `skipCutaways` flag in the cutaway contract comment lives in `session.flags`, which is untyped.

**`scenes/cutawayContract.ts`.** Pure types plus the `CUTAWAY_DONE` event name. No hacks. The comments name "Wren" and "Frost Lance"-style examples (cosmetic). `battleKey` is a texture key string, which is already campaign-agnostic.

---

## data/ (not promoted by me)

Left to the architect as campaign content. Notes for the content split:

- `data/types.ts` holds the type definitions the engine needs. They move to the rules module (see above); the content folder keeps only values.
- `data/index.ts` holds the `get*` lookups. They become the `RulesContent` accessors in the engine.
- `TERRAIN`, `MOVE_COSTS`, `BASE_MOVE`, `AI_PROFILES`, `AI_TIERS`, `ALERT_*`, `KO_POINTS`, `XP_*`, `ACTION_XP`, `KILL_BONUS`, `levelGapMultiplier` (a function, in a data file), `NEXT_BATTLE_BONUS` and `MAX_DROP_CHANCE` are rules-system tuning, not per-campaign content in the strict sense. My proposal is that they ship as a **default ruleset** in the engine that a campaign may override field by field. `levelGapMultiplier` becomes a table (`levelGap: { ge: ..., mult }`) so it is data, not code.
- The tests need a small, stable fixture instead of the live campaign data, so balance changes in content never break engine tests. I will create it under `src/rules/__fixtures__/` as a copy of the prototype's content (Wren, Gloomling, Emberling and their abilities), owned by the rules tests.

---

## Test porting plan

1. All 108 tests move beside the code and run against `src/rules/__fixtures__/` content, passed in through the new interface. No test imports `src/data`, `content/` or `art/`.
2. The testkit gains a `fixtureContent` export and keeps the `hero`, `gloom`, `ember`, `arena` helpers.
3. New tests are added for the gaps above, plus tests for each engine gap if assigned.
4. `npm run typecheck` and `npm test` stay green after every commit.

## Behaviour changes

Everything below changes what the prototype did. The 108 prototype tests pass with only import and data-model edits (instance equality now includes `magnitude`, damage-over-time events are `dot`, a turn has `actions`).

1. **Support XP on allies.** Heals, buffs, cleanses and restores on another hero now earn the healer action XP (D-051 says heals and buffs scale by the highest enemy level). The prototype filtered every ally target out as "friendly fire", so only self-targeted support paid. Friendly fire from damage still earns nothing.
2. **Damage-over-time knock-outs clear conditions**, like every other knock-out (the prototype left Burning on a unit it had just downed).
3. **Buff XP reads the tuning** (`buffApplied`, value 6): no numeric change.
4. **The "terrain abilities are not implemented" error is gone**; terrain abilities place zones (5.3.7).
5. **A unit mid-turn is no longer given a second plan by the AI after it has acted** (`chooseAction` returns idle when the turn's actions are spent, and holds still after an action): needed for Steady Hands, no change for one-action units.
6. **A weak buff on a boss is not capped**; the boss turn cap applies to weak debuffs only (power-curve 7.3 is about control and damage over time).
7. **Cleanse only lands when the effect does**: not on a miss or a passed save (the spec was silent).

Everything else the building blocks add (condition magnitudes, stat shifts, immunities, Rooted, Asleep, boss weakening, cleanse, gates, Steady Hands, XP value and role bonus, zones, waves, fleeing, tags, loadout, gear and rune) is new behaviour behind new content fields, so existing content plays as before.
