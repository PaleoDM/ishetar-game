# QA: the verify gate

`npm run verify` is the one-command check every agent runs before calling work finished. It needs no human and no
visible browser: battles are simulated in Node, screenshots come from headless Chromium on a fake clock. Exit code 0
means pass, 1 means a gated step failed. A full run takes about a minute.

```
npm run verify                          everything
npm run verify -- --quick               static only (also: npm run verify:quick), a couple of seconds
npm run verify:head                     the whole gate on a clean copy of HEAD (also: verify -- --head, combinable with --quick/--only)
npm run verify -- --only balance        one or more steps: static, balance, abilities, powercurve, pacing, screens (comma list)
npm run verify -- --campaign ishetar    balance for one campaign folder only
npm run baselines                       accept the current screenshots as the new baselines (see below)
npm run balance / powercurve / pacing   the balance runner / the power-curve report / the Chapter 1 pacing report on their own
```

**`--head` is the mode for per-item checks.** The checkout is shared, so another agent's half-written files can fail your run, and your
own uncommitted files can hide a bad HEAD. `--head` makes a temporary `git worktree` of HEAD outside the project folder, links this
checkout's `node_modules` into it (no install), runs the gate there, copies the copy's `qa/out` back here (same summary and diff paths),
and always removes the worktree, also on failure or Ctrl-C. It adds about a second. So commit first, then run `verify:head`:
it checks what you committed, not what is on disk. `--update-baselines` is refused with it (baselines come from the working tree).

Only one verify runs at a time per working tree (agents share it): a second one waits for the first
(`qa/out/.verify.lock`). Never use, restart or kill the dev server on port 5174: verify starts its own Vite on 5199
(or the next free port) and stops it afterwards.

## What it runs

