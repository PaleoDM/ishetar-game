# Ishetar engine architecture

*The source of truth for how the engine is built and how campaign content is written. Owned by the engine architect. Decisions it rests on: D-005 and D-006 (three layers, the swap test), D-043 to D-061 (the rules and the two presentation rules), D-058 (technical choices), D-063 (promote, then rebuild scenes on a framework), D-064 to D-075, D-207 and D-208 (XP and levelling; levels after the battle), D-210 and D-211 (items and drops), D-212 (escalating aggression), D-249 (the party moves together) and D-250 (the enemy leash) and D-201 (Chapters 2 to 10 removed). Where this file and the code disagree, the code is wrong or this file is stale: fix one of them in the same commit.*

**Contents**
1. [Layers and the swap test](#1-layers-and-the-swap-test)
2. [Repository layout](#2-repository-layout)
3. [The campaign content format](#3-the-campaign-content-format)
4. [Validation](#4-validation)
5. [Runtime: boot, session, art](#5-runtime-boot-session-art)
6. [The scene framework](#6-the-scene-framework)
7. [Story events](#7-story-events)
8. [Battles and the rules engine](#8-battles-and-the-rules-engine)
9. [Saves](#9-saves)
10. [Extension rules for future campaigns](#10-extension-rules-for-future-campaigns)
11. [Open questions](#11-open-questions)

---

## 1. Layers and the swap test

Three layers (D-005):

| Layer | Where | What it is |
|---|---|---|
| **Engine** | `src/` | Rules, battles, scenes, UI, screen drawing, the content compiler, saves, story events. Knows nothing about any campaign. |
| **Content** | `content/<campaign>/*.json` | One folder of data per campaign: heroes, monsters, abilities, items, maps, encounters, dialogue, story events. |
| **Art generator** | toolkit in `src/art/`, designs in the campaign's art pack | Code that draws every sprite, tile and effect from parts, joints and palettes (D-007, D-059). |

**The swap test (D-006): changing content never needs engine code.** It is enforced four ways, so a mistake shows up as a failing check, not a quiet coupling:

1. **One import rule.** Nothing under `src/` imports anything under `content/`, except `src/campaign/load.ts` (by glob, choosing the folder by id at run time) and the test helper `src/campaign/testing.ts`. The rules engine reads content only through the registry in `src/campaign/index.ts`.
2. **Ids, not code.** Content refers to everything by string id: other content (`"ability": "frost-lance"`), engine building blocks (`"verb": "debuff"`, `"kind": "extra-action-if-stationary"`), and art (`"art": "gloomling"`, resolved through the art pack's catalog). The engine has no tables keyed by content ids. (The prototype's `battle/keys.ts`, which mapped `'wren'` to a texture, is the kind of leak this rules out.)
3. **`npm run validate-content`** compiles every campaign folder and fails on any unknown id, unknown key, broken reference or malformed map (§4).
4. **Two campaigns.** `content/slice/` (the pre-production slice as data, plus building-block test content) and `content/ishetar/` (the real game) run on the same engine. The slice is the standing proof: if a change makes the engine assume something about Ishetar, the slice breaks.

**Import layers** (an arrow is "may import"):

```
src/config.ts   constants only (screen size, tile size, panel sizes)
src/campaign    zod + its own files, audio/schema  content types, schemas, compiler, registry, loader
src/rules       src/campaign                   pure rules engine (no Phaser, no art)
src/platform    Phaser, config                 input hub, integer scaling
src/audio       zod; WebAudio (engine, synth)  music and sound-effect formats, sequencer, chiptune synth, the audio service
src/art         Phaser, config                 the art toolkit and generators
src/ui          Phaser, art, audio, platform   text, windows, menus, the dialogue box
src/hud         Phaser, art, ui                the companion panel (its own Phaser game)
src/engine      everything above               boot, session, saves, story events, scenes, battle glue
```

---

## 2. Repository layout

```
ishetar/
  index.html          the game page (phone layout: screen, panel, controls)
  dev.html            desktop + Razr preview side by side
  gallery.html        dev-only art review (the page module is content/<pack>/art/review.ts)
  vite.config.ts      dev server on 5174, the /__snap QA plugin
  scripts/
    validate-content.mjs
    snap-art.mjs      headless renders of the art review page to .snaps/art/
  docs/
    architecture.md   this file
  qa/                 verify (the gate), screenshot baselines, the balance runner (qa/README.md)
  tools/              the art tools (Python): art-tiles, art-map, art-battle, art-portrait, art-title, art-review, original-ref
  content/
    slice/            the test campaign (frozen values; see §3.10)
    ishetar/          the real campaign (status "playable"): Chapters 1 and 2. Chapter 3 onward has no story (D-201); the
                      kept maps, encounters and monsters from those chapters are unused (see the README)
  src/
    main.ts           entry: calls engine/boot
    config.ts
    campaign/         types.ts schema.ts compile.ts index.ts load.ts testing.ts dice.ts
    rules/            the rules engine
    art/ ui/ platform/ hud/   promoted modules; ui/ also has the DOM overlays (domOverlay.ts)
    engine/
      boot.ts         load the campaign, start both Phaser games
      routes.ts       URL shortcuts
      art.ts          art ids -> texture keys (through the catalog), the boot texture check
      artPack.ts      loads content/<pack>/art/index.ts by glob and pack id
      session.ts      the running game's state, new game, rest, battle write-back, play time
      save.ts         save slots, versioned, migrations, sanitizing
      saveCode.ts     save export/import: the text code, the checksum, the import checks
      slots.ts        the save-select data: slot listing, newest slot, time formatting
      settings.ts     the device-wide player settings store (not save data)
      party.ts        the party as the companion panel sees it (the panel's provider)
      story/          conditions, the runner, dialogue line resolution
      field/          field-map helpers (path finding)
      battle/         cutaway bridge, battle messages, the result log, battle URL params
      scenes/         Boot, Title, Saves (save select), Field, Battle, Cutaway, Cutscene, the pause menu, the settings list
```

---

## 3. The campaign content format

### 3.1 Folder and file rules

A campaign is one folder, `content/<id>/`. The folder name is the campaign id.

- **Three singleton files** at the root: `campaign.json` (the manifest), `rules.json` (rules tuning), `movement.json` (movement types and terrain costs). All three are required.
- **Collections**, each either one file `<collection>.json` or a folder `<collection>/*.json` (both may exist; they merge). A file holds **one entity or an array of entities**. A folder file that holds a single entity must be named after its id (`heroes/wren.json` holds `"id": "wren"`).
  - `terrain`, `conditions`, `zones`, `abilities`, `items`, `gear`, `runes`, `heroes`, `monsters`, `drops`, `npcs`, `encounters`, `maps`, `dialogue`, `illustrations`, `events`.
  - Collections are one level deep. Any other file is an error.
- **`art/`** holds the art pack: `art/catalog.json` (art ids -> texture keys, §5.3) and, once the pack split lands, the pack's generator code (`art/index.ts`).
- **Ids** use letters, digits, `-` and `_`. They are unique within a collection. Flags and vars may also use `:` and `.`.
- **Every object is strict**: an unknown key is an error (a typo never silently does nothing). Optional fields have defaults, listed below as `field = default`.
- **Dice** are strings: `"1d8"`, `"4+1d4"`, `"2d6+3"`, or a whole number (`10`).
- **Stat rows** are an object (`{ "maxHp": 26, "maxMana": 12, "attack": 5, "defense": 14, "magic": 13, "resilience": 3, "speed": 2 }`) or the array `[HP, Pool, Attack, Defense, Magic, Resilience, Speed]`. Attack, Resilience and Speed are modifiers; Defense and Magic are target numbers (D-043).
- **Map rows** are strings, one character per tile, read through a legend. Every terrain may declare a default `char`; a map's `legend` adds or overrides characters.
- A campaign folder has a **status** (§3.2): `stub`, `building` or `playable`. A **stub** (`"status": "stub"`, and nothing else in the folder but `campaign.json` and its art pack) is checked but not compiled or played. Its art pack may come first (designs awaiting approval, title art); with no content to check it against, its `art/catalog.json` is checked for shape only. A **building** campaign holds whatever content exists so far and is validated and compiled in full, but is never played (§3.2).

### 3.2 `campaign.json` (manifest)

| Field | Meaning |
|---|---|
| `id`, `name` | Folder id; display name. |
| `formatVersion` | `1`. Bumped when the format changes incompatibly (§10.3). |
| `status = "playable"` | `"stub"`, `"building"` or `"playable"`; see the status table below. |
| `artPack` | Campaign folder whose `art/` this campaign draws with (usually its own id). |
| `levelCap` | The level cap, **for a campaign without `chapters`** (the slice: 7). A campaign with `chapters` must not set it (a compile error): its cap is the current chapter's, and the compiled `manifest.levelCap` is the highest chapter's, so the two cannot disagree. Growth tables shorter than the highest cap warn. |
| `chapters` | Optional list, in order, of `{ label, title, levelCap }` (D-303). `label` is the save card's chapter ("Chapter 2"); `title` and `levelCap` make the chapter card ("CHAPTER 2" over "Level Cap: 5"). `session.chapter` (1-based) says which one the party is in, and **the chapter's `levelCap` is the one level cap in force** (D-275): Ishetar is 4 in Chapter 1 and 5 in Chapter 2, until the Chapter 2 card plays the party is capped at 4. A chapter's cap may not be lower than the one before. The rules read it through `levelCapNow()` (`campaign/index.ts`), which asks the session's chapter (`setChapterSource`, registered by `engine/session.ts`; Chapter 1 where there is no session, as in rules tests); `maxLevelOf(hero)` is that cap or the end of the hero's own growth table, whichever is lower. A hero at the cap banks no XP, as before. Ishetar has two. A campaign without it has no chapters (the slice): `chapterLabel` is null and no card plays. |
| `partySize`, `guestSeats` | Five heroes and one guest seat for Ishetar (storyboard §4.6). |
| `panelTitle = ""` | Companion-panel title when nothing better applies. |
| `start` | `{ map, spot, party: [{ hero, level }], bag: { item: count }, flags }`: the new-game state. Playable only. |
| `music` | Optional `{ title?, victory?, levelUp? }`: track ids (§12) for the title theme and the two jingles. |
| `defeatSpot` | `{ map, spot }`: where the party wakes after a defeat if no defeat event moves it. Playable only. |
| `notes = ""` | Free text. Stub and building only. |

**Status.** A campaign folder moves through three statuses. Only the compiler's `CompileResult.campaign` is ever booted, counted or battled, and it is non-null for `playable` alone, so a folder that is not playable cannot be run by accident.

| Status | Holds | Validated | Compiled | Booted (default or `?campaign=`) | Balance runner |
|---|---|---|---|---|---|
| `stub` | `campaign.json` and `art/` only | the manifest, and the art catalog's shape | no | no | reported as a stub, skipped |
| `building` | any content that exists, with or without a `start` and `defeatSpot` | every file, every reference (as `playable`) | yes: `CompileResult.building` (`campaign` stays `null`) | no: skipped by the default boot, refused by `?campaign=` | reported as building, skipped; a `targets.json` entry for it fails the run |
| `playable` | a full campaign | everything, including the start state | yes: `CompileResult.campaign` | yes | runs |

- **Why `building` exists.** A campaign's rules base (rules, movement, terrain, conditions, zones) and later its heroes, abilities and monsters are authored chapter by chapter, long before there is a map to start on. A `stub` may not hold them; `playable` would demand a start state and every art id. `building` lets the content be validated and tested as it is written without ever being booted half-finished.
- **What is relaxed.** A building manifest may have no `start` or `defeatSpot` yet; once it has them (both together) they are checked exactly as a playable one's, so flipping the status is the last step. An art id that is not in the art catalog yet (tiles, icons, overlays, effects, characters, backdrops, objects, illustrations) is **one warning** listing the missing ids, not an error. Everything else is checked as for `playable`: unknown keys, duplicate ids, every cross-reference, map and encounter shape, story actions.
- **Going live.** Set `"status": "playable"` (or remove it), add `start` and `defeatSpot`, and drop `notes`. Every relaxation above becomes an error, so a campaign cannot go live with art undrawn or nowhere to start.
- **The default boot** (`DEFAULT_CAMPAIGNS` in `engine/routes.ts`) tries `ishetar`, then `slice`, and takes the first that compiles as playable. Since Q-17 `content/ishetar` is `playable`, so the bare URL plays Ishetar (title, save select, Chapter 1); the slice stays one param away at `?campaign=slice`, and every slice route and screenshot case names it. `npm run validate-content` prints a building campaign as `◐`.

### 3.3 Rules tuning: `rules.json` and `movement.json`

`rules.json` holds every balance number the rules engine uses. Nothing balance-related lives in engine code. A new campaign copies one and retunes it.

**What moves hit and save chances.** Neither `rules.json` nor any other tuning file holds a hit or save scale: the odds are fixed by the d20 formulas (power-curve §3.1) and by the Attack, Defense, Magic and Resilience numbers on the heroes' growth tables and the monsters. Retuning the odds means editing those stat tables (power-curve §2). What `rules.json` does shape is the XP numbers (`xp`, D-207), the AI's guess at stats it cannot see (`ai.guess`), and the land-effect cap (`landEffectCap`). `content/ishetar` is tuned to the guide: its XP is systems-spec §1, its land effects are +1 (§9), its condition magnitudes are ±2 with damage over time scaled by the rider, and its `ai.guess` is the level-5 hero (power-curve §2.2).

| Section | Fields |
|---|---|
| `abilitySlots` | Equipped slots per hero (D-047: 4; slot 1 is the free attack, D-048). |
| `freeAttack` | Optional `{ dieAt: [5, 11] }` (D-048, D-291, D-301, D-369): the free attack (an ability with `cost` 0 and verb `damage`) gains one more die of its own size at each of these levels, like a 5e cantrip: Eldritch Blast and Punch 1d10, 2d10, 3d10; Shillelagh 1d8, 2d8, 3d8; Sacred Flame and Psychic Dagger 1d6, 2d6, 3d6. The damage an ability adds while its user holds a condition (`bonusDamage`: Psychic Dagger's Hidden, +1d10, +2d10, +3d10) grows with it. It goes by the unit's level, so a monster of level 5 (D-369: enemy level is a tuning lever) grows the same way, for every one of its free attacks. Nothing changes below the first step. In code: `freeAttackDice(rules, ability, level)` and `addDice` (`campaign/index.ts`), used by `abilityDamage` and `bonusDamageDice` (rules) and by the cards (`abilityText.ts`, which reads the dice at the card's `level`; with no level it shows the first step and says it grows). |
| `xp` | D-207, systems-spec §1. `firstLevel` (XP from level 1 to 2: 50) and `perLevel` (every later level: 100; a hero's `xp` is toward the next level, `xpToNext(level)`); optional `toLevel` `{ "5": 250 }` (XP to reach a named level where it isn't those two: level 5 costs 250, D-278; `xpNeeded(xp, level)` is the pure form); `action` `{ works: 5, fails: 3, perPoint: 2, perExtraTarget: 3, cap: 10 }` (an action that works, one that misses or is resisted, per MP or Ki spent, per extra target of an area ability, the most one action earns before kill bonuses); `kill` `{ helper: 5, boss: 20 }` (each hero who helped when an enemy falls); `together` `{ halfAt: 0.5, zeroAt: 1 }` (D-249: a hero half a level or more ahead of the party's lowest hero, counting XP toward the next level, earns half; a full level ahead, nothing, and no award carries it past that; a hero still at level 1 always earns in full; the card reads XP- while it's earning less). No level-gap table, no X(L) table, no role multipliers: D-051's are gone. |
| `drops` | `nextBattleBonus` (the bad-luck bonus added to every chance after a one-drop battle), `maxChance` (the most a bonus can lift a chance to; an enemy's own chance is never lowered by it): D-053. |
| `ai` | `leash` `{ base: 5 }` (D-250, optional: an enemy advances only once a hero is within `base` + the round number squares, Manhattan, checked every turn; until then it keeps its square but still acts from it; an encounter's `leash` replaces `base`; a `charge` enemy has none); `aggression` (D-212): `commitRound` (4) and four ramps `{ from, to }`, each linear from `from` in round 1 to `to` in the commit round and flat after (`rampAt`): `safety` (the weight on the unit's own safety and cover, 1.6 down to 0.1), `approach` (its pull toward the party, 0.3 up to 1.5), `focus` (how hard it goes for the best target, 0.5 up to 1.5) and `pace` (the share of its Move it will use to advance, 0.5 up to 1); `koPoints`; `guess` (what a non-Tactical AI assumes about stats it can't see); `profiles` (D-054 personalities, by id); `tiers` (Instinct, Cunning, Tactical, by id). |
| `landEffectCap` | D-046: land effect never exceeds +2. |

`movement.json`: `baseMove` (everyone's Move, 6, D-045); `kinds` (terrain kinds: `open`, `rough`, `water`, `blocked`, and any a campaign adds, such as `sand`); `cost[moveType][kind]` (Move to enter; `null` = can't enter); `fieldMoveType` (how the party walks on hubs and overland maps). New movement types are data (D-045).

### 3.4 Terrain, conditions, zones

**`terrain`**: `{ id, kind, defense = 0, resilience = 0, label, tile, animate?, char? }`. `kind` is from `movement.json`; `defense`/`resilience` are the land effect (D-046); `tile` is a tile art id; `animate` cycles tile art ids (water); `char` is its default legend character. A tile's art and its terrain are one thing (D-056).

**`conditions`** (D-043): `{ id, name, shortName?, kind: buff|debuff, strength: weak|strong, icon, magnitude = 0, shifts = {}, skipsTurn?, endsOnDamage?, endsOnAttack?, endsOnHit?, dot?, hot?, rooted?, halvesDamage?, endsAtTurnStart?, aiValue, description }`.
- **Magnitudes.** `shifts` gives each stat a sign (or multiplier); the shift is `shifts[stat] × magnitude`. Barkskin: `{ defense: 1 }`, magnitude 2. Shifts add with no cap, as in the original (Hidden and Barkskin together are +4 Defense). A damage-over-time condition (`dot`) deals `magnitude` damage at the start of its holder's turn. A rider can override the magnitude, flat or by the source's level (§3.5), which is how damage over time scales with level.
- **The set is the original's five** (D-260): Held (`skipsTurn`), Poisoned (`dot`), Barkskin (`shifts`), Hidden (`shifts` + `endsOnAttack` + `endsOnDamage`; a rider that lasts until broken), Exposed (`shifts` + `endsOnHit`). The slice keeps a few test ones (Burning, Guarded, Blessed).
- **Chapter 2's flags** (piece 4, all data). `hot` heals `magnitude` HP at the start of the holder's turn, never past full (a `hot` turn event, only when something was healed); a buff, so a debuff cleanse leaves it alone. `rooted` makes `unitMove` 0, so no reachable tile but its own and `moveUnit` refuses (Snared is `dot` plus `rooted`; it can still act, and the AI holds still). `halvesDamage` halves what the unit takes, rounded down, minimum 1: `incomingDamage(u, n)` in `units.ts`, applied to ability hits, zone hits and damage over time. `endsAtTurnStart` removes the condition as the holder's next turn begins, before damage over time, so it never halves a tick (Uncanny Dodge). Spored is plain `dot` under its own id, so it sits beside Poisoned; Fear is `shifts { attack: -1, defense: -1 }` at magnitude 2. A rider's `savedMagnitude` (Fear: 1) lands the condition on a passed save for its full duration at that magnitude, instead of halving or cancelling it (`rollRiderTurns` and `rollRiderMagnitude` take `passed`). Shielded (Shield Ally, D-374) is Barkskin's numbers under its own id and name, so the two stack.
- **Strength** (§7.2): a passed save halves a weak condition (minimum 1 turn) and cancels a strong one, unless the rider says otherwise (`savedTurns`). A rider's duration can also be dice or until broken, and its magnitude dice (the next block).
- **Bosses** take conditions exactly as anyone does (D-259).

**`zones`**: `{ id, name, overlay, extraMoveCost = 0, groundOnly = false, damageOnEnter?, damageAtTurnStart?, save = false, affects: enemies|allies, follows?: { radius }, aiAvoid = 0, description }`. An ability places a zone on its shape's tiles for a number of turns (Entangle); a `follows` zone covers the diamond around its caster instead and moves with it (Spirit Guardians, §8.2). Its damage hits the side `affects` names, relative to the caster; entering triggers once per move, not per tile.

### 3.5 Abilities

`abilities`: one shared library for heroes and monsters (D-017, D-047).

| Field | Meaning |
|---|---|
| `id`, `name`, `description = ""` | |
| `verb` | `damage`, `heal`, `buff`, `debuff`, `restore` (a cleanse). The verb is the ability's job. The card's Type label comes from the roll and the verb (D-256): Attack, Spell Save, Heal, Buff, Debuff, Cleanse, Terrain, Special. |
| `shape` | `single`, `cross` (5), `square` (3×3) (D-049). |
| `range` | Placement range. |
| `target` | `self`, `enemy`, `ally`, `ground` (what the player aims at). |
| `cost` | Pool cost (Mana or Ki); 0 = free. |
| `roll` | `attack` (the attacker rolls d20 + Attack vs Defense: can miss, and crits only on a natural 20), `save` (the target rolls d20 + Resilience vs the caster's Magic: always lands, half on a pass), `none` (D-043). |
| `damage?` | Dice. |
| `heal?` | Dice. |
| `healPerLevel?` | `{ plus?: stat }` (D-253): the heal grows with its caster, `heal`'s dice rolled once per caster level plus the caster's own stat (buffs and debuffs don't count). `abilityHeal` works it out; cards show it at the hero's level. Cure Light Wounds is `1d8` + Resilience, Healing Hands `1d4` + Resilience; the divine wisp's own Cure Light Wounds (`wisp-cure-light-wounds`) keeps the original's 2d6. |
| `condition?` | The rider: `{ id, turns, savedTurns?, magnitude?, magnitudeByLevel? }`. Lands on a hit, on a failed save (weakened on a pass), or always for `roll: none`. `turns` is a number, dice rolled each time it lands (`"1d4"`, `"1d4+2"`), or `"until-broken"`; `savedTurns` is the fixed duration on a passed save; `magnitude` may be dice rolled once and kept (§5.3.9). |
| `cleanse?` | `{ kinds = ["debuff"], ids? }`: removes every qualifying condition from an ally, never just some (D-261: Restoration and Celestial Tears take every debuff, never a buff). |
| `zone?` | `{ id, turns }`: an ability that also places a zone (Entangle; `turns` may be dice). A self-cast buff with only a zone is allowed (Spirit Guardians). |
| `flurry?` | `{ ability, blows }`: plays `ability` up to `blows` times in one action, one target per blow (Flurry of Blows; §8.2). The ability needs no `damage` of its own: the card shows the blow's. |
| `bonusDamage?` | `[{ userHas, damage }]`: extra dice while the user holds a condition (Psychic Dagger adds 1d10 while Hidden). Rolled after the ability's own dice; a crit maxes and re-rolls them. |
| `gates = {}` | `{ userLacks? }`: Hide can't be used while Hidden. |
| `friendlyFire` | `enemies` or `allies`: which side in the area is affected. Nothing hits both sides (D-260). |
| `fx` | Fx art id, or `"none"`. |

### 3.6 Heroes, monsters, items, gear, runes, drops

**`heroes`** (one file each is the convention): `{ id, name, className = "", moveType, art, poolName = "Mana", growth: [stat rows, level 1 first], learnset: [{ level, ability }], traits = [], guest = false, description }`. `growth` is the exact stats at every level, the same in every playthrough (D-052); its length is the hero's own top level, which the current chapter's level cap (§3.2) can hold lower. The learnset draws from the shared library (D-047); until the player picks (the relearner), the first learned abilities fill the slots in order, and slot 1 is the free attack (D-048), always a hero's first learned ability. `poolName` is what the UI calls the pool (`"Ki"` for Vicas, `""` for none). `guest: true` marks guest-seat characters (storyboard §4.6).

**`monsters`**: `{ id, name, level, profile, tier, moveType, art, stats, abilities, traits = [], boss = false, drops = null, description }`. `profile` and `tier` are AI ids from `rules.json` (D-054). Monsters use the same ability library and aren't limited to four. `boss` only sets the kill bonus (`rules.xp.kill.boss`).

**Traits** (heroes, monsters, gear): a list of engine building blocks, each `{ kind, ... }`:
- `extra-action-if-stationary` `{ actions }`: Azrael's Steady Hands (D-045, D-070).
- `extra-turn` `{ slots }`: extra turns each round (boss pacing, D-083); see §8.2.
- The original's accessories (D-210), each once a battle (`Unit.spent` lists the ones already used; a unit is built fresh for every battle): `first-attack-bonus` `{ amount }` (Ambusher's Ring: +Attack on the first attack action, every roll of it), `first-heal-bonus` `{ amount }` (Healer's Pendant: +amount to each target's roll of the first ability heal; never a potion, as in the original, D-261), `first-save-bonus` `{ amount }` (Wardstone: +Resilience on the first save the unit rolls against a spell; an attack that rolls no save does not spend it, and a terrain zone's save is not covered), `first-kill-heal` `{ amount }` (Bloodstone: heals the unit on its first killing blow by an action). `initiative-bonus` `{ amount }` (Swift Anklet) is permanent: it adds to every initiative roll and shows in the roll. `ActionResult.gear` lists what took effect, for the scene's line.

**`items`** (D-053): `{ id, name, rarity, heal?, revives = false, restoreMana?, cleanse?, description }`. An item needs a heal, a Mana restore or a cleanse. Using one is the unit's action, on itself or an adjacent ally, and every item can also be used from the field menu.

**`gear`**: `{ id, name, traits, description }`. Rule-bending, never a number, each unique (D-053). **`runes`**: `{ id, name, stat, amount = 1, description }`, placed by hand. `stat` is a stat or `damage`: a flat bonus to every damage roll of the holder (the original's +1 Damage Rune; `Unit.damageBonus`, added to the ability's damage before a passed save halves it; zone damage does not get it). Both are equipped at the blacksmith.

**Loadouts: the blacksmith and the relearner** (Q-6, built). A hero's persisted choices live in `HeroProgress` (§9): `gear` and `rune` (ids or null) and `equipped` (the ability ids in slot order, slot 1 first; `[]` means "the default, the first learned abilities in order"). `session.gear` and `session.runes` are the party's unequipped pool.
- **Blacksmith** (`scenes/blacksmithMenu.ts`; rules in `engine/loadout.ts`, pure and tested). Pick a hero (skipped for a party of one), then Gear or Rune, then a piece from the pack, or Take off. Equipping puts the hero's old piece back in the pack. Gear is unique, so a piece another hero holds is offered too (marked with that hero's name) and, if chosen, moves after a Yes/No question in the text box. A rune is only taken from the pack (several copies of one rune are one choice). The read-out under the list shows the highlighted piece's name, one plain line per trait or the rune's `+N Stat` (`engine/loadoutText.ts`, built from the content so a new trait kind needs a line there or it will not compile), and its description. The roster is fitted; the guest seat keeps what the story gave it.
- **Relearner** (`scenes/relearnerMenu.ts`; rules `heroSlots`, `slotChoices`, `assignSlot` in `rules/units.ts`). Pick a hero, then a slot, then any learned ability. Slot 1 is shown but never changes (D-048), and the free attack is never offered for the other slots. An ability already in another slot trades places with this one; an empty slot (a hero with fewer equipped abilities than slots) takes only an ability that is not equipped yet. A hero has `min(abilitySlots, learned)` slots. Each ability shows its cost in the hero's pool name (or "Free"), its verb, shape and range, and its description. The first change writes a full explicit `equipped` list; battles already build their units from it (`createHeroUnit`), and a hero who chose keeps the choice on level-up, new abilities taking open slots only.
- **Presentation (shared, `scenes/serviceKit.ts`).** A scrolling list (`Menu`, with the new `maxVisible` option: five rows, arrows in the window's corner when there is more) over an `InfoPanel` (`src/ui/infoPanel.ts`, a window of wrapped lines with a hero tag in its corner), both in the field menu's SNES window style at native 256x224 and clear of the text box. The NPC who opened the service speaks every line in the one text box under their own name and portrait (D-060), from the generic lines in `scenes/serviceText.ts`; the windows show the state, the box says what just happened (D-061). The menus are driven by the input hub, so the keyboard and the touch pad both work (A selects, B backs out one level).

**`drops`**: `{ id, chance, entries: [{ item | gear, weight }] }`. A monster names its table. `chance` is the default chance an enemy drops something; an encounter's enemy entry may set its own (`dropChance`), which is how Chapter 1's one table (`chapter-1-drops`, D-211) gives each enemy in each battle its own chance. An entry is an `item` (it goes in the bag) or a piece of `gear` (it goes in the party's gear pool). A piece of gear the party already has (the pool, or worn by a hero) is off the table: no duplicates (`rollDrops(state, rng, carryBonus, ownedGear)`). Runes never drop. The per-battle guarantees and the bad-luck bonus are rules (D-053), tuned in `rules.json`.

### 3.7 Encounters (battle maps and waves)

`encounters` (one file each): `{ id, name, backdrop, music?, legend = {}, rows, heroStarts, guestStart?, difficulty?, party?, enemies, props = [], waves = [] }`. `music` is a track id (§12) that starts with the battle.
- `backdrop` is the cutaway's backdrop art id.
- `heroStarts` are taken in party order; the guest uses `guestStart` or the next free start.
- `props` (`[{ art, x, y }]`; optional) is scenery lying on the battle map (Q-26b): Meris on the field at the South Gate, Quetzi at the shrine. `art` is a character art id whose map sprite is drawn on its side, under the standing units. A prop is not a unit: it never acts, can't be targeted and takes no turn, and its tile can't be entered by anyone (`stepCost` is infinite there), so it can wall off a corridor. Like a unit, it needs an in-bounds tile that nothing else uses, and the art id must exist and have a map sprite. `BattleState.props` carries them; `BattleScene.drawProps` draws them.
- `difficulty` (`normal`, `hard` or `boss`; optional) is the tier the encounter is tuned as (power-curve §11.2). `party` (`[{ hero, level }]`; optional) is the party it is tuned for. Both are QA data: the game ignores them, and the real party fights. The balance runner (`qa/README.md`) judges an encounter against its tier's bands with its `party` (default: the campaign's start party, cut to the number of `heroStarts`); with no `difficulty` it only measures. `party` heroes must exist and the levels must be inside their growth tables.
- `enemies` are the first wave: `{ monster, x, y, pack?, tag?, dropChance? }`. Every enemy acts from round 1, holding its square until a hero is within its leash (D-250), and grows bolder each round (D-212: no asleep state, no waking); `tag` is a handle for story events ("when the master goes down").
- `waves`: `{ id, trigger, enemies }`, with `trigger` one of `{ "type": "cleared" }` (when the field is clear), `{ "type": "round", "round": n }` (at that round, or sooner if the field is cleared first), `{ "type": "event" }` (only when a story event spawns it). The battle is won when every enemy is down and no cleared- or round-triggered wave is left (D-050 still holds for the last wave).

### 3.8 Field maps: hubs and overland (D-055)

`maps` (one file each): `{ id, name, kind: hub|overland, music?, legend = {}, rows, patches = [], entities = [], spots = {} }`. `music` is a track id (§12) that starts when the party is on the map; leaving it out lets the music carry on.
- **Entities** are everything placed on the map: `{ id, kind: npc|object|marker, npc?, art?, at, facing = down, solid = true, when?, idle? }`. An `npc` entity names an NPC definition (its art and portrait come from there); an `object` is scenery with object art (shrine, sign); a `marker` is a character sprite with no NPC behind it, such as a monster pack that starts a battle. `when` is a story condition: the entity is shown only while it holds, re-checked after every story event (so a cleared pack disappears and comes back when its flag clears). `idle`: `step` (walk-cycle in place), `sway` (turns now and then), `none`. Defaults: npc `sway`, marker `step`, object `none`.
- **Patches** are rows that replace part of the map while a condition holds: `{ when, at, rows }`. With entity `when`s, they make one hub that changes with the story (D-055) instead of copies per stage. Hub stages are a var, `stage:<map>`, set by the `setStage` action.
- **Spots** are named positions for the start, warps and story moves: `{ x, y, facing = down }`.
- Hub-only and overland-only behaviour is data, not a scene type: a hub has NPC services; an overland map has markers, offering-marker shrines and hidden runes. Both run in the one field scene (§6).

**`npcs`**: `{ id, name, art, portrait?, services = [], description }`. `portrait` defaults to the art's own portrait. `services` lists engine building blocks the NPC offers (`rest`, `save`, `blacksmith`, `relearner`), opened by a story action.

### 3.9 Dialogue, illustrations, story events

**`dialogue`**: `{ id, lines: [{ speaker?, label?, portrait?, text }] }`. `speaker` is an NPC or hero id (the box shows its name and portrait); `label` is a plain name ("Sign"); `portrait` (a character art id) overrides. Every line goes through the one text box (D-060).

**`text.json`** (optional, Q-22): `{ "<story-script id>": "text" | ["label", ...] }`. Every player-facing string of the front door (the title, Miss Tibbets, the hero choice labels, the opening narration, the pre-battle town, Pelor's shrine, the field menu's labels) keyed by its id in `planning/story/ishetar-pre-battle-script.md`, so the user's edits apply by id. A dialogue, narration or inline line holds `@<id>` instead of words and reads the entry (`engine/text.ts`); validation fails on an `@` that points at nothing. `{hero}` in any line is the chosen hero's name (`session.leader`; "adventurer" before a choice) and `{n}` a slot number. `scripts/story-script.mjs export ishetar 1` lists every entry as a `t:<id>` line in the chapter script and writes edits back. A campaign with no `text.json` gets the small `FALLBACK` in `engine/text.ts`.

**`guide.json`** (optional, Q-22; "The Combat Guide" below): the general guide's pages.

**`illustrations`** (D-075): `{ id, art, motion = none|pan-left|pan-right|pan-up|flicker|drift, narration: [lines] }`. Full-screen 256×224 art with narration in the box. `drift` (Q-22) draws the pack's motion layers over the picture: the catalog's `illustrationLayers[<art id>] = { leaves?, shimmer? }` names a 256×224 leaf layer that wraps (it falls down and to the left) and a two-frame water shimmer; an art id with none draws the plain picture.

**`events`**: story events, the subject of §7. `{ id, trigger | triggers, when?, once = false, actions }`.

### 3.10 The slice test campaign

`content/slice/` is the pre-production slice as data (the prototype is archived), with its exact values, so the promoted rules tests pass against it. It also holds **building-block test content** no slice scene uses (Exposed, Hidden, Poisoned, Blessed, the thorns zone and Spike Growth that places it, cleansing abilities, a test boss, a Steady Hands test hero). Its values are frozen: changing an existing one is a test change and needs a reason. Balance work happens in `content/ishetar/`.

---

## 4. Validation

`src/campaign/compile.ts` runs in three places: the browser at boot, the tests, and `npm run validate-content` (Node, through Vite's module runner). Same code, same errors.

1. **Schema**: each file against its zod schema in `src/campaign/schema.ts` (strict keys, types, ranges, defaults).
2. **References**: every id resolves: abilities in learnsets and monster lists; conditions in riders, cleanses and gates; zones; items in drop tables, bags and story actions; drop tables; heroes; monsters in encounters; terrain in legends; NPCs in entities and dialogue; maps, spots and entities in triggers and warps; encounters, waves and tags in battle events; dialogue, illustrations and events in actions; AI profiles and tiers; movement types and terrain kinds; and every art id against the art pack's catalog.
3. **Shape**: map rows rectangular, every character in the legend; positions in bounds; no two units on one tile; starts and spots on enterable terrain; a level-1 ability for every hero; learnset levels within the growth table; level-gap rows sorted.
4. **Story legality**: battle-only actions (`spawnWave`, `defeatTag`) only in battle events; field-only actions (moving entities, warps, battles, menus) never in battle events; battle and field triggers never mixed in one event.

Errors name the file and the field: `heroes/wren.json learnset[1]: unknown ability "frost-lanse"`. Warnings don't fail the check: a growth table shorter than the level cap, an event that can never run (an earlier event has the same trigger and no condition), actions after `startBattle`.

At boot the engine also checks that every texture key in the art catalog was generated (§5.3). `npm run verify` (mini-phase 3) runs validate-content with the type check, the tests, the balance runner and the screenshot checks.

---

## 5. Runtime: boot, session, art

### 5.1 Boot (`src/engine/boot.ts`)

1. Read the URL (§6.5). Pick the campaign: `?campaign=<id>`, else the default (the first playable folder: `ishetar`).
2. `loadCampaign(id)`: fetch that folder's JSON, compile it, and stop with the error list on screen if it doesn't compile.
3. `setActiveCampaign()` and `setArtCatalog()`.
4. Load the device-wide settings (§9.3) and give the text box its typing speed.
5. Make the session: a new game from the manifest, or `?slot=N` to load a save. (For the title and save-select routes this session is only a placeholder: New Game and Continue replace it.)
6. Start the two Phaser games (the game screen and the companion panel, D-063) and attach integer scaling. The boot scene generates textures, runs the catalog texture check, then starts the requested scene: **the title** when the URL names none (§6.5).

### 5.2 The session (`src/engine/session.ts`)

The running game's state, one object, which is exactly what a save stores (§9):

```ts
interface Session {
  campaign: string;
  party: HeroProgress[];          // the roster in order; party[0] leads on the field
  leader: string;                 // the hero the player chose at the start (D-136; save format 5): who you walk as, and who `{hero}` names
  chapter: number;                // the chapter the party is in, 1-based (D-303; save format 6); the save card's label, moved forward by `chapterCard`
  guest: HeroProgress | null;     // the guest seat
  bag: Record<string, number>;    // shared party bag (D-053)
  gear: string[]; runes: string[];// owned and not equipped
  position: { map; x; y; facing };
  flags: Record<string, boolean>; // story flags, including event:<id> for once-events
  vars: Record<string, number>;   // story vars, including stage:<map>
  entities: Record<string, { x: number; y: number; facing: Facing }>; // where story events left moved NPCs, by "<map>/<entity>" (Q-4)
  heroArt: Record<string, string>; // art ids story events gave heroes (`setHeroArt`), by hero id
  dropPity: number;               // bad-luck protection between battles (D-053)
  playMs: number;                 // play time; the field and the battle both add to it
}
```

Settings are **not** in the session: they are device-wide player preferences (§9.3). `activeSlot` (also in `session.ts`, not saved) remembers which slot this run belongs to, so the pause menu's Save starts on it.

`HeroProgress` (from `src/rules`) carries a hero's level, XP, current HP and pool, conditions and knock-out between battles (D-047, Pokémon-style), plus the equipped abilities, gear and rune. Battles copy it in and write it back. Shrine rest restores everything (D-047).

### 5.3 Art ids and the catalog (`src/engine/art.ts`)

Content names art by id; `content/<pack>/art/catalog.json` maps ids to the texture keys the generator produces:

- `characters`: `{ map?, battle?, face?, portrait?, body, placeholder? }`: map sheet (24×24 frames, 2-frame walk in each direction), battle sheet (96×96 frames, feet on row 92), mini face (16×16), portrait (48×64), and the battle frame's body anchors for cutaway effects. **Sizes are Shining Force II's (D-097, D-098, D-099):** map tiles and map sprites 24×24 (`TILE` in `config.ts`, `TILE_SIZE` and `MAP_SPRITE_*` in `art/keys.ts`), battle frames 96×96 (`BATTLE_SPRITE_SIZE`), portraits 48×64 (`PORTRAIT_W/H`), the screen stays 256×224. At 24 px the field sees about 10⅔×9⅓ tiles and scrolls; the battle grid is bigger than its 256×192 view and its camera follows the cursor. Objects (`width`/`height`) are drawn on the same 24 px grid (a shrine is 24×48). The companion panel shows `PORTRAIT_FACE`, a 32×32 window of the portrait; the dialogue box stands the portrait on its top-left corner. Placeholder art is the old 16×24 / 64×64 / 32×32 art padded or resampled into the new frames. `placeholder` (optional, additive, D-092) marks stand-in art, such as the Ishetar heroes' recoloured Wren: `true` means every sprite the character has is a stand-in, and a list (`["battle", "face", "portrait"]`) names just the parts that are, so a hero whose map sprite is final can say so. `validate-content` prints one warning line counting the stand-ins by part (map, battle, face, portrait), and final art replaces the keys and drops the flag or the part, with no code change.
- `objects`: `{ key, width, height }`. `tiles`: tile id -> index in the tileset strip (`tilesetKey`). `backdrops`: `{ key, ground }`. `fx`: `{ key, size }`. `icons`, `overlays`, `illustrations`: id -> key.
- **Tile kits and the neighbour-edge pass (additive, §10.2).** A pack may call `registerTileKit` (`src/art/tileKit.ts`) from its generator with, per tile id, a palette, opaque variants and **edge overlays** (a side n/e/s/w, a `when` / `whenNot` / `andS` rule on the neighbour's tile id, and transparent-keyed rows). The field and battle scenes then build their ground through `TerrainLayer` (`src/engine/terrainLayer.ts`): per cell it picks a variant by hashing x and y (`variantIndex`, the same cell always gets the same art), draws each overlay whose rule holds for the neighbour on its side (a neighbour off the map counts as the cell's own tile, so borders get no edges), shows the right frame of an animated terrain (`animate`), and rasterises each distinct composition once into a per-scene strip texture. A terrain patch (hub stage) recomposes the whole layer, because it changes its neighbours' edges. A pack with no kit keeps the plain strip tileset (`tiles` above), so the slice is untouched. Ishetar's kit is the artist's data in `content/ishetar/art/tiles/*.json` (read by `content/ishetar/art/tiles.ts`; the plain strip it still draws is variant 1 with no edges, for the gallery and the catalog indices). The rules are data, so another campaign's tiles declare their own (`src/art/tileKit.test.ts` runs the pass on a made-up kit).

Validation checks content against the catalog; boot checks the catalog against the generated textures. The art pack split moves character designs out of `src/art/` into `content/<pack>/art/`, so a campaign's look is swappable without engine code, exactly like its data.

---

## 6. The scene framework

### 6.1 Scenes

| Scene | Key | What it does |
|---|---|---|
| Boot | `Boot` | Generates textures, checks the catalog, routes to the first scene. |
| Title | `Title` | The campaign's `title-backdrop` full screen (Ishetar: the user's own "Defenders of Ishetar" art, logo included; a code-drawn dusk sky and the word ISHETAR for a pack without one), a pulsing prompt and a credit line (`title.prompt`, `title.credit` in `text.json`). Any confirm or a tap goes on. |
| Save select | `Saves` | Hosted by Miss Tibbets (§9.4): her intro lines, then the three slot cards, New Game, Continue, Delete, Export, Import and Settings. A filled slot continues; an empty one goes to the hero choice. |
| Hero choice | `Heroes` | New Game's second screen (D-136): Miss Tibbets on the left, the five approved portraits on the right (three on top, two below), name and class under each, a yellow frame on the cursor. The pick becomes `session.leader` and the party's first hero; she names the choice and the field starts. B goes back. `?scene=heroes` opens it. |
| Field | `Field` | Hubs and overland maps (D-055): walking (D-pad, keys, tap-to-walk), entities, story triggers, the pause menu (Status, Items, Save, Settings). Switches maps in place, so a story event can warp the party and keep running. |
| Battle | `Battle` | The grid battle: the turn loop on the rules engine, the command menus, aiming with area previews, enemy turns, cutaways, battle story events, the end-of-battle sequence. |
| Cutaway | `Cutaway` | Plays one already-resolved action (D-009). Launched over the battle by contract. |
| Cutscene | `Cutscene` | A full-screen illustration with narration (D-075). Launched over the field or a battle by a story action. |
| Chapter card | `ChapterCard` | White-on-black "CHAPTER n / Level Cap: c" from the manifest's `chapters` (D-303), about three seconds, or a press once it has been up a moment. Launched over the field by the `chapterCard` story action; emits `CHAPTER_CARD_DONE`. |
| Credits | `Credits` | The `ending` action's credits roll (D-132), then the title. |
| Companion panel | `HudBoot`, `Hud` (second Phaser game) | Party cards and the turn order, fed only through `hudBus` (D-063). On the title and save-select screens it shows a quiet idle card (`mode: 'other'`) and no party. |

Flow: **Title → Saves → Heroes (New Game) → Field** (New Game starts the field with the `newGame` trigger, Continue loads the slot and runs `load`, then `enterMap`; B on Saves goes back to the title). **Field → (startBattle) → Battle ⇄ Cutaway → Field** with the result, which runs the encounter's `victory` or `defeat` event. Cutscenes play on top of whatever is running and return to it.

### 6.2 Contracts between scenes

- **Battle → Cutaway** (`src/engine/scenes/cutawayContract.ts`): the battle resolves the action with the rules engine first, then launches the cutaway with a `CutawayRequest` (combatants with texture keys, the ability's kind and fx, the outcome text, the condition icon, the closing XP line) and waits for `CUTAWAY_DONE`. The cutaway never changes state. Texture keys are resolved from content by the battle glue, so the cutaway knows no content.
- **Field ⇄ Battle**: `Battle` starts with `{ encounterId }`; `Field` starts with `{ battle: { encounterId, outcome } }`. The session carries everything else.
- **Any scene → Cutscene**: `{ id }`, then `CUTSCENE_DONE` on `game.events`.
- **Any scene → panel**: `hudBus.set(...)`. The field publishes the party whenever it changes; the battle publishes live units and the turn order, then resets.

### 6.3 The two presentation rules

- **One text box (D-060).** Every message (dialogue, battle results, round starts, victory, XP, drops, item use, system notices) goes through the dialogue box (`showDialogue` / `askDialogue` in `src/ui`) or, in a battle, the battle's message box, which is the same box. Nothing else draws text over the playfield. Menus and status displays are not messages.
- **Each result shown once (D-061).** When an action plays a cutaway, the cutaway shows its whole result and the closing XP line; the battle's box shows only what happened outside cutaways. With battle animations off, the box carries the full result.
- **Press to advance** is the default for every message; `autoMessages` is a setting. **Text speed** (slow, normal, fast, instant) is a setting too and drives the typing of both the dialogue box and the battle's message box (`CHARS_PER_TICK` in `settings.ts`; the UI kit reads it through `setTypingSpeed`).

### 6.4 Story hosts

Each scene that runs story events implements `StoryHost` (§7.4): the field implements the field actions, the battle the battle actions. The runner itself is scene-independent and tested in Node.

### 6.5 URL shortcuts (D-056)

| Param | Effect |
|---|---|
| `?campaign=<id>` | Which campaign folder to play (default: Ishetar, the first playable in `DEFAULT_CAMPAIGNS`). The slice is `?campaign=slice`: put it on every slice shortcut, such as `/?scene=battle&encounter=ridge&campaign=slice`. |
| `?scene=title` (default), `saves`, `field`, `battle`, `cutaway`, `cutscene` | First scene. With no `?scene=` the game starts at the title. An older URL that names a map, spot, encounter, id or slot but no scene still goes straight to the field. An unknown scene name falls back to the field. |
| `&map=<id>&spot=<spot>` | Field: start on that map and spot. |
| `&encounter=<id>` | Battle: which encounter (default: the first). |
| `&id=<illustration>` | Cutscene: which illustration (default: the first). |
| `&slot=N` | Field: load save slot N instead of a new game. |
| `&seed=N`, `&debug=1`, `&ai=1`, `&cutaways=0` | Battle RNG seed, Auto win in a dev build (`debug`), the enemy AI's trace overlay (`ai`, off unless asked for), cutaways off. |
| `&pad=1`, `&dpr=N` | Touch pad on desktop; device pixel ratio override (D-058). |
| `&install=1`, `&install=ios` | Show the install offer in an automated browser, which never gets it otherwise; `ios` takes Yes to the iPhone's steps (§9.5). |

`dev.html` previews desktop and the Razr side by side and forwards these params.

---

## 7. Story events

Story beats are data (D-055): which NPC says what, what a shrine asks, what starts a battle, what a victory changes. No scene contains a story beat.

### 7.1 An event

```json
{
  "id": "ridge-encounter",
  "triggers": [
    { "on": "approach", "map": "outskirts", "entity": "ridge-gloomling" },
    { "on": "interact", "map": "outskirts", "entity": "ridge-gloomling" }
  ],
  "when": { "notFlag": "ridge_cleared" },
  "once": false,
  "actions": [{ "do": "startBattle", "encounter": "ridge" }]
}
```

**Matching: one trigger runs one event.** When a trigger fires, the first event (files in path order, then array order) that lists a matching trigger, whose `when` holds, and that isn't a spent `once` event, runs. Later events with the same trigger are fallbacks behind more specific earlier ones, so put the most specific first. `once` events record the flag `event:<id>` when they start.

### 7.2 Triggers

| Trigger | Fires when |
|---|---|
| `interact` `{ map, entity }` | A (or a tap) while facing the entity. |
| `approach` `{ map, entity }` | The player ends a step next to it. |
| `step` `{ map, tiles }` | The player ends a step on one of the tiles. |
| `enterMap` `{ map }` | The party arrives on the map (new game, warp, return from battle). |
| `newGame` | A new game starts, before the first map is shown. |
| `load` | A saved game is loaded (Continue, `&slot=`, a dev checkpoint jump), before the map's `enterMap`. Not fired by a warp, a new game or a return from battle. The seam for upgrading an old save with story (D-268): an event here with a `when` that is true only for the old state runs once and changes it (the Chapter 2 card, D-381). |
| `battleStart` `{ encounter }` | Battle-scoped: after the battle is set up, with the units placed, before initiative. **The pre-battle scene plays here, on the battle map (playtest note 19, Q-34a).** |
| `round` `{ encounter, round }` | Battle-scoped: at the start of that round. |
| `unitDown` `{ encounter, tag?, monster? }` | Battle-scoped: a unit with that tag (or of that monster) goes down. |
| `victoryScene` `{ encounter }` | Battle-scoped: after a win, once the result lines (Victory, XP, drops) are said and before the screen leaves the battle map. **The victory scene plays here, on the battle map.** The field's `victory` event follows on arrival. |
| `victory` / `defeat` `{ encounter }` | Back on the field after that battle: flags, items, the warp. |

### 7.3 Conditions

`{ flag }`, `{ notFlag }`, `{ var, eq?, gte?, lte? }`, `{ item, atLeast }`, `{ inParty: hero }`, `{ chapterAtLeast: n }` (the party is in chapter n or later, `session.chapter`), `{ leader: hero }` (the hero the player chose at the start, `session.leader`; the town's other four heroes use it to stand at the well), `{ all: [...] }`, `{ any: [...] }`, `{ not: {...} }`. Used by event `when`, `if` actions, entity `when` and map patches. An unset var is 0.

### 7.4 Actions

Run in order; each waits for the previous one (a `say` waits for the player's press).

| Action | Effect | Where |
|---|---|---|
| `say` `{ dialogue }` or `{ lines }` | Lines through the one box (D-060). | both |
| `ask` `{ line, choices: [{ label, then, leave? }], loop? }` | A question in the box with a choice menu; runs the chosen branch. With `loop`, the question is asked again after a branch runs, until a choice marked `leave` is picked: an NPC's menu (Hrothgar's and Sombra's: Party, Inventory, Guide, their own service, Close). | both |
| `if` `{ cond, then, else? }` | Branch. | both |
| `setFlag`, `clearFlag`, `setVar`, `addVar` | Story state. | both |
| `giveItem`, `takeItem` `{ item, count = 1 }` | The party bag. | both |
| `giveGear` `{ gear }`, `giveRune` `{ rune }` | Into the unequipped pool (the blacksmith equips). | field |
| `heroJoin`, `heroLeave` `{ hero, level? }` | The roster. A joining hero comes at the party's level unless `level` is given. | field |
| `guestJoin` `{ hero, level? }`, `guestLeave` | The guest seat (one guest at a time). | field |
| `setHeroArt` `{ hero, art }` | Changes which art id a hero wears from now on (map, battle, face, portrait), for a transformation or a costume change such as Azrael's wings. Stored in `session.heroArt` (hero id -> art id; save format 4), so it survives saves and loads. The field swaps the leader's sprite at once. `art` must be a catalog character with map, battle and face sprites. | field |
| `equipAbility` `{ hero, ability }` | Slots an ability the hero has learned, without the relearner (P-24): into the first empty slot, else replacing the last slot, never the free attack in slot 1. Nothing happens if it is already equipped, not yet learned, or the hero is not on the roster. Stored in `HeroProgress.equipped` (the hero then holds a chosen loadout). | field |
| `moveEntity` `{ entity, path }`, `faceEntity` `{ entity, facing or "player" }` | Field choreography. **A `moveEntity` is remembered** (Q-4): where the entity ends up, and which way it faces, is stored in `session.entities` (key `<map>/<entity>`), so the map shows it there on every later visit and in every save. Moving it again replaces the record; to put an NPC back, move it back. A `faceEntity` is not remembered (a turn toward the player is not a move). | field |
| `warp` `{ map, spot or at, facing? }` | Moves the party, on the same map or another (in place: the event keeps running). | field |
| `setStage` `{ map, stage }` | Sets `stage:<map>` (hub stages). | field |
| `rest` | Shrine rest: full HP and pool, conditions and knock-outs cleared (D-047). | field |
| `save` `{ slot? }` | Saves to a slot, or opens the save menu. | field |
| `service` `{ service }` | Opens an NPC service: `rest`, `save`, `blacksmith`, `relearner` (§3.6), or one of the menu screens an NPC's own menu offers: `party` and `inventory` (the field menu's screens), `guide-general`, `guide-heroes` and `guide` (both) (the Combat Guide, below). When an NPC's own `interact` event runs it, that NPC speaks the service's lines; run from anywhere else, the lines have no speaker. To give a service its own voice, `say` first and then `service`. | field |
| `startBattle` `{ encounter }` | Ends the event and starts the battle; its `victory`/`defeat` events carry on. | field |
| `illustration` `{ id }` | Plays an illustrated cutscene. | both |
| `chapterCard` `{ chapter }` | Moves the party into that chapter (`session.chapter`, never backwards) and plays its card (§6.1). `chapter` must be in the manifest's `chapters`. | field |
| `ending` | The end of the game (D-132): fades out, rolls the manifest's `credits` (`[{ heading?, lines }]`) in the Credits scene, then returns to the title. Ends the event; there is no end-of-game save. | field |
| `wait` `{ ms }` | A pause. | both |
| `run` `{ event }` | Runs another event's actions (shared scripts). | both |
| `spawnWave` `{ wave }`, `defeatTag` `{ tag }` | Battle choreography (reinforcements, a hive mind collapsing). | battle |
| `stage` `{ moves }` | Stages actors on the battle map for a scene (Q-34a). `moves` is a list that runs **together**, the action ending when the slowest move does; use `wait` between steps. A move is `{ actor, pose?, to? \| exit?, face?, ms? }`: `actor` is a prop's `id` (else its art id), an enemy's `tag`, or a unit id (a hero's id); `pose` `upright` turns a prop that lies on its side upright and `lying` lays it down (props only); `to` walks it in a straight line to a tile (it may be off the map); `exit` `left`/`right`/`up`/`down` walks it off that edge and hides it (a unit that exits is out of the battle). A pose comes first, then the walk, each taking `ms` (default 500). `face` (`up`/`down`/`left`/`right`) sets the way the actor faces when the move ends (props and units; a walk otherwise leaves it facing the way it walked). The camera first frames where the actors are and go. Battle hosts may omit it. Example, the original's rescue: step 1 `[{actor:"dalrick",pose:"upright",ms:500},{actor:"mickell",pose:"upright",ms:500}]`; step 2 both `to` Quetzi's column, 800; `wait` 300; step 3 all three `exit: "left"`, 1500. | battle |

The pure actions (state, bag, party, rest) are done by the runner on the session. The rest go to the scene's `StoryHost`:

```ts
interface StoryHost {
  say(lines: UiLine[]): Promise<void>;
  ask(line: UiLine, choices: string[]): Promise<number>;
  wait(ms: number): Promise<void>;
  refresh(): void;                       // re-check entity and patch conditions
  field?: { moveEntity, faceEntity, warp, startBattle, openSaveMenu, openService, illustration };
  battle?: { spawnWave, defeatTag, stage?, illustration };
}
```

### 7.5 The slice's beats, as data

`content/slice/events/outskirts.json`: the Sage's welcome (`interact` → face the player, set `met_sage`, `say` the `sage-welcome` dialogue), the sign, the shrine (`ask` → rest, save to slot 1, and if the ridge was cleared, clear it so the pack returns), the ridge encounter (`approach`/`interact` on either marker → `startBattle`), the victory (`ridge_cleared`, a line) and the defeat (rest, warp to `shrine-wake`, a line).

**Test services (Q-6).** Two more NPCs, `smith` (`blacksmith`) and `teacher` (`relearner`), stand south of the start and exist only while the flag `qa_services` is set (their entities and events carry `when: { flag: "qa_services" }`), so ordinary play is unchanged. The smith's first talk (`smith-stock`, `once`) gives three pieces of gear and two runes, then opens the blacksmith; later talks (`smith-talk`) just open it. The screenshot cases set the flag, and add a second hero, through the story runner (`qa/screens.json`: `service-blacksmith`, `service-blacksmith-scroll`, `service-relearner`). Both wear the Sage's art until the slice has its own.

---

## 8. Battles and the rules engine

### 8.1 The rules engine (`src/rules`)

Pure TypeScript, no Phaser, every random number through an injectable `Rng`, so battles are reproducible and simulated battles run in Node. Its public API is documented in `src/rules/index.ts`. It reads content only through the campaign registry. The battle scene drives it:

```
createBattle(encounterId, party, bag)       units from HeroProgress, monsters from the encounter
startNextTurn(state, rng)                   rounds, initiative (D-045), dot, skips, waves
reachableTiles / moveUnit                   movement with terrain and zone costs
validTargets / previewAbility               aim tiles and the exact area preview (D-049)
resolveAction(state, id, action, rng)       the whole result: rolls, damage, conditions, KOs, XP awards (each with its reason), gear that took effect
chooseAction(state, id, rng)                enemy AI (D-054)
concludeBattle(state, rng, pity)            heroes back to HeroProgress, drops (D-053)
```

### 8.2 Building blocks the design needs

From D-070, D-072 and D-208, cut to the original's in the 2026-12-02 audit (D-260). The content shapes are in `src/campaign/types.ts` and §3; the rules live in `src/rules`, each block with tests on the slice's test content.

| Building block | Content | Rules |
|---|---|---|
| Conditions with stat-shift magnitudes, damage over time with a magnitude | `shifts`, `magnitude`, `dot`, rider `magnitude` / `magnitudeByLevel` | §5.3.1 |
| Cleanse | ability and item `cleanse` | §5.3.3 |
| Hide's gate (not while Hidden), Hidden's bonus dice | `gates.userLacks`, condition `endsOnAttack`, ability `bonusDamage` | §5.3.4 |
| Steady Hands: stand still, act twice | trait `extra-action-if-stationary` | §5.3.5 |
| Boss pacing: more than one turn a round (D-083) | trait `extra-turn` `{ slots }` | `battle.ts` `startRound`, below |
| XP (D-207): per action, per MP or Ki, per extra target, kills, catch-up, no XP from far-below foes | `rules.xp`; `rules/xp.ts` | §5.3.6 |
| Terrain-creating abilities | `zones`, ability `zone` | §5.3.7 |
| The original's heroes (D-208): rolled durations and magnitudes, until-broken conditions, ends-on-hit, damage plus a zone, a level-up refill | rider `turns` / `magnitude` as dice, `"until-broken"`, condition `endsOnHit` / `endsOnDamage`, ability `bonusDamage`, `zone` on a `damage` ability | §5.3.9 |
| A zone that follows its caster (Spirit Guardians, D-289) | zone `follows { radius }`; ability `zone` on a self-cast `buff` | `zones.ts`, below |
| A multi-blow ability (Flurry of Blows, D-300) | ability `flurry { ability, blows }`; `TurnState.flurry` | `combat.ts`, below |
| Waves, tags | encounter `waves`, enemy `tag` | §5.3.8 |
| Gear and runes in battle | trait list, rune stat | §5.3.0 |

**A zone that follows its caster (Chapter 2, piece 5).** A zone with `follows: { radius: 2 }` covers the diamond of tiles within `radius` steps of its caster, not the ability's shape: `placeZone` computes it (`diamondTiles`, clipped to the map) and `moveUnit` calls `refollowZones` each time the caster moves, so the ring is always where she is. It strikes by the ordinary zone rules (damage to an enemy that enters from outside, once per move; damage at the start of the turn of one standing in it, with the save halving), so the caster stepping onto enemies strikes nobody: only a unit's own move triggers a zone. `pruneFollowerZones` (called from `checkOutcome`, so after every action, move and tick) removes it the moment its caster is knocked out. A recast replaces the old ring (the existing same-id, same-caster rule), restarting the duration. The cast is a self-aimed `buff` whose only effect is the zone: the compile check accepts a buff with a `zone` and no condition, and the self-cast counts as the action's worked target for XP (D-207). The ring is the 12 squares within two steps of her, not her own: `diamondTiles` leaves out the centre (D-289). The overlay is the art agent's `spirit-guardians` tile (two gold spirits circling, first frame), `content/ishetar/art/overlays.ts`. Zone hits, like moves, show in the text box and never in a cutaway (D-061), so the zone's *hits* are never a cutaway. The *cast* is: a support cutaway plays the ability's own effect when it has one (`r.fx`, so Spirit Guardians plays `fx-spirit-guardians`; a buff with fx "none" is as before), is headed by the zone's name when the zone is all the buff did (`cutawayBridge.supportCutaway`), and its box line is "Spirit Guardians covers the ground for 5 turns." (`outcome.zoneText`, text `battle.zone-covers`) instead of "It has no effect."

**A sure hit plays its cutaway (2026-12-10 playtest).** An ability with `roll: "none"` that deals damage (Magic Missile, D-461) has no `t.roll`, so `cutawayFor` used to return null and the hit showed only in the text box. It now builds the exchange anyway: no roll line (`rollText` is empty, which `CutawayScene` skips), `HIT!` and the damage; the attacker plays its attack pose when the ability is its free attack (cost 0), else its cast pose.

**Flurry of Blows (Chapter 2, piece 5).** An ability with `flurry: { ability: "punch", blows: 3 }` plays that ability's effects (`blowOf`) up to `blows` times in one action. The first use pays the cost and spends the action, and sets `TurnState.flurry = { abilityId, left }`; each further use of the same ability is free, aimed with the blow's own range and rules (so every target must be adjacent), and decrements `left`. While `flurry` is set the unit cannot move (`moveUnit` refuses) or do anything but the next blow (`validateAction`: "finish the Flurry first"); `wait` gives up the rest. The flurry ends by itself when the last blow lands or when no legal target is left next to the user (D-300's "wasted blows" concern: a kill with nothing else in reach spends the rest). `ActionResult.flurryLeft` tells the UI to open the target step again (`BattleScene.runHeroAction` calls `startAim` while it is above 0; B mid-Flurry waits). Each blow is a normal action result, so each earns action XP as a hit; the Ki is counted once, on the first. A Flurry is one action, so the whole Flurry stops at `xp.action.cap` (D-207: no single action earns more than 10 before kill bonuses): `TurnState.flurryXp` adds up what its earlier blows earned and `actionXp` (`XpTally.flurry`) trims a later blow to the room left. Kill bonuses are on top. A hero at the level cap earns no XP, so the cap only bites for a hero below it who has Flurry equipped.

**Short labels in a list's Effect column (Chapter 2, piece 6).** The hero page's ability table (`StatusPage` through `layoutTable`) squeezes every column but the last to give the Effect column room for its widest cell, and clips a cell to its column, so a long effect name ("Spirit Guardians", "Uncanny Dodge") shrank the Range column to "Se.". `shortEffect` (`abilityText.ts`) now shows a self-cast zone by its damage the way a damage spell shows its dice ("2d6 dmg", `card.short.damage`), and a condition by `ConditionDef.shortName` when it has one (at most 9 characters; Uncanny Dodge is "Half dmg"), else its name. `src/engine/ui/heroPageFit.test.ts` lays out every hero's whole learnset at levels 1, 3 and 5 and fails when any cell is wider than its column. A new ability with a long effect name needs a `shortName` (or a zone with damage), not a narrower column.

**Chapter 2's monsters (piece 6).** The twelve of D-364 to D-378 are plain `monsters.json` entries, numbers as logged (`src/rules/chapter2Monsters.test.ts` holds each D-entry's numbers by hand and compares). The Burning Lieutenant has the boss *profile* but not the boss flag (D-373 says only "boss profile"; the flag is the kill bonus of 20, D-207); the Erinyes has both, Vessan's `extra-turn`, and no drop table: fight 5's +1 Damage Rune (D-355) is given by the fight's scene with the `giveRune` event action, as Chapter 1's Oracle gives it, not by a monster. Fights 1 to 4 use `chapter-1-drops` (D-354). The Shieldbearer is the one monster on the `guard` profile (`stickToAllies`). Fight 5's Spined Devils, Hellhounds and Imps (D-377) are their own entries, `ch2-spined-devil`, `ch2-hellhound` and `ch2-imp`, with Chapter 1's names, art and abilities and starting numbers raised for a level 4 to 5 party, so Chapter 1's fights keep Chapter 1's numbers; balance testing tunes them (D-362).

**Chapter 2's art wiring (piece 6).** `content/ishetar/art/`: `abilityFx.ts` draws the six ability effects (`fx-<id>`; `catalog.json` `fx`; four frames, 48 or 32 px) from `sprites/<id>-fx.json`; `icons.ts` draws the six condition icons (`CHAPTER_2_ICONS`; each condition's `icon` is its own id); `overlays.ts` draws Spirit Guardians' overlay tile; `sprites.ts` lists the twelve monsters' map and attack-scene sprites in `MONSTER_DATA` and `BATTLE_DATA`. Only their turn-strip faces are still stand-ins (`MONSTER_PALETTES` in `monsters.ts`). The engine never flips an effect, so each is drawn from its user's side. QA: `node qa/snap-ch2-monsters.mjs [fight|fx|flurry]` writes headless review shots to `.snaps/ch2-piece6/` (a test fight with all twelve, each effect's attack scene, the Flurry's aim step with its hint line).

**Sprigg, the guest (Chapter 2, piece 7).** `content/ishetar/heroes/sprigg.json` is an ordinary hero with `guest: true`, four identical growth rows (his level 4 numbers, D-360: a guest never has lower levels) and a learnset of Spore Shot and Stun Spore at level 1 and Regrowth at level 3. He never levels because `growth.length` is 4: `maxLevelOf` is 4 whatever the chapter's cap, so `atLevelCap` filters out every award (`settleAwards`), `levelUp` does nothing, and the party panel's XP row reads MAX. Guests are left out of the party-together measure (`xp.ts`), so he never holds a hero back; he still counts as an ally for heals, buffs and assists. The seat is `session.guest` (sixth card, `battleParty` puts him last). Two event actions drive it: `guestJoin { hero, level? }` (a guest already in the seat goes home first; `clampLevel` keeps him at 4) and `guestLeave`. Both go through `session.ts`: `sendGuestHome` returns the guest's gear and rune to `session.gear` / `session.runes` (D-351) and empties the seat. They leave two story flags: `guest_<id>_joined` (set on joining, never cleared) and `guest_<id>_left` (set on leaving, cleared on joining again; `guestFlag(id, 'joined' | 'left')`). Piece 9 puts him back at his hut with a `{ flag: 'guest_sprigg_left' }` condition on his village NPC. A knocked-out guest is kept by `applyHeroProgress` and woken by `restParty`, like a hero; nothing removes him on a defeat (D-324 is piece 10's). The loadout code (`loadout.ts`, the blacksmith's and service menus, the battle's owned-gear list) reads `partyMembers()` rather than `session.party`, so he is fitted like the roster. The save already carried `session.guest` (format 6): `qa/saves/v6-2026-12-04-sprigg-in-party.json` keeps one with him in the seat, wearing a Wardstone. Art: his map sprite is in `MONSTER_DATA` (`spriggMon`) and his attack-scene sprite in `HERO_BATTLE_DATA` (`spriggBattle`); his portrait is not approved (D-242), so `catalog.json` marks `face` and `portrait` as stand-ins and no `approved-portraits.json` entry exists. Tests: `src/engine/sprigg.test.ts`. QA: `node qa/snap-ch2-sprigg.mjs [party|fight|cast]` writes headless shots to `.snaps/ch2-piece7/`.

**Chapter 2's story flags (piece 8).** One table, shared by every piece. The ids are stable (events, saves and dev checkpoints name them); `src/engine/chapter2Road.test.ts` holds the list. "Chapter 2 begun" is not a flag: it is the chapter itself, `{ "chapterAtLeast": 2 }` (the Chapter 2 card sets `session.chapter`, D-381; `ch1_done` is Chapter 1's own flag).

| Spec's name | Id | Set when |
|---|---|---|
| chapter 2 begun | `{ "chapterAtLeast": 2 }` | the Chapter 2 card has played |
| escorting Pinto | `escorting_pinto` | Pinto's Yes (`c2-pinto-talk`) |
| village visited | `village_visited` | the party first steps onto the village (`c2-village-enter`) |
| Sprigg joined | `guest_sprigg_joined` | `guestJoin` for Sprigg (piece 7; never cleared) |
| ambush won | `ambush_won` | fight 1 is won (piece 10) |
| Kareth met | `kareth_met` | the talk with Kareth has played once (piece 10) |
| Shroud, Edge, Dawncatcher recovered | `shroud_recovered`, `edge_recovered`, `dawncatcher_recovered` | the Pool's, the Spear's and the Hollow's fights are won (piece 11) |
| released | `released` | fight 5 is won (piece 11) |
| Sprigg gone | `guest_sprigg_left` | `guestLeave` (piece 7) |

**The road and the Red Vale (piece 8).** *Pinto* (`npcs.json` `pinto`, art `pinto`) and `pinto-wagon` stand at (18,10) and (16,10) on `ishetar-town`, shown by `{ chapterAtLeast: 2 }` and `notFlag escorting_pinto`; his talk is `c2-pinto-talk` (`dialogue/c2-road.json`, `events/c2-02-road.json`). The wagon is solid and sits west of Pinto at (16,10), with a `footprint` (see "Entity footprints" below) that blocks its second square and the three squares its bonnet reaches over. *The pass:* Chapter 1's two pass events now carry `notFlag escorting_pinto`; with it set, `c2-pass-through` says D-313's line every time and warps to `red-vale` spot `from-pass` (5,23). The entry square is also the location `pass`: stepping back onto it from the road (`c2-pass-back`) returns to the coast at `red-vale-back`. The engine has no off-map exits, so "walking off the south edge" is stepping back onto that square. *The map* (`maps/red-vale.json`, 24x24, named "The Red Vale") is the approved mock translated through its legend into terrain chars (`terrain.json`: `a i k l m n z Z x S`, plus `B C U V` for the village's four pieces); the art is wired with `tools/art-tiles/export.py --wire-ch2` (`TILE_INDEX` 140 to 175, `catalog.json` tiles and objects, and the exporter now puts the lip's three colours in `path.json`'s palette). The bog (`water`) and fords (`open`): six fords of ten squares. Ridge, pines and dead trees block; scrub and forest are `rough` and walk. Every place is a location (D-292's columns and rows) with its object art on it (Kareth is the tall `kareth-pike`), so its squares can always be stood on. *Pinto's stop:* the location `turnback` is the six squares of row 19 (x 1 to 6), the only way out of the village pocket (the bog closes the east); `c2-vale-turnback` (when `notFlag guest_sprigg_joined`) says D-312's line and warps to `road-back` (4,20). Once Sprigg has joined it is inert, and stays so after he leaves. *The hooks:* every place's event is gated by flags only and holds one `wait`: `c2-village-enter` (sets `village_visited`), `c2-kareth-ambush` (no `ambush_won`, no `released`), `c2-kareth-map` (`ambush_won`, no `released`; after `released` nothing matches, so Kareth's place says nothing), and for each of `pool`, `spear` and `hollow`: `c2-<site>-warning` (Sprigg joined, no `kareth_met`, relic not recovered), `c2-<site>-fight` (`kareth_met`, relic not recovered) and `c2-<site>-closing` (relic recovered). Pieces 9 to 11 add actions to these events; the gating stays. *Dev checkpoints:* `c2-town` and `c2-red-vale`; a checkpoint may now set `chapter`. QA: `node qa/snap-ch2-road.mjs [town|vale|card]` writes headless shots to `.snaps/ch2-piece8/`.

**Vegepygmy Village (piece 9).** `maps/vegepygmy-village.json` is the approved 28x22 mock (D-357), translated through its legend (`terrain.json` gained `valeBlocked`, char `!`: the vale's grass, blocked, under buildings, stalls and caps; the huts' overhang rows are blocked by it, which is what keeps `hides-hero` satisfied, and the check now covers this map: `HIDES_HERO_MAPS`). Its art is wired like the Red Vale's: 16 objects in `catalog.json` and `ObjectKey`, and Pinto, Kareth, the four vegepygmy villagers and the thorny in `sprites.ts` `NPC_DATA` (the approved `*-map.json` walkers; only Pinto's and Kareth's portraits stay stand-ins, the villagers have none). *In and out:* `c2-village-enter` (the Red Vale's `village` place) sets `village_visited` and warps to `from-vale` (13,20); the location `south-gate` (row 21, x 13 to 14) warps back to the Red Vale's `village-gate` spot, facing right. Neither warp fires an `enter` on arrival. *People* (`npcs.json`, `dialogue/c2-village.json`, `events/c2-03-village.json`): Truffle (art `vegepygmy-man`, service `blacksmith`) and Toad (`vegepygmy-woman`, `relearner`) run Hrothgar's and Sombra's menus; the villagers, the two thornys and Pinto each have one first-visit line; every one of those events carries `notFlag released`, so piece 11 adds the post-release events beside them without touching these. *Melora's shrine* (`c2-village-shrine`) is Pelor's event word for word (the same `rest`, the keyed `@town.shrine.*` lines, the save question); the spot `shrine-front` (4,11) is the wake spot for piece 10 (D-324). A save made there stores the village and (4,11), and loads back there. *Sprigg* (npc `sprigg`, art `sprigg`) is shown while `not (guest_sprigg_joined and not guest_sprigg_left)`: at his hut until his Yes, gone while he is in the party, and back after `guestLeave`. His first talk is `c2-village-sprigg` (three lines, sets `sprigg_asked`, then the question); with `sprigg_asked` set, `c2-village-sprigg-again` goes straight to the question. Yes says his line, calls `guestJoin` and then the join narration; No says his line. `sprigg_asked` is this piece's own flag (not in the spec's table); it is never cleared. The dev checkpoint is `c2-village`. QA: `node qa/snap-ch2-village.mjs [arrive|npcs|menus|shrine|sprigg|ishetar]` writes headless shots to `.snaps/ch2-piece9/`. Tests: `src/engine/chapter2Village.test.ts`.

**Entity footprints (piece 9).** A solid entity may list `footprint: [{ dx, dy }]`: extra squares it blocks while it is shown, as offsets from `at` (`MapEntity.footprint`, the field scene's `blockedTile`, the save's position repair). It exists for art wider or taller than one square that stands where terrain can't block under it: Pinto's wagon in Ishetar covers its second square and the row its bonnet reaches over. The hides-hero check counts an entity's own footprint as blocked for that entity, and an unconditional entity's footprint as blocked for everyone; a conditional entity's footprint does not count for other entities. Maps where terrain already blocks the squares under the art (the village) need no footprint.

**The five fights (Chapter 2, piece 10).** One encounter file each in `content/ishetar/encounters/`, built from the approved drafts in `tools/art-tiles/drafts/redvale/battle/`: `great-pike-ambush` (22x18, 15 enemies: 6 Skeleton Soldiers, 4 Archers, 3 Zombies, 2 Restless Spirits), `helm-faced-pool` (13: 4 Soldiers, 3 Archers, 4 Mocking Reflections, 2 Wraiths), `braided-spear` (13: 3 Soldiers, 3 Archers, 4 Ghouls, 2 Ghasts, 1 Burning Lieutenant), `breached-hollow` (13: 4 Soldiers, 3 Archers, 3 Shieldbearers, 3 Torchbearers) and `great-pike-release` (13: 1 Erinyes, 6 spined devils, 3 hellhounds, 3 imps). Every one has six hero starts (the sixth is Sprigg: `battleParty` puts him last, `guestStart` is unused) and a party of the five heroes and Sprigg at level 4. Each draft's own enemy markers are kept; the extra squares (to reach the log's counts) sit inside the same starting area, and monsters are assigned to squares by role (tanks nearest the party, melee next, archers and casters farthest). Those starts were later redrawn with the user, fight by fight, as mixed clusters at different depths so the party fights through natural waves (D-392, playtest B4 and B5); `chapter2Fights.test.ts` pins every locked square, and the review sheets are `.snaps/positions/<id>-positions.png`. The map art is `terrain.json`'s 19 char-less terrain ids (`stillPool`, `rustStreak*`, `field*`, `warBanner*`, `valeRock`, `farm*`, `hollowTorch`, `pikeMound`), named in each encounter's `legend`. Only fight 5 has a `difficulty` (`boss`); the other fights leave it unset.

*Fight 5* starts with the party at the pike (the pike's mound is blocked terrain; the Kareth sprite and the shorter pike are piece 11's field map). All 13 devils carry `tag: devils` and `offstage: true`, and no `charge` (the build copied the maple's charge until D-395 took it off: they follow the leash like every other fight); `c2-great-pike-release-appear` (a `battleStart` event) runs `appear tag devils`, as the maple fight does, so they enter from the edges of the bottom third. The start action piece 11 calls is `{ do: 'startBattle', encounter: 'great-pike-release' }`; no dedicated event exists. Pass 3's ten spawns (D-344) are kept; (9,19), (14,19) and (19,19) are added.

*Backdrops.* The five art-agent backdrops (`red-vale`, `helm-pool`, `braided-spear`, `hollow`, `great-pike`) are in `art/sprites/<id>-backdrop.json`, imported by `sprites.ts` (`RED_VALE_BACKDROP_IDS`, `redValeBackdropKeys`, `generateRedValeBackdrops`, called from `art/index.ts` after `generateBackdrops`) and named in `catalog.json`'s `backdrops` as `bg-<id>` and `bg-<id>-ground`. An encounter's `backdrop` is the catalog id.

*Story.* Hooks are in `events/c2-02-road.json`: Kareth's place starts fight 1 while `guest_sprigg_joined` is set and neither `ambush_won` nor `released` is; each site starts its fight once `kareth_met` is set and its relic is not recovered. `events/c2-04-fights.json` holds the victory events (flags `ambush_won`, `shroud_recovered`, `edge_recovered`, `dawncatcher_recovered`; fight 5 gives `damage-rune` through `giveRune`, says Chapter 1's `@rune.found-damage` line and sets `released`) and a defeat event per fight (D-324): `rest`, then `warp` to `vegepygmy-village` `shrine-front` (4,11); Sprigg stays seated. Fights 1 to 4 drop from the normal loot table (monsters carry `chapter-1-drops`); the devils have none. The victories only set flags: the narration and the warp to Kareth's map are piece 11's. All five use the `battle` track until piece 12.


**The first half of the Chapter 2 story (piece 11a).** *Ishetar's opening* (`events/c2-05-ishetar.json`, `dialogue/c2-ishetar.json`): Rowena (three lines), the East guard, the Young Boy, Azzana, Gertrude (then her arena offer) and Hrothgar (then his menu) each have a new event gated on `{ chapterAtLeast: 2 }`. The Chapter 1 end-of-chapter events for those six, and Pelor's after-the-maple flame, are kept for a Chapter 1 session (`ch1_done` and not `chapterAtLeast 2`: the story-script export and Chapter 1's own test still read them), so Chapter 2 and Chapter 1 never both match. Pelor's shrine event now also matches in Chapter 2, so the shrine is the same in every version (D-309). The North guard, the Young Girl, Sombra, Vespa and the five heroes keep their `ch1_done` events (D-310, D-311). Hrothgar's XP page wording (D-278) is held and untouched.

*Fight 1's scene.* `c2-great-pike-ambush-intro` (`battleStart`) says `c2-ambush-intro` on the battle map: the six lines, then the narration "Roll for Initiative!" (the same mechanism as the Den and the Maple). `c2-great-pike-ambush-scene` (`victoryScene`) says the one narration line `c2-ambush-win`. The victory event then sets `ambush_won`, warps to `great-pike` `from-vale` (instantly: any warp in a battle's victory or defeat event, made while the arrival fade runs, swaps the map without fading out first, so the map the battle started from never shows, `FieldScene.backFromBattle`, playtest B3) and says `c2-kareth-arrive` (the six arrival lines, each with `focus: kareth` so the camera shows him, not the empty bottom of the map). The arrival lines belong to that victory event, so they play once; Kareth's place (`c2-kareth-map`) afterwards just warps. Dialogue is in `dialogue/c2-kareth.json`; the narration lines are speakerless and plain, like Chapter 1's.

*Kareth's map* (`maps/great-pike.json`, kind `hub`, name "The Great Pike"): the approved 20x20 map, translated through terrain chars (the eight battle-only terrain ids `rustStreak`, `rustStreakSW`, `rustStreakNE`, `fieldShield`, `fieldSword`, `fieldLances`, `pikeMound` and `valeRock` gained field chars `Y t 0 $ % & ? @`). The solid object `kareth` (art `kareth-varn-pike`, at (10,3), talk from (10,4)) is the approved 72x72 pike sprite. *Object frames:* an object sheet with more than one frame is a sprite, and the field scene's idle beat steps it through them (`FieldScene.makeEntityObject`, `idle`, `qaRest` resets to frame 0); Kareth's pike has three (the crows flap). The art is `sprites/kareth-varn-pike-object.json`, generated by `generateKarethPike` (`sprites.ts`), key `obj-kareth-varn-pike`, catalog object `kareth-varn-pike`. `great-pike` is in `HIDES_HERO_MAPS`. Spots: `from-vale` (7,18) and `talk` (10,4); the location `exit` (x 6 to 8, row 19) leads back to the Red Vale's `kareth-front` facing down. Kareth is the NPC `kareth` ("Kareth Varn"), speaker of the talk. `events/c2-06-kareth.json`: `c2-kareth-talk-first` (13 lines, then `kareth_met`), `c2-kareth-talk-again` (line 10 only, while any relic is not recovered) and `c2-great-pike-exit`. With all three recovered, and after the release, nothing is wired yet: piece 11b's release sequence goes there.

*Checkpoints.* `c2-kareth-arrive` (before the talk) and `c2-kareth-met` (after it) put the party on the Great Pike; `kareth_met` now has a setter, so fights 2 to 5's checkpoints set it. QA: `node qa/snap-ch2-kareth.mjs [ishetar|map|run]` writes headless shots to `.snaps/ch2-piece11a/`; `run` plays the Chapter 2 town, Pinto's Yes, the pass, the village, Sprigg's Yes, fight 1 (Auto win), the narration, the arrival lines, the talk and the way back. Tests: `src/engine/chapter2Story.test.ts` (it reads the build spec's text when the spec is on disk and checks every line occurs in it).

**The rest of the Chapter 2 story (piece 11b).** *The sites* (`dialogue/c2-sites.json`, `events/c2-02-road.json`, `c2-04-fights.json`): before *Kareth met* a site says its warning and nothing starts; after it the warning is followed by `startBattle`. Each site has a `battleStart` event (six lines and "Roll for Initiative!"), a `victoryScene` (six lines, then the recovery narration, asterisks as the log has them) and a `victory` event that sets the relic flag and warps the party to the site's `*-front` spot. Afterward the site says only its closing line. *The release* (`c2-kareth-release`, `dialogue/c2-release.json`): with *Kareth met* and all three relics, talking to Kareth plays the 12 lines, then the new `objectAnim` action, sets `kareth_gone` and starts fight 5. `kareth_gone` is internal: it hides the `kareth` entity (the pike stays gone) and gates the retry. Fight 5's `battleStart` is `appear devils`, then the Erinyes' one line (a `label` speaker; "Roll for Initiative!" is not added). *A defeat in fight 5* wakes the party at Melora's shrine (no defeat text). To retry, the party walks onto Kareth's place on the Red Vale: with `kareth_gone` and not `released`, `c2-kareth-retry` starts fight 5 directly (the maple's pattern). A retry replays only the `battleStart` (devils appear, the Erinyes line): the talk and the vanish do not replay. *After the fight* the victory event gives the rune and says its line, warps to Kareth's map (`talk` spot, no Kareth, no pike), says D-349's six lines, sets `released` and warps the party to `kareth-front` on the Red Vale; Kareth's place does nothing after that. *The village after the release:* each NPC has a `released` event with its D-352 line (Truffle and Toad keep their menus under a new greeting; the shrine is unchanged). Sprigg's entity shows after `released` while he is in the party, or whenever he is not in the party; `c2-sprigg-farewell` plays lines 1 and 2 and asks line 3 (Yes / No; sets `sprigg_farewell_asked`), `c2-sprigg-farewell-again` asks line 3 straight away. Yes: the thanks line, the leave narration, the gear line if he had gear, `guestLeave` (which returns the gear and rune to the pack), then a warp to Ishetar's `north-gate` (where walking in from the coast lands). Leaving the village on foot with him in the party plays `c2-village-exit-foot` (his on-foot line, the leave narration, the gear line, `guestLeave`) before the usual exit. After he has gone (`guest_sprigg_left`) he stands at his hut with his afterward line, and none of his join events can match.

*New engine pieces.* The action `objectAnim { entity, strips[], ms? }` plays one-shot object strips together on a map entity's tile (the entity's own object is hidden while they play and stays hidden until a flag removes it): `FieldScene.playObjectAnim`, optional on `FieldHost`, field-only. The condition `guestHasGear` is true while the seated guest holds gear or a rune; it must be evaluated before `guestLeave` empties the seat. The release strips (`kareth-varn-pike-release`, `kareth-varn-crows-scatter`, 6 frames of 72x72) are objects in the art catalog.

*Checkpoints.* `c2-release` (all three relics, on Kareth's map), `c2-released` (the Red Vale, after fight 5), `c2-village-released` (the village, Sprigg in the party) and `c2-sprigg-gone` (Ishetar, no guest). The last uses the new optional checkpoint field `guestLeft` (with `guest`): it sets his joined and left flags and leaves the seat empty. `c2-fight-5` also sets `kareth_gone`. QA: `node qa/snap-ch2-finale.mjs [run|foot]` writes headless shots to `.snaps/ch2-piece11b/`. Tests: `src/engine/chapter2Finale.test.ts` (every line against the spec's text when it is on disk, the gating, the fight 5 retry, gear returning on both ways Sprigg leaves, no rejoining).

**Music, balance and the gate (piece 13).** *Music:* the Red Vale map plays `red-vale`, the village `vegepygmy-village`, fight 5 `great-pike-release` (it waits for the devils' `appear`, like the maple's); fights 1 to 4 keep `battle`; the Great Pike field map has no `music` field, so it carries on whatever is playing. `node qa/check-ch2-music.mjs` loads each map and fight headless and reads `audio.currentMusic`. *The hidden marker:* the Kareth-on-pike object on the Red Vale map has `when notFlag kareth_gone`, so it vanishes with him. *Balance (D-362):* `qa/balance/chapter2.mjs` is a report, not a gate. The sim now takes `opts.chapter` (`sim.setChapter`; default 1), because the level cap, and so XP, depends on the chapter: at the Chapter 1 cap of 4 the Chapter 2 fights pay no XP. It plays the five fights in order with every fight won (200 chains) and reports levels, when level 5 arrives and the gap between the five heroes (Sprigg's seat is capped at 4 and is left out of the gap), then each fight at the level pacing predicts, and fight 5 at level 4 and 5. Fight 5's three `ch2-` devil entries were tuned (stats only; counts and the Erinyes are locked; none is below its Chapter 1 numbers): Hellhound 25 HP, attack 6, magic 12, resilience 2; Imp 11 HP, attack 5, magic 11, resilience 1, speed 3; Spined Devil 23 HP, attack 5. At level 5 the party wins about 48% (the boss band is 40 to 65%); the HP-left-on-wins figure stays above its band, because a win is a clean win. The encounters' `party` levels and the fight checkpoints follow the level the pacing predicts: fights 1 to 3 at level 4, fights 4 and 5 at level 5 (Sprigg stays at 4, his table's end; `checkpointSession` caps a guest there and `checkDevCheckpoints` compares the heroes only). The later checkpoints (`c2-release` onward) are level 5. A level-5 checkpoint party has each hero's level-5 ability learned and, on the default loadout, slotted (every learnset has at most four abilities). `qa/play-ch2.mjs` is the headless start-to-finish playthrough from the kept end-of-Chapter-1 save.

*Checks and checkpoints.* `checks.ts` has `CHAPTER_2_BATTLES`; reachability and the starting gap run on them, and no Chapter 2 fight is in `AMBUSH_DECISIONS`: since D-392 no enemy may reach a hero before the party has moved, so fights 1 and 5 lost the `ambush: true` they had (D-293, D-339), and the gate holds all five to the starting gap. Dev checkpoints `c2-fight-1` to `c2-fight-5` jump to each fight; `DevCheckpointSchema` gained an optional `guest`, and `checkpointSession` seats him (with `guest_<id>_joined`). They omit `kareth_met`, since checkpoint flags must be set by some event and none sets it until piece 11. Tests: `src/engine/chapter2Fights.test.ts` (rosters, starts, flags, rune, defeat, hooks, backdrops, and a smoke run of each fight through `qa/balance/sim.mjs`). QA: `node qa/snap-ch2-fights.mjs [1..5]` writes headless shots to `.snaps/ch2-piece10/`.

**The guest card (piece 8).** `HudPartyMember.guest` marks the guest; `seatCards` (`hud/bus.ts`) puts the roster in cards 1 to 5 in order and the guest always in card 6, and the "PARTY n/5" count is the roster only, whatever the size of the roster.

**The original's building blocks (D-208, §5.3.9).** Hide, Hold, Poison, Barkskin, Expose Weakness and Entangle needed these. Tests: `src/rules/original.test.ts`, against `content/ishetar` itself; the parity test is `src/campaign/originalParity.test.ts` (§5.3.10).
- **Rolled durations.** A rider's `turns` may be dice (`roll.ts` `rollRiderTurns`): Hold is `"1d4"`, Poison `"1d6"`, Barkskin `"1d4+2"`, Entangle's zone `"1d4"` (`zones.ts` `rollZoneTurns`). Draw order inside `resolveAction`, per target: the d20, the damage dice, bonus dice, then the duration, then the magnitude, so a rider with fixed numbers draws nothing extra. A passed save uses the rider's fixed `savedTurns` and rolls no duration (Hold 1, Poison 2); with none, a weak condition's rolled duration is halved (minimum 1) and a strong one is cancelled. `ConditionRider.turns` is then only the dice's average, for the AI and for text; the real duration is rolled when it lands, and the readout shows the roll ("1d4 = 3 turns").
- **Rolled magnitude.** A rider's `magnitude` may be dice, rolled once when the condition lands and kept for its whole life: Poison deals the same `1d4` roll every turn (as the original's `statusEffect.value`).
- **Until broken.** `"turns": "until-broken"` lands the condition with `UNTIL_BROKEN` (99) turns, which the end-of-turn tick never counts down. It ends only by what its definition says or a cleanse. A UI shows no turn counter for it (`isUntilBroken(turns)`). Hide's Hidden and Expose Weakness's Exposed are this.
- **No condition outlives its battle** (D-251): `heroProgressFromUnit` writes every hero back with none, since conditions count down in turns and no turns pass outside a battle. HP, Mana or Ki and knock-outs still carry over until a shrine rest (D-047).
- **Ends on damage, on attack, on hit.** `endsOnDamage` (Hidden: any damage that gets through), `endsOnAttack` (Hidden: using a damaging ability, hit or miss), `endsOnHit` (Exposed): spent by an attack roll that hits the holder (`units.ts` `endConditionsOnHit`), after the damage and before the attack's own rider. A miss and a spell's save do not use it up, and the hit itself already counts the -2.
- **Damage plus a zone.** An ability with a `zone` places it whatever its verb (`combat.ts` `resolveAction`). Entangle is a `damage` ability: the cross takes `1d6` (half on a save), then the vines stay as a zone that is difficult ground, hurts a unit that enters it, and again at the start of each of its turns there (`zones.json`: `extraMoveCost`, `damageOnEnter`, `damageAtTurnStart`, `save`; ground only). A zone's hit earns no action XP (it is not a hero's action); it counts as helping, for the kill bonus.
- **Level-up.** `grantXp` fully refills HP and the pool, Mana or Ki (D-208), and leaves a knocked-out hero down.

**Parity with the original (§5.3.10).** `src/campaign/originalParity.test.ts` reads `tools/original-ref/data/` and `SaveManager.ts` and fails if the five heroes' stats, HP and pool at levels 1 to 5, their learnsets through level 4, their fifteen abilities, or Chapter 1's eleven monsters (stats, flying, abilities, and each ability's numbers) drift from the original. Its documented exceptions: the 2x2 areas are a cross, our ids and art, and the levels from the pacing in `systems-spec.md` §1. If the original is ever re-copied, the test is the checklist of what to re-check.

**XP and levelling (D-207, D-208; systems-spec §1; `rules/xp.ts`, `rules/units.ts`).** Every number is `rules.xp`. `actionXp` builds one hero action's awards from an `XpTally` that `resolveAction` fills as it goes (one entry per foe the action was aimed at, or per ally it helped; a heal, buff or cleanse that did nothing adds no entry, so it earns nothing): the base (5 when something worked, 3 when it all missed or was resisted), the MP or Ki bonus (labelled `MP` or `Ki`, by the hero's `poolName`), the area bonus (3 per extra target affected), trimmed to the cap from the last bonus back. `killXp` pays every hero who helped (a contributor, or a healer or buffer of one this round) 5, or 20 for a boss; the final blow earns nothing more. `withCatchUp` then adds one `catch-up` award, a fraction of everything that hero just earned, for a hero below the party's highest level (the cap does not apply to it). A foe `noXpLevelGap` levels below the hero is left out of an action's tally and earns no kill bonus; a support action is measured against the toughest foe still up. Each `XpAward` carries `amount`, `reason` (`action`, `kill`, `catch-up`) and a short `label` (`hit`, `miss`, `resisted`, `heal`, `buff`, `debuff`, `zone`, `MP`, `Ki`, `area`, `kill`, `catch-up`) that the scene prints: "Vicas: +5 hit +4 Ki +5 kill XP". **Nobody levels during a battle (D-208).** `addXp` banks the XP, so `Unit.xp` can pass the cost of the next level while the fight goes on; `levelUp` pays the levels out (stats, a full refill of HP and pool, new abilities), and `concludeBattle` calls it for every hero when the battle ends, win or lose (a defeat keeps its XP), returning `levelUps` for the end-of-battle sequence. `xpToNext(level)` is the cost (50 for level 2, then 100); `HeroProgress.xp` is always below it.

**Items, gear, runes and drops (D-210, D-211; `rules/combat.ts`, `rules/drops.ts`).** The consumables are the original's four (`items.json`: Healing Potion 2d4 and revives, Distilled Dendritium 2d4 Mana or Ki, Antidote, Celestial Tears one condition). The gear traits above live on `Unit.traits`; `Unit.spent` is what a once-a-battle one has used. Ambusher's Ring and Wardstone pass a bonus into `rollDamageEffect` (`RollMods`), so the roll text shows it. A hero's rune is applied in `createHeroUnit`: a stat rune changes the stat, a `damage` rune sets `damageBonus`. `rollDrops` rolls each downed enemy's own chance (`Unit.dropChance` from the encounter, else its table's), then the weighted pick with owned gear filtered out; the guaranteed drop and the bad-luck bonus are D-053's. `concludeBattle(state, rng, carryBonus, ownedGear)` returns `gear` (ids for `session.gear`) apart from the bag.

**The leash and escalating aggression (D-250, D-212; `rules/ai.ts`).** `chooseAction` has no idle state: only a knocked-out unit, one that already acted, or an empty field returns `idle`. With no hero within its leash (`withinLeash`: the encounter's `leash`, else `rules.ai.leash.base`, plus the round) an enemy considers only its own square, so it still strikes, casts or heals from where it stands; `charge` enemies have no leash. Each round it reads `rules.ai.aggression` through `rampAt`. The destinations it may consider are limited to `pace` of its Move (3, 4, 5, then 6 squares of Move 6), so a group closes in together; `safety` scales its cover and threat terms (`positionTerm`); `approach` scales the pull toward the party (`prof.approach x ramp`); `focus` scales how far a target's value (low HP, healer, last hit) pulls it off the average. An enemy that can strike from where it can reach does, whatever the round, so a ring that starts at the party's feet (the maple) attacks at once.

**The `extra-turn` trait (boss pacing).** A unit with `{ "kind": "extra-turn", "slots": n }` has `n` extra initiative slots, so it acts `1 + n` times a round.
- **Initiative.** Every unit rolls its usual d20 + Speed first; then each extra slot rolls separately (after all first rolls, so a battle without the trait consumes the random numbers exactly as before). A slot can land anywhere in the round, Shining Force style: the boss can act twice in a row, or open and close the round. `state.order` holds the unit id once per slot, and `state.initiative` has one entry per slot, the extras marked "(extra turn)".
- **Once a round, and whole rounds of its turns.** Damage over time and the unit's zones count once per round, on its first turn in the order; a later turn (`state.turn.extra`) has a full move and action but does not repeat them, so Poisoned does not hit twice. A condition's turns count whole rounds of the unit's turns (D-258): every one of its turns counts toward the next tick (`ConditionInstance.slotsLeft`, `battle.ts` `endTurn`), so Held 1 on Vessan covers his next two turns in a row, in any order.
- **Skips.** A Held holder is skipped on every slot; a knocked-out unit loses its remaining slots.
- **Display.** The turn-order panel shows one chip per slot. The active chip is the one at `turnIndex` (not any chip with the unit's id), and a later chip of the same unit has a gold bar under it and a `2` suffix on its label (`HudTurnEntry.extra`).
- **Tests.** The slice's `test-boss-twice` carries the trait (rules tests: `src/rules/extraTurn.test.ts`; the `battle-boss-turn-order` screenshot case).

**Healing Word revives at range.** Not a new block: a `heal`-verb ability may aim at a knocked-out ally (target `ally`) and revives it with the healed HP, at any range the ability has. Tested with the slice's `test-heal-word` at its full range 4 (`src/rules/heroBlocks.test.ts`).

### 8.3 The battle scene's loop

Start: build units from the session's party and guest, publish the panel, fire `battleStart`. Loop: `startNextTurn` → show its events in the box (round start, damage over time, conditions wearing off, skipped turns, waves) → fire `round` events at a round start → hero turn (menus) or enemy turn (AI) → each action resolved, then shown (cutaway, or the box when cutaways are off) → fire `unitDown` events for anything that went down. End: the end-of-battle sequence in the box (victory or defeat, XP, level-ups, drops), then, after a win, the `victoryScene` event on the battle map, write the party back to the session, return to the field with the outcome (and its `victory` event).

**The battle camera (Q-34a, note 10).** It matches the original's: it never teleports and never moves without a reason. It stays still while the acting unit, and the target of its action, are comfortably in view; when one would be off-screen or under the panels (the message box and the info bar along the bottom) it glides the shortest way, 200 to 300 ms, and the turn waits for it. An enemy that holds its ground (D-196) never moves it. Speakers in a battle scene are brought into view the same way.

**Where the text box sits (D-194, SF2's rule).** The dialogue box is at the bottom unless that would hide the speaker. The scene passes `showDialogue` / `askDialogue` a `focus` function (`DialogueOptions` in `src/ui/dialogue.ts`) that says where the line's speaker is on screen (the field finds the entity by npc or entity id, a hero as the party's sprite, and falls back to the entity being talked to; a battle finds a hero, an enemy tag or a prop). When several map characters share a speaker id (the North and East guards both speak as `guard`), `FieldScene.speakerEntity` picks the one being talked to, then the one nearest the hero; the camera glide uses the same choice (playtest B1). For each page the box tries bottom, top, then bottom and top with the portrait frame on the other corner, and takes the first arrangement that hides nothing. QA: the box records what it covers in `window.__dialogue`, and `Session.shot` fails any screenshot where the box covers more than 5% of the speaker's sprite (`qa/lib/dialogueCheck.mjs`).

**Player text lives in content (note 34).** `npm run check:text` (part of verify's static step) fails any player-facing string literal in `src/`; words come from `content/<campaign>/text.json` through `textOf` (`{name}`-style placeholders). The few leftovers waiting to move are listed in `scripts/player-text-debt.json`, which can only shrink.

---

## 9. Saves

`src/engine/save.ts`. A few slots per campaign in `localStorage` (D-056), key `ishetar:<campaign>:slot<N>`.

```ts
interface SaveFile {
  format: number;          // the save format version (SAVE_FORMAT, now 6)
  campaign: string;        // campaign id; a save never loads into another campaign
  savedAt: string;         // ISO time
  summary: { level: number; map: string; mapName: string; playMs: number; chapter?: string };  // for the slot cards
  session: Session;
}
```

- **Versioned with migrations.** `SAVE_FORMAT` is bumped whenever the session shape changes; `MIGRATIONS[n]` upgrades a format-n file to n+1, applied in order. A save from a newer format is refused, never guessed at. Format 2 removed `session.settings` (§9.3); `MIGRATIONS[1]` drops it. Format 3 added `session.entities`, where story events left moved NPCs and objects (§7.4); `MIGRATIONS[2]` gives an older save an empty one, so its entities stand where their maps put them.
- **Sanitized against the content on load.** Content changes between versions (an item renamed, a map redrawn), so loading drops what no longer exists and repairs what can be repaired: unknown items, gear, runes and conditions are removed; unknown heroes leave the party; equipped abilities the hero no longer knows are dropped, and a chosen list that lost the free attack gets it back in slot 1; HP and pool are clamped to the hero's current maxima; a position on a missing map or a blocked tile moves to the manifest's start; a remembered entity move whose map or entity is gone, or whose tile is off the map or cannot be entered, is dropped (the entity returns to its map's own place), and the party's position is checked against entities where they now stand. Each repair is reported, so a save never crashes the game. A stray legacy `settings` field is stripped here too.
- **Format 5 (Q-22)** added `session.leader`, the hero chosen at the hero choice. `MIGRATIONS[4]` gives an older save the first hero in its party (who led it), and the sanitizer puts the first hero in if the leader is not on the roster. A new game puts the chosen hero first in the party (`newGameSession(c, leader)`).
- **Format 6 (D-303, Chapter 2)** added `session.chapter`, the chapter the party is in (1-based). `MIGRATIONS[5]` makes every older save Chapter 1, including a save made in Ishetar after the maple: that one then meets the `load` event `c2-card-on-load` (`content/ishetar/events/c2-01-chapter-seam.json`), which plays the "CHAPTER 2 / Level Cap: 5" card once and moves it to chapter 2 (D-381). The sanitizer clamps `chapter` to the manifest's chapters (a campaign without any is always 1). The guest seat (`session.guest`) and the story flags were already in the format, so Sprigg and Chapter 2's flags need no bump.
- **Kept saves (D-268).** `qa/saves/` holds a real save file from each published point; `chapterSeam.test.ts` loads every one on each `npm test` and checks it loads with no repairs, in the same place with the same party and flags. See `qa/saves/README.md` for adding one.
- **The stat tables changed under old saves (D-280 to D-286)**, so no format bump: stats come from the growth tables at battle time, and the sanitizer re-derives each hero's `maxHp` and `maxMana` from them on every load. Current HP and pool are clamped to the new maxima; a hero who was full stays full, a damaged one is not healed, a knocked-out one stays down, and XP is held below the next level's cost (`xpNeeded`). Tested in `chapterSeam.test.ts` against the kept saves.
- **Loadouts need no format change** (Q-6). What the blacksmith and the relearner write was already in the format: each roster hero's `gear`, `rune` and `equipped` (the chosen ability slots; `[]` = the default), and the session's `gear` and `runes` pool. `SAVE_FORMAT` was 3 then; it is 5 now. A save that never visited either NPC loads exactly as before, because an empty `equipped` still means "the first learned abilities in order".
- **Load results are explicit:** `{ ok: true, session, repairs }` or `{ ok: false, reason: 'empty' | 'corrupt' | 'newer' | 'other-campaign' }`, so the slot menu can tell "empty" from "broken" (the prototype could not).
- **One judge for every save.** `parseSaveFile` (shape, migration, campaign) and `sanitizeSession` are used by slot loading and by import alike. The summary of an imported file is rebuilt from its sanitized session, never trusted.
- **Phone storage** can be cleared by the browser (D-056), which is what export is for (§9.2). Boot asks the browser to keep the site's data (`navigator.storage.persist()`); it may say no. An iPhone can clear a site after about a week away, unless the game is installed to the Home Screen (D-269).

### 9.1 Slots and the chapter seam

`src/engine/slots.ts` lists a campaign's slots as `empty`, `filled` or `broken` (unreadable: corrupt, newer, another campaign's), picks the newest filled slot (that is "Continue"), and formats play time and the saved-at time. Delete empties a slot (`deleteSave`).

The save-select card shows the chapter (`summary.chapter`, written by `chapterLabel(campaign, session)` in `save.ts` from the manifest's `chapters`, §3.2). A save made before chapters existed has no label on its card until it is saved again; the card shows the first chapter's label for it. A campaign without chapters shows none.

### 9.2 Export and import

`src/engine/saveCode.ts` (pure, tested) and `src/ui/domOverlay.ts` (the DOM parts).

- **A text code**: `ISH1.<z|j>.<payload>.<crc32>`. `ISH1` is the envelope version. `z` = the SaveFile JSON deflated (`CompressionStream('deflate-raw')`) then base64url; `j` = plain JSON then base64url, written only by a browser without `CompressionStream` (both always read back). The CRC-32 covers the payload text, so a lost or changed character is caught before decoding.
- **A `.json` file**: the SaveFile as stored (migrated), pretty-printed. Import accepts either; pasted codes may have whitespace, line breaks or wrapping quotes.
- **Refusals** (shown by Miss Tibbets in the one text box, D-060): `empty`, `checksum`, `corrupt`, `newer` (written by a newer game) and `other-campaign`. Nothing is written until a code decodes, migrates, matches the campaign and passes the sanitizer; then the player picks a slot (confirming before replacing a save).
- **The DOM overlay** is a real textarea and real buttons styled like the game windows (16 px text, 44 px buttons) so Android Chrome's keyboard, long-press paste and file picker work. Buttons: Copy (Clipboard API, with a select-and-copy fallback), Save file (Blob download), Paste (Clipboard API), Choose file (`<input type=file>`). The overlay stops `keydown` at its root so the game's input hub does not swallow Space and Backspace while typing; it leaves `keyup` alone (otherwise the key that opened it would stay "held").

### 9.3 Settings are not save data

`src/engine/settings.ts`. **PM call (D-081): settings are device-wide player preferences, so they live in one storage key, `ishetar:settings`, shared by every campaign and slot.** A player who turns battle animations off should not have to do it again per save, and an imported save must not overwrite the preferences of the device it lands on.

```ts
interface Settings { skipCutaways: boolean; autoMessages: boolean; textSpeed: 'slow' | 'normal' | 'fast' | 'instant'; musicVolume: VolumeLevel; sfxVolume: VolumeLevel; consoleTheme: string | null } // VolumeLevel: 'off' | 'low' | 'medium' | 'high' (default low, D-274); consoleTheme: §9.6
```

`settings.get()` is read by the scenes at the moment they need it (battle, cutaway, the text box); `settings.set(patch)` persists and notifies. The save-select list, the field's pause menu and the battle menu's Settings are the same builder (`scenes/settingsMenu.ts`, a list of rows), so they edit the same store. Bad or missing stored values fall back to the defaults. Nothing is stored until the player changes a setting, so a new default (Low volume, D-274) reaches everyone who never has; a player who has changed any setting keeps the whole set they saved.

**Migration choice:** a save-format bump, not a documented legacy field. `SAVE_FORMAT` went 1 to 2; `MIGRATIONS[1]` removes `session.settings` from older files (on load and on import), and `sanitizeSession` strips it from any session object. Old per-save settings are not carried over to the device store (there were only two toggles, and the player sets them once more). Tests: `settings.test.ts`, `slots.test.ts` (migration), `saveCode.test.ts`.

### 9.5 The Home Screen app and the install offer (D-269, D-270)

A phone's browser can clear a site's saves (an iPhone after about a week away); a game added to the Home Screen keeps its own.
- **The app:** `public/manifest.webmanifest` (name "Defenders of Ishetar", short name "Ishetar", standalone) and the icons in `public/icons/`, written by `tools/app-icon/make.py` from the user's title painting (the crop the user picked, D-270). `index.html` links both, plus `apple-touch-icon` for iPhones. Chrome reports it installable (DevTools' `Page.getInstallabilityErrors`, 2026-12-02).
- **The offer** (`src/platform/install.ts`, `TitleScene.offerInstall`): on a touchscreen in the browser, PRESS START first asks `install.offer` in the one text box (D-060). Yes opens Chrome's own install box where Chrome has offered one (`beforeinstallprompt`, held from boot); otherwise the steps, `install.ios` on an iPhone or iPad and `install.other` elsewhere. Then on to the saves.
- **When it doesn't ask:** inside the installed app (`display-mode: standalone`, or Safari's `navigator.standalone`), after Chrome reported an install (`ishetar:installed`), a second time in one visit (Yes or No), on a computer, or in an automated browser unless `?install=1` / `?install=ios`.
- **Saves don't cross on iPhones:** the installed app keeps its storage apart from Safari's, so the iPhone steps point to export and import (§9.2).
- **Boot asks the browser to keep the site's data** (`navigator.storage.persist()`), which helps on Android; it may say no.

### 9.6 The phone console's themes (D-271, D-272)

The console under the phone's screen is page markup in `index.html` (`#pad`), coloured by CSS variables on `:root`: `--module`/`--module-lo` (the console, a gradient), `--key`/`--key-hi` (the D-pad, the pills and the stick's ring), `--hub`, `--ab`/`--ab-hi`, `--ab-text` and `--label`.
- **The themes are content:** a campaign's optional `consoles.json` lists them in the order Settings cycles them, the first being the default (`ConsolesSchema`). Ishetar's seven are the user's (D-272): Ishetar, Game Boy and one per hero, each coloured from the user's portrait. A campaign without the file keeps `index.html`'s colours, which equal Ishetar's default.
- **The contrast rule** (`campaign/consoles.ts`): the keys and A/B at 3:1 against both ends of the console, the labels at 4.5:1 and the A/B letters at 3:1 against A/B. The campaign fails to compile when a theme breaks it, and `consoles.test.ts` checks every campaign's themes and that `index.html`'s defaults are still Ishetar's.
- **Painting:** boot applies the stored theme once the campaign loads and repaints on every settings change (`platform/console.ts` sets or clears the variables on `<html>`).
- **The Settings line** ("Console", the theme's name in capitals) shows only on a touchscreen (`body.touch`, or `?pad=1`) and only when the campaign has two or more themes. Right or confirm steps forward, left back. The pick is `consoleTheme` in the device's settings (§9.3); an id the campaign lacks falls back to its default.
- **Screens:** the `console-theme` case (Razr) shows the line on Ishetar, Game Boy and Lyra.

### 9.4 Save select (Miss Tibbets)

*(Q-22: her words are the original game's and live in `text.json` (§3.9), keyed by their story-script ids. The first start says `tibbets.intro.1-3` and then `tibbets.ask`, and the slots appear with that last line. An empty slot asks `tibbets.new-ask`, then goes to the hero choice; a filled one says `tibbets.continue` and opens the Continue, Export, Delete menu; the delete question is `tibbets.delete-ask`.)*


`scenes/SaveSelectScene.ts`. Her large portrait is the catalog `portrait` of the art id `miss-tibbets` (`face-miss-tibbets-lg`); with no portrait the left column is just Settings and Import. Her words are in `scenes/menuText.ts` (interface lines, not story). An empty slot offers New Game (she asks first); a filled slot opens Continue, Export and Delete (she confirms, cancelling to "No"); a broken slot offers Delete. New Game starts whatever the campaign's data says: `newGameSession` from the manifest's `start`, then the field fires the `newGame` trigger (§7.2), so an opening narration over an illustration is content, not engine code.

---

## 10. Extension rules for future campaigns

### 10.1 What is data (no engine code)

Everything a designer writes for a chapter or a new campaign:
- heroes, growth tables, learnsets, guests; monsters, their AI profile and tier, drops; abilities from the existing verbs, shapes, targets, rolls and riders; conditions built from the existing condition building blocks; zones; items, tonics, gear (from existing trait kinds), runes;
- terrain types, terrain kinds, movement types and costs; every balance number in `rules.json`; new AI profiles and tiers (as new weight sets);
- battle maps, waves, tags; hubs, overland maps, stages, entities, spots; NPCs and which services they offer;
- dialogue, story events (from the existing triggers, conditions and actions), illustrations;
- art designs, in the campaign's art pack (D-059: a character is part definitions, so revising one regenerates its frames).

### 10.2 What needs a new engine building block

A new **kind** of thing, as opposed to a new instance of a known kind:
- a new verb, shape, target kind or roll type;
- a new condition behaviour (a field on `ConditionDef` that the rules must act on), a new trait kind, a new zone behaviour;
- a new trigger, condition or story action;
- a new NPC service (a new menu), a new scene type;
- a new AI behaviour that isn't a reweighting of the existing terms.

**How to add one:** add the field or union member to `src/campaign/types.ts` and its schema in `schema.ts` (with a default, so existing content stays valid), the reference checks in `compile.ts`, the behaviour in the rules engine or the scene with tests, test content in `content/slice/` that exercises it, and a line in this file. A building block is never named after the campaign that first needed it ("extra-action-if-stationary", not "azrael-steady-hands").

### 10.3 Changing the format

Adding an optional field with a default is not a format change. Renaming or removing a field, or changing a field's meaning, is: bump `formatVersion`, update every campaign folder in the same commit, and note it here. Save format changes follow §9.

---

## 11. Open questions

| # | Question | Notes |
|---|---|---|
| A1 | **Bosses act once per round** (power-curve §15.2). | Built (D-083, Q-2): the `extra-turn` trait, a separately rolled extra initiative slot (§8.2). Open: how many bosses use it and at what damage per action; wait for the first boss playtest. |
| A2 | **Title screen and Continue.** | Done (D-081): the title, save select, Continue and New Game are built (§6, §9.4). What remains is content: the opening narration, fired by the `newGame` trigger. |
| A3 | **Blacksmith and relearner menus.** | Built (Q-6, §3.6): both menus, drivable by keyboard and touch pad, with tests and screenshot cases against the slice's test NPCs. Open: real NPCs (Hrothgar, Sombra) and their own voices come with Chapter 1 content; the lines the menus speak are generic (`scenes/serviceText.ts`). |
| A4 | **Save export/import** for phones that clear storage (D-056). | Done (§9.2): a text code and a `.json` file, from save select. |
| A5 | **Mid-battle saves.** | Not planned: saves happen on the field. Battle state is not serializable by design (no need). |
| A6 | **Shared texture memory between the two Phaser games.** | The panel generates its own copy of the textures (module review). Fine at this art size; revisit if boot time grows with the real cast. |
| A7 | **Entity moves don't persist.** | `moveEntity` moves an NPC for the current visit only; a lasting change is a `when` variant of the entity (the hub-stage pattern). Add persisted positions only if a chapter needs them. |
| A8 | **Seeing the scenes run.** | Done: `npm run verify` drives the real scenes headless and compares the screenshot baselines (`qa/README.md`), and the playthrough tests walk Chapter 1. |

---

## 12. Audio (D-114)

A first draft, never heard by its author when it was written (headless Chromium has no ears); the review page is how to listen. **Music is generated by code from data, or it is a sound file** (below).

- **Sound-file tracks (Q-22, D-152).** A `music/<id>.json` may be `{ id, name, file, loop = true }` instead of a tracker track: `file` names a file in `content/<campaign>/audio/files/` (mp3, ogg, wav or m4a; `validate-content` checks it is there). The engine plays it through an audio element routed into the same music bus (`MediaElementAudioSourceNode`), so the music volume setting and mute treat both kinds alike, `playMusic(id)` with the track already playing leaves it alone, and a file with no URL or a browser that refuses it stays silent. `src/audio/soundFiles.ts` is the loader that gives the build's URLs (`audio.setFiles`). A sound-file track has no notes, so the review page lists only the tracker tracks. Ishetar's `title-screen` (the manifest's `music.title`) and `town` (the `ishetar-town` map) are the user's original `title_screen.mp3` and `town.mp3`, copied unchanged; the title theme starts on PRESS START and carries through the save screen, the hero choice and the opening, and the town's starts when the opening ends.

- **Data** (`content/<campaign>/audio/`, validated by `src/audio/schema.ts` and the compiler, so the swap test holds): `music/<id>.json` is one tracker-style track (tempo, channels, patterns, order, loop point; `README.md` in the folder explains every field) and `sfx.json` holds the effects. The compiled campaign carries them as `Campaign.audio`. A map's or encounter's `music` and the manifest's `music.{title,victory,levelUp}` name tracks by id, and a missing track is a compile error. The engine asks for effects by a fixed set of names (`SFX_EVENTS`: `menuMove`, `confirm`, `cancel`, `hit`, `miss`, `crit`, `heal`, `levelUp`, `door`, `blip`); an effect the campaign does not define is silent.
- **Code** (`src/audio/`): `notes.ts` (tokens, pure), `sequencer.ts` (flattens a track to events on a row grid; `scheduleWindow` returns the notes inside the next stretch of audio time and wraps at the loop point, pure and unit-tested), `synth.ts` (pulse by duty via PeriodicWave, triangle, saw, two-operator FM, noise drums; envelopes and vibrato), `engine.ts` (the `audio` service: a 40 ms timer tops up a 350 ms lookahead, so the audio clock does the timing), `offline.ts` (renders to samples for the review page's level check).
- **Safe where there is no sound.** With no `AudioContext`, or under automation (`navigator.webdriver`, which the screenshot gate sets; `?audio=1` overrides), every call is a no-op, so screenshots are unchanged. Before the first gesture the context does not exist; `audio.unlock()` (the title's PRESS START, plus a first-gesture listener installed at boot) creates and resumes it, and music asked for earlier starts then.
- **Wiring.** Title: PRESS START unlocks and starts the title theme (it plays on through save select). Field: entering a map starts its `music`; a cross-map warp plays `door`. Battle: the encounter's `music` starts with the battle; hits, crits, misses and heals play their effects; a victory stops the music and plays the victory jingle; a level gained plays the level-up jingle (the `levelUp` effect if the campaign names none); the text box blips as it types. Every `Menu` plays `menuMove`, `confirm` and `cancel`. Jingles duck the music rather than stopping it. A track already playing is never restarted by asking for it again.
- **Settings** (§9.3): `musicVolume` and `sfxVolume`, off, low, medium (default) or high, in the settings menu. `levels.ts` maps them to bus gains.
- **Listening:** `npm run dev`, then open `/audio.html`: every track and effect with a play button, and a Check button that renders offline and reports peak, loudness and silent share. `?campaign=<id>` picks the campaign.
- **Tests:** `src/audio/audio.test.ts` (tokens, schema, sequencer timing and loops, the no-op engine, the Ishetar content).

---

## 13. The Combat Guide (D-144 to D-147; playtest notes 3, 4, 7 and 13)

Two halves (`scenes/guideMenu.ts`; the words come from `engine/guide.ts` and `engine/ui/*`, pure and tested, and every label is a `text.json` entry):

- **General pages** (Hrothgar's Guide): `content/<campaign>/guide.json` holds the structure and voice of each page (`id`, `title`, `screens`). A screen's lines are bullets (`- `), headings (`## `), table rows (`| a | b |`, with a `|---|` row marking the one above it as the header), data tables (`@conditions`, `@movecost`, `@landeffect`, `@items`: built from the data, in `guide.ts` DIRECTIVES) or, rarely, one line of prose. **No number is typed by hand:** a line holds `{path}` tokens (`{rules.landEffectCap}`, `{move.baseMove}`, `{manifest.partySize}`; the roots are `rules`, `move`, `terrain`, `cond`, `items`, `heroes`, `abilities`, `manifest`; `{path:pct}` shows 0.5 as 50%) resolved against the campaign's own data when the page is shown. A token with no value throws, so a stale path can never reach the player. `ui/guidePages.ts` lays a screen out and splits it onto more screens when it doesn't fit (a long table by rows, its header repeated).
- **Written ahead of the data.** A page may list data paths in `pending`: a line citing a pending path the data doesn't have yet is left out (and a heading left with nothing under it goes too). `guide:check` lists the paths it waits for, and fails once one arrives, so the page is re-read and the path leaves the list. (The Experience page was written this way ahead of D-207's `rules.xp`, and left `pending` when 4b landed.)
- **Hero pages** (Sombra's Guide): one status page per hero (`ui/heroStatus.ts` the model, `ui/StatusPage.ts` the screen): the approved portrait, name, class and a one-line role (`guide.json` `roles`), two columns of stats at the hero's level (theirs if they travel with the party, else 1), the specials (`guide.json` `traits`, and a way of moving other than the party's), then one row per ability in the learnset (level, name, cost, range, first effect). Up and down move the cursor; A opens the ability card for that row; left and right turn to the next hero. A learnset change needs no guide change.
- **The ability card** (`ui/abilityText.ts` the model, `ui/AbilityCard.ts` the window): one line of prose (the description's first sentence) and a table read from the ability's data: Type, Target or Area (its squares counted from `rules/shapes.ts`), Range, Cost, Effect with its dice, then Save, Conditions (rolled durations as dice, what a passed save leaves, the condition's effect worked out from its definition, "until broken" and how it breaks) and Note only when they apply. The same card is the guide's, Sombra's Relearn's and the battle's ability menu's (under the menu, on its side of the screen).
- **The staleness gate.** Each general page records `stamp`, the fingerprint of the data it draws on (its `watch` list, its tokens, its data tables' data and its `pending` paths). The hero pages' `heroStamp` covers the heroes, their abilities, conditions, zones and the guide's trait and role lines. `npm run guide:check` (a step of `npm run verify`, also under `--quick`) fails and names the page when the data moved since the stamp, when a page was never stamped, when a hero has no role line, or when a pending path arrived. After re-reading the page: `npm run guide:stamp -- <page|heroes|all>`. `npm run guide:draft` writes the whole guide to `planning/story/combat-guide-draft.md` for the user's review (`engine/guideDraft.ts`).
- **Where it opens:** Hrothgar's menu (general), Sombra's menu (heroes) and the field menu's Guide (both). The field menu is Party, Inventory, Guide, Settings, Close; saving is at Pelor's shrine only (the shrine's words are `town.shrine.*`).
- **The turn strip** (D-045, note 13; `hud/HudScene.ts` `buildStrip`): the battle's companion panel shows who acts now and who's next with their names, then the rest of the round in order, each unit's face cut from its own map sprite (`HudTurnEntry.spriteKey`). Units that have acted or are down leave the strip; a dim "R2" closes the queue; a new round refills it and flashes the round box. Tapping a face looks at that unit. A condition that lasts until broken shows no counter anywhere (`isUntilBroken`).

## 14. Maps: the floating-wall rule

On any map, a building wall or door cell from the town tile set (`timber`, `plank`, `marble`, `doorTimber`, `doorPlank`, `doorHoly`) must have a roof, wall or door cell directly above it. Otherwise it reads as a loose plaster square, and `validate-content` fails with the cell's coordinates ("floating wall"). The older generic `wall` and `door` tiles (dungeons, castles and interiors, where a wall row stands alone) are not checked.

## 15. Notes moved from the decision log (the 2026-12-02 audit)

*These were logged as "PM calls". They're code and engine notes, not the user's decisions (DECISIONS.md, "How this log works"). Where one touches the game's content or rules, the original game and the user's decisions win.*

**From D-012 (2026-11-27)**
Everything is drawn at the game's low native resolution with pixel fonts, then scaled up by whole multiples so the edges stay crisp. The output format (SVG, canvas or pre-rendered images) is decided by the tests.

**From D-058 (2026-11-27)**
**Technical choices for the slice.** These are made by Claude and tested by the slice.
- **Engine:** Phaser 4 (latest stable), TypeScript, Vite.
- **Screen:** a native resolution of 256×224 (SNES), 16×16 tiles. The game is drawn at native size and scaled up by whole multiples, so pixels stay crisp.
- **Phones:** portrait, laid out like a Game Boy: the game screen on top and the controls below it.
- **Desktop:** the screen only, played with the keyboard.
- **Controls:**
  - **Touch:** an on-screen D-pad, A (confirm), B (cancel) and Start (menu). In battle you can also tap a square directly.
  - **Keyboard:** arrow keys or WASD, Z or Enter (confirm), X or Escape (cancel).
- **Art:** palette-based pixel art defined entirely in code and turned into images when the game starts. There are no image files, and the pixel font is defined in code too.
- **Sprite sizes:** map sprites are 16×24 (a 16×16 tile with the head overlapping the tile above). Battle cutaway sprites are about 64×64.
- **Basic animation set:**
  - **Map:** 2 walking frames in each of 4 directions.
  - **Cutaway:** idle, attack, cast and hurt.
- **UI:** all game UI is drawn inside the game screen at native resolution. Only the touch controls are HTML, below the screen.
- **Content:** stored in data files.
- **Rules:** written as plain TypeScript, separate from the engine, with automated tests (Vitest).
- **Location:** `prototype/` in this folder. It's throwaway (D-032), so no git (D-039). Its build folders are excluded from Dropbox sync (D-041).
- **Playing it on a phone:** a local dev server reachable over Wi-Fi. Putting it on a hosted public URL waits for the user's permission.

**From D-063 (2026-11-27)** (replaces D-032)
**Proven prototype modules are promoted into the real codebase, not rewritten.** Each one is reviewed first, then promoted:
- the rules engine with its tests (`src/rules`, `src/data` as the first campaign's data)
- the art toolkit and rig (`src/art`)
- the UI kit (`src/ui`)
- the platform layer: input, integer scaling, the phone layout (`src/platform`, `index.html`)
- the companion panel (`src/hud`)
- the dev preview page and the QA snapshot harness

The scenes (overworld, battle, cutaway, combat tester) are rebuilt on a proper scene and story-event framework, reusing their proven pieces.

**From D-078 (2026-11-27)**
**The engine's foundations (foundation sprint, mini-phase 2).** The full design is in `ishetar/docs/architecture.md`; these are the calls in it a later session shouldn't re-decide.
- **Content is JSON** in `content/<campaign>/`, validated by zod schemas (zod 4.6.7, the one dependency added) and compiled into one typed campaign with every reference checked. `npm run validate-content` checks every campaign folder.
- **The rules engine reads content through one registry** (`src/campaign`), not content passed into every call: one campaign runs at a time, and it's the smallest change to the proven rules code (D-063).
- **`content/slice/` is the frozen test campaign:** the prototype's values plus test content for every building block. Balance work happens only in `content/ishetar/`.
- **Every balance number lives in the campaign's `rules.json`.** There are no hidden engine defaults.
- **Art is named by id** through a catalog per art pack. Character designs live in the campaign's art pack (`content/<pack>/art/`); the toolkit stays in `src/art/`.
- **Story events: one trigger runs one event,** the first match in file order. Hubs change with the story through conditions on entities and tile patches, not copies per stage (D-055).
- **One field scene serves hubs and overland maps,** and switches maps in place so an event can continue across a warp.
- **Saves are per campaign,** versioned with migrations, and repaired against the current content on load instead of failing.

**From D-079 (2026-11-27)**
**Mini-phase 2 (engine) is complete.** `ishetar/` (repo `PaleoDM/ishetar-game`; named `ishetar` and private until 2026-12-02, D-263) has:
- the architecture and content format (`docs/architecture.md`)
- zod-validated campaign content, and a swap-test check that fails if engine code names campaign content
- versioned saves
- story events as data
- the promoted modules, with 260 tests
- every rules building block from the design docs
- the slice rebuilt as the test campaign `content/slice/`

**Parity checked by the PM** with a headless Playwright run at the Razr's size (`qa/pm-parity.mjs`): the field, the Sage (as a story event), a full battle with cutaways to victory in round 7, and the return to the field. No console errors.

**Open items for Chapter 1** (architecture.md §11):
- bosses act once per round, so they may need an extra-action trait
- there's no title screen or load menu yet
- the blacksmith and relearner menus
- save export and import, in case a phone clears its storage
- NPC moves don't persist between visits
- the battle panel doesn't show live XP

The architect's own calls are logged as D-078.

**From D-082 (2026-11-27)** (mini-phase 3 logistics and one engine call)
- **Settings are device-wide player preferences, not save data.** Text speed, battle animations and auto-advance live in one storage key, so they apply before a save is chosen and are the same for every slot. The menus builder moves them out of the session properly: either a save migration, or a documented legacy field that is ignored.
- **Mini-phase 3 runs three agents in one shared clone** (the user approved the third). Each agent owns named paths. Each commits with a pathspec (`git commit -- <paths>`), so none sweeps up another's staged work. No pulls are needed, since `ishetar/` is the only clone.
- **The power-curve measurements used a QA-only fixture** of the five heroes, built from `heroes.md`. Retired on 2026-12-02 with the report (`qa/README.md`).

**From D-099 (2026-11-27)** (art trial 2, sizes, and the screen)
- **Trial 2 (pxl) is the closest yet, but it does not pass the bar.**
  - **What works:** Lyra reads as a Shining Force-style battle sprite at the right size (about 71 px in 96×96), with clean outlines and a good stance. Building the attack frame as a patch over the idle frame works.
  - **What's weak:** flat cloth, blob hands, flat hair, a small profile face, a blob-like weapon head, and soft contrast.
  - **Next:** pxl is the method for the next passes. The pass is judged against the real Sarah sheets at native size, and an independent critic scores each one. Trial 1's 3D render stays a possible base for form. It isn't shown to the user until it passes.
- **Every format adopts Shining Force II's measured sizes (D-097, D-098):**
  - map sprites in 24×24 frames
  - map tiles at 24×24
  - battle sprites in 96×96 frames
  - portraits at 48×64

  The conversion is queue item Q-18, run overnight before the Chapter 1 events are wired in. Placeholder art is padded into the new frames.
- **The screen stays 256×224 (PM call).** The user didn't take up the 256-versus-320 question, so the recommended option stands. The phone layout and every menu stay as they are. The trade-off is about 10×9 tiles visible instead of Shining Force II's 13×9. It's open to the user's veto.

**From D-213 (2026-11-29)** (commits `891ce06`, `83761a8` and `b47540a`; the user may veto any of these)
- **Built:**
  - the original's hero stats, HP, Mana and Ki for levels 1 to 5
  - the learnsets: two abilities at level 1, the third at level 3
  - all 15 hero abilities and the 11 Chapter 1 monsters, exactly as the original defines them
  - the cross shapes for Shatter, Entangle and Fire Breath
  - a full refill on level-up
  - a parity test (`src/campaign/originalParity.test.ts`) that fails if any of these drift from `tools/original-ref`
- **Where the original's data and code disagree, the data's stated intent wins:**
  - **Hide** breaks when Azrael attacks or takes damage. That's the data's `breaksOn`; the code only broke it on a hit.
  - **Azrael's double action** applies only if he doesn't move. That follows the trait's name, `double_action_if_stationary`; the code allowed act, move, act.
  - **Poison's 1d4** is rolled once when it lands and kept, as the original does.
- **Entangle's zone** is in the original's data, but its code never ran it. It's built from the data: 1d4 turns, difficult ground, 1d6 on entering and at turn start, half on a save, affecting enemies on the ground only.
- **Immunities removed:** the death dog's poison immunity and the hellhound's burn immunity, because the original has none.
- **Vessan keeps his extra turn.** That's the boss pacing the user accepted earlier (D-087), not in the original.
- **The verify step "Abilities: budgets"** checked the PM's own power-curve budgets, which the original's abilities don't meet. It became report-only (D-200), then was retired on 2026-12-02 (`qa/README.md`).
- **Level-ups still happen mid-battle,** which D-208 says they shouldn't. It's fixed in 4b with XP, at the end of the battle.
- **Measured, not tuned (D-200):**

  | Battle | Party level | Win rate |
  |---|---|---|
  | South Gate | 1 | 98% |
  | Hunting Paths | 2 | 96% |
  | Shrine | 2 | 46% |
  | Den | 3 | 100% |
  | Maple | 3 | 44% |

**From D-214 (2026-11-29)** (commits `d14e42b`, `61291b5`, `0b7761b`; the user may veto)
- **XP is built as D-207,** with these details:
  - The catch-up bonus is its own line ("+3 catch-up"), applied after the cap.
  - A zone's damage earns no action XP, but it still counts as helping toward a kill.
  - A heal or buff that changes nothing earns nothing.
  - Level-ups and the full refill happen when a battle ends, whether it's won or lost (a defeat keeps its XP, D-050).
- **Items are built as D-210 and D-211:**
  - **Consumables:** the original's four. Celestial Tears cures one condition, as the original did.
  - **Gear:** the original's five accessories, each working once per battle, except the Swift Anklet, which always applies.
  - **Rune:** the +1 Damage Rune adds 1 to every damage roll, before a passed save halves it.
  - **Drops:** one Chapter 1 drop table with the original's weights. Gear the party owns leaves the table. The chance of a drop is set per encounter.
- **Aggression is built as D-212,** using four ramps that run from round 1 to a commit round of 4. Two are the spec's: safety goes down and the pull toward the party goes up. The coder added two more: target focus goes up, and the advance pace grows from 3 to 6 squares a turn. The pace ramp is what keeps units in formation early on.
- **Land effect (D-046) is restored on the five Chapter 1 maps:**
  - **+1 Defense:** trees, undergrowth, logs, mossy rocks and den boulders. The maple's crown, bole and roots also give it, which is a coder's call: they give the wisps that fly over the tree some cover.
  - **+1 Resilience:** the shrine's dais and the maple's spring.
  - **No bonus:** the steps and the shallow pond.
- **The PM also removed the five heroes' level 5 to 10 learnset entries** (`ebe4989`). They were the PM's own inventions (rule 3), and they showed up dimmed in the new guide pages. Chapter 2 decides levels 5 and up.
- **Open issue for the user: how far apart the heroes level.** The pacing report (`npm run pacing`) shows the party's average on target: about level 1.6 after the South Gate, 3.0 after the shrine and 4.1 after the maple. But the heroes spread far apart, up to about 3 levels by the maple. Vicas and Lyra fall behind, and Thump and Rooker pull ahead. That breaks D-207's half-level test. Tuning the cap or the +2 didn't close it, so it needs the user's decision.

**From D-216 (2026-11-29)** (commits `ca90861` and `303df07`, merged and pushed; the user may veto)
- **The hero status pages are SF2-style:** the portrait, class, a one-line role, a two-column stat block, and one row per ability. Pressing A on a row opens the ability card. The card can't stay open next to the list, because three rows plus the card don't fit.
- **One ability card is used everywhere:** in Relearn, on the status pages and in battle. It's one line of prose, then Type, Target or Area, Range, Cost and Effect with its dice. Save, Conditions and Note appear only when they apply.
  - **In battle, the card replaces D-147's one-line help** (the user's note 4).
  - **The Type labels are:** Attack, Spell, Heal, Boost, Weaken, Restore, Terrain.
- **Hrothgar's seven pages are bullets and tables,** and every number comes from the data. The Experience page teaches D-207.
- **The turn strip** shows ROUND, then NOW and NEXT with full names, then the rest of the round. Each face is cut from the unit's own map sprite. Initiative numbers aren't shown.
- **The catch-up flag** shows on the party card as a green "XP+", not on the strip.
- **Copy the 4c designer wrote,** for the user's copy edit: the heroes' one-line role labels (`guide.json` `roles`) and the shorter trait lines.
- **Still open:** the field menu's Party status screen is still the old small window. It's a candidate for the new status page.

**From D-219 (2026-11-29)** (commits `b87072b`, `e0a1f98`, `d7da364`, `03f523e` and `4c33bf0`; the user may veto)
- **Walk-on locations:** a map can list `locations`, which are blocks of squares.
  - Any square inside one can be stood on, and stepping onto it from outside fires its `enter` trigger once.
  - Art in a location, or any art that isn't solid, draws under the hero.
- **The dev scene select:** in a dev build with `?debug=1`, the title opens a list of checkpoints, and `?debug=1&at=<id>` jumps straight to one.
  - The 12 Chapter 1 checkpoints are in `content/ishetar/dev-checkpoints.json`.
  - The coder added the flag `alarm_sounded`, so a checkpoint doesn't replay the gate alarm.
- **Approved portraits only:** `content/ishetar/approved-portraits.json` lists the user's 12. Every other speaker talks under their name with no portrait, so the stand-in portraits are gone (D-193).
- **Content checks:** `src/campaign/checks.ts`, run by validate-content, covers walk-on triggers, art hiding the hero, exits landing at the right gate, approved portraits, the terrain port against the original's grids, reachability, and the starting gap.
  - The terrain port, reachability and starting gap already pass on all five battles. The maple is marked `ambush: true` (D-203).
  - The other checks report their findings with a `PHASE 5` marker. They become blocking as Phase 5 fixes each one.

**From D-087 (verify lesson):** verify must check committed work, not the shared working tree. `npm run verify:head` checks a clean copy of HEAD.

## 16. Chapter 3's building blocks (the build agent's notes, 2026-12-06)

- **The Restful Lily is seven generated maps.** `tools/art-tiles/ch3_maps.py` writes `content/ishetar/maps/` (the coast road, the Lily's four maps, the dungeon's two rooms) and the five fights' encounters from the approved drafts and `ch3_positions.FIGHTS`. Run `export_ch3.py` first for the tiles. Never rerun the older `export.py`: it deletes the Chapter 3 object files. `tools/ch3_story.py` writes every Chapter 3 line and event (text only from the build spec) and gives the older Ishetar lines a `not chapterAtLeast 3` guard.
- **Joins are location pairs.** A draft join's `at` becomes a `to-<map>` location, and its `arrive` the other map's `from-<map>` spot. Each location has an `enter` event warping to the other map's spot. Leaving A for B arrives at B's `from-A`.
- **`spot` entities** (`kind: "spot"`) are invisible, art-less examine squares: the Lily's twelve one-square objects are drawn in the map's own tiles, and a spot on each lets `interact` events fire from any square next to it, as for an NPC. The temple doors' four spots hide once `temple_open` is set.
- **The temple doors open by patches:** `temple_door_ajar`, `temple_door_half` and `temple_open` each patch the four door squares in turn (D-491); the story sets them with a `wait` between.
- **A fight on an explored map (D-397).** The battlefield is the map: each fight's encounter copies the map's legend and rows (Greensong's has the doors open), so the terrain the party walked is the terrain it fights on. The battle is its own scene, so the people not in the fight are simply not in it, and are back on the field after. The hags' creatures carry `offstage` and the tag `creatures`; a `battleStart` event brings them in with `appear`, as Varn's devils were (D-339).
- **Phases (D-473).** Sandbox 1 is `chapterAtLeast 3` and not *fight2_won*; Sandbox 2 is *fight2_won* and not *all_hags_defeated*; the epilogue is *all_hags_defeated*. Every Lily NPC and object has one event per phase, so there is no ordering to get wrong. The flags: `lily_reached`, `temple_doors_seen`, `temple_key`, `temple_open`, `fight1_won`, `fight2_won`, `sylvarie_in_room_2`, `greensong_defeated`, `azirssa_defeated`, `morgana_defeated`, `all_hags_defeated`, `sombra_gone`, plus the guest flags `guest_sombra_joined` and `guest_sombra_left`. A talisman starts its fight (D-494): its event is "line, the hag's line, Roll for Initiative!, startBattle".
- **Aegis** (D-461) is the condition `aegis` with `blocksAbility: true`. In `resolveAction`, an enemy damage or debuff ability aimed at a unit holding it removes it, does nothing else to that unit, and the other targets of an area are unaffected. A zone's tick never calls it.
- **Sombra** is a hero with `guest: true`, level 5, and a four-row-longer growth table than Sprigg's. While she is in the seat the pause menu gains Relearn (D-411). She leaves on the first `enterMap` of Ishetar after *all_hags_defeated*.
- **Saves.** The save format stays 6: no field of the session was added. The upgrade rule is the `load` event in `c3-01-chapter-seam.json` (an end-of-Chapter-2 save plays the card once); `qa/saves/` keeps one from the live build.