| # | Step | Gated | What |
|---|------|-------|------|
| 1 | Static | yes | `npm run typecheck`, `npm run test`, `npm run validate-content`, and `qa/selftest.mjs` (the gate's own logic) |
| 2 | Balance | yes | `qa/balance/run.mjs`: N seeded battles per encounter, both sides on the rules engine's AI, against `targets.json` |
| 2b | Abilities | no, a report since D-208 (the original abilities are not the power-curve budgets) | `qa/balance/abilities.mjs`: every damaging ability of the five Ishetar heroes simulated through `simulate()` against its power-curve 4 budget (within 20%), heals within 15% of 6.1, terrain zones priced per unit-turn (9), and hit and save odds with the real hero stats within 2 points of 3.2. Writes `qa/out/ability-budgets.md` |
| 3 | Power-curve measurements | no, a report | `qa/balance/powercurve.mjs` writes `qa/out/power-curve-measurements.md` |
| 3b | Chapter 1 pacing | no, a report (D-200) | `qa/balance/pacing.mjs` plays the five Chapter 1 battles in order, carrying the party's XP and levels through, over seeded runs, and writes `qa/out/chapter-1-pacing.md`: each hero's level after each battle against the D-207 target (2 after the South Gate, 3 after the shrine, 4 after the maple) and the gap between heroes (at most half a level). `--xp cap=8,perPoint=1` tries other XP numbers without touching the content. |
| 4 | Screenshots | yes | `qa/screens/run.mjs`: cases from `qa/screens.json` in headless Chromium, diffed against `qa/baselines/` |

`--quick` runs step 1 only. A step that crashes fails the run even when it is report-only: a broken gate must never look green.

## The field and battle-map checks (Phase 4d)

`npm run validate-content` also runs `src/campaign/checks.ts` on Ishetar, and `src/campaign/checks.test.ts` shows each check passing good data and failing bad data. Every allowed exception names its decision: `ISHETAR_SHOW_ALLOWED=1 npm run validate-content ishetar` lists them.

| Check | What fails |
|---|---|
| walk-on (notes 17, 28) | a world-map place that starts from a `step` beside the art, or an `interact` or `approach` trigger, instead of an `enter` trigger on a map `location` |
| hides-hero (note 16) | solid art that reaches over a square the party can walk on, so it would draw over the hero. Art on a location, or not solid, draws under the hero and is fine |
| exits (note 38) | an arrival in Ishetar from the world map at any gate but the one the party left by (`EXIT_PAIRS`: the north gate); a way out away from that gate |
| terrain-port (note 37) | a Chapter 1 battle map whose open, difficult or blocked squares differ from `tools/original-ref/grids/*.json` inside the window `TERRAIN_PORTS` records (mirrors `tools/art-tiles/battlemaps.py`). Allowed: the gate's new top rows, the den's two new rows, the shrine's rearranged columns, the maple's (22,0), all D-203 |
| reachability (note 37) | a hero start with no ground path to within reach of an enemy start |
| starting-gap (note 23) | an enemy that can move (its own movement type, round the heroes) and then hit a hero on its first turn, unless the encounter says `ambush: true` with a decision in `AMBUSH_DECISIONS` (the maple, D-203) |
| portraits (notes 9, 25) | a line whose `portrait` isn't in `approved-portraits.json`. The engine also drops any unapproved portrait at run time, so those speakers talk with none |
| checkpoints (note 39) | a dev checkpoint with a flag no event sets, or a battle level that isn't its encounter file's party level |

**Phase 5 findings.** Today's Chapter 1 content fails walk-on, hides-hero and exits. They are listed with a `PHASE 5` marker and don't block (`PHASE5_PENDING` in `checks.ts`). As Phase 5 fixes each one, take its check out of that set (the test says when); at the end of Phase 5 the set is empty and they all gate. `ISHETAR_GATE_PHASE5=1 npm run validate-content` shows what would block now.

**The dev scene select (note 39).** In a dev build, `?debug=1` makes the title open a list of the checkpoints in `content/ishetar/dev-checkpoints.json` (first row: the normal save screen), and `?debug=1&at=<checkpoint id>` starts straight at one. Each entry holds its flags, map and spot (or the battle to start) and the party level, so content keeps it current.

## Review shots of the Chapter 1 battles

`node qa/snap-battles.mjs [encounter-id ...]` (Q-26b) writes each Chapter 1 battle's opening board on the Razr profile, plus a whole-map overview, to `.snaps/q26b/<id>-razr.png` and `<id>-razr-map.png`. Headless, on its own Vite server and a fake clock; it is a review aid, not a gate, and compares nothing.

## Reading the result

- Console: one PASS/FAIL line per step with its time, and the detail of anything that failed.
- `qa/out/verify-summary.md`: short and human-readable. What failed, where, and the paths of the diff images.
- `qa/out/verify-report.json`: everything, for scripts (each step, its time, per-encounter numbers, per-screenshot diffs).
- `qa/out/logs/*.log`: the full output of each static script.
- `qa/out/screens/<profile>/`: for a failing screenshot, `<case>--<shot>.actual.png`, `.expected.png` and `.diff.png`
  (changed pixels in red); for a case that crashed, `<case>--FAILED.png`, the page at the moment it failed.
- `qa/out/` is git-ignored. Nothing in it is a source of truth.

## Balance

`qa/balance/run.mjs` loads every campaign folder in `content/` (a stub is reported and skipped), and for each
encounter runs N battles with seeds `verify:<encounter>:<i>`, so the same code gives the same numbers on any machine
and any worker count. It reports win rate (with a 95% interval), rounds, hero KOs, party HP left on wins and XP per
hero, and judges them against the encounter's target. Heroes are driven by the engine's own `chooseAction`; a hero
unit has no AI profile, so `qa/balance/policy.json` assigns one (default `hunter` / `tactical`, overridable per hero).
Nothing in `src/rules` is touched. AI-played heroes are a floor for a human player.

**An encounter says what it is.** Its own content has `"difficulty": "normal" | "hard" | "boss"` and, optionally,
`"party": [{ "hero", "level" }]`, the party it is tuned for (architecture 3.7). The runner judges it against that tier's band, so a
new encounter needs nothing in QA and can never be forgotten. An encounter with no `difficulty` is **measure-only**:
reported, never failing.

**`qa/balance/targets.json` holds the tier bands** (`tiers`) and, keyed by campaign folder id then encounter id, the few explicit
overrides an encounter can have: a regression pin on a test encounter, a different `n`, a `party` that overrides the encounter's.

```json
"campaigns": {
  "slice": {
    "ridge": { "winRate": [0.58, 0.78], "n": 200, "note": "an explicit band, no tier" }
  }
}
```

- The tier comes from the encounter's `difficulty` (or a `tier` in the entry, which wins). Bands are from power-curve.md 11.2: normal
  95-100%, hard 70-90%, boss 40-65%, plus party-HP-left and KO bands. `winRate`, `hpLeft` and `kos` in an entry override the tier's.
  Edit `tiers` to retune bands for everyone.
- Win rate and party HP left (within `hpTolerance` of its band) gate. KOs outside their band and battles that hit the round
  limit are warnings only.
- The party is the entry's `party`, else the encounter's `party`, else the campaign's `start.party`, cut to the encounter's number of `heroStarts`. `n` defaults to 100.
- A target naming an encounter that does not exist fails the run (stale target).
- Using a campaign folder id that is not the default: `npm run verify -- --campaign <id>`.

The slice's `ridge` has a **regression pin** (about plus or minus 10 points around the measured 69%): the slice is a
test campaign with a solo level-3 Wren, so the party-of-five tier bands do not fit it. If you change combat on purpose,
re-measure and move the pin.

## Power-curve measurements (a report)

Uses a measurement-only fixture in `qa/balance/fixtures/` (**not game content**; see its README): the five heroes from
heroes.md and generic tier monsters from power-curve.md 10, built in memory on top of a copy of the slice files, with
30 encounters (3 tiers x levels 1 to 10), run under **`content/ishetar`'s own rules base** (`RULES_FROM` in `powercurve.mjs`:
rules, movement, terrain, conditions and zones; XP is measured under D-207's rules). The fixture boss has the `extra-turn` trait (two turns a round) at 0.7 of the guide's damage per action
(`bossActionFactor`, `fixtures/powercurve-tables.json`): two turns at full damage lands the boss tier at 10%, one turn at 81%, 0.7 at 47%. It measures Azrael's damage share, Lyra's XP lag and the tier win rates (power-curve.md 15); the XP-economy parts of that guide (P, the X(L) table, the catch-up story) measured D-051 and went with it, and the pacing report replaces them. The numbers are always
labelled as AI-played lower bounds. It changes no rules and no content; the PM decides.

## Screenshots

`qa/screens.json` holds profiles (`razr`: 412x900 at 2.625x, mobile, touch; `desktop`: 1280x800) and the cases. A case:

```json
{ "id": "field-sage-dialogue", "description": "...", "url": "/?scene=field", "profiles": ["razr", "desktop"],
  "tolerance": { "pixelThreshold": 0.1, "maxDiffRatio": 0.0005 },
  "steps": [
    { "waitFor": "scene:Field" },
    { "key": "ArrowRight" },
    { "waitFor": "window.game.scene.getScene('Field').ui === true" },
    { "advance": 2500 },
    { "shot": "dialogue" }
  ] }
```

Steps: `waitFor` (a named state `scene:<Key>`, `battle:hero-menu`, `battle:menu`, or a JS expression run in the page),
`pressUntil` (press Enter, or `press`, until a state holds: how press-to-advance scenes are walked), `key`, `advance`
(game milliseconds), `eval`, `expect` (fails the case), `shot` (optional per-shot `tolerance` and `mask`: `[[x,y,w,h]]`
regions ignored). A case with `"script": "<name>"` runs a function from `qa/screens/scripts.mjs` for logic a list cannot
express (the smoke flow). `"enabled": false` parks a case; `"waitsFor": ["path", "path::text"]` keeps it as "waiting"
until those files are committed in git HEAD (and contain the text), which is how another agent's screens get switched on.

**Why it is not flaky.** The page clock is faked and paused (`page.clock`), and every wait advances game time and
checks game state. Phaser's loop, tweens and timers therefore run the same frames on every run, whatever the machine
is doing: there are no real-time sleeps. `Math.random` is seeded. Battles use `?seed=`. A run that did not use a fake
clock would diff on animation phase. Any page error, console error or failed request fails the case. Infrastructure
hiccups (a timeout, the page reloading because Vite re-optimised) are retried once and said so; a pixel difference or a
page error is never retried. If a case ever flakes, that is a bug in the case: find the missing state wait.

**Baselines** live in `qa/baselines/<profile>/<case>--<shot>.png` and are committed. A screenshot with no baseline fails
(with the new image in `qa/out/screens/`). Verify never writes baselines. To accept new or changed screens: look at the
images, then run `npm run baselines` (or `npm run verify -- --update-baselines`), and commit the changed files. It only
writes baselines for cases that otherwise passed (no page errors). Review before you accept: a baseline is a claim that
this is what the game should look like.

**Test hooks.** None were added to `src/`. The cases use what the engine already exposes: `window.game` (Phaser),
`window.__battle` (the battle scene), and, in the smoke script only, the field scene's `ui`, `entities`, `placeHero`
(a teleport next to the ridge marker, because the map is 28 tiles wide). If a refactor renames those, the smoke flow will fail
loudly with the name it could not find.

## Smoke flow (`slice-playthrough`)

From the PM's parity check: field, the Sage's dialogue, the pause menu, a walk into the ridge markers, the seeded battle
driven by scripted hero turns (Wren is topped up each turn: this is a flow test, balance is step 2's job) to victory, and back on the
field with the marker gone. Screenshots at each stage. It fails if the battle does not end in victory or the field does not come back.

## Files

```
qa/verify.mjs               the orchestrator (steps, report, exit code)
qa/selftest.mjs             tests of the gate's own judging and diffing
qa/balance/                 run.mjs, sim.mjs, stats.mjs, powercurve.mjs, targets.json, policy.json, fixtures/
qa/screens.json             profiles and cases
qa/screens/                 run.mjs (runner), session.mjs (fake-clock session), compare.mjs, scripts.mjs
qa/baselines/               committed screenshot baselines
qa/lib/                     content reader, worker pool, Vite server, lock
qa/out/                     everything generated (git-ignored)
qa/pm-parity.mjs            the PM's original parity check (kept for reference; needs a running dev server)
```
