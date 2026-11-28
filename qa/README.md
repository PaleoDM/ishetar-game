# QA: the verify gate

`npm run verify` is the one-command check every agent runs before calling work finished. It needs no human and no
visible browser: battles are simulated in Node, screenshots come from headless Chromium on a fake clock. Exit code 0
means pass, 1 means a gated step failed. A full run takes about a minute.

```
npm run verify                          everything
npm run verify -- --quick               static only (also: npm run verify:quick), a couple of seconds
npm run verify -- --only balance        one or more steps: static, balance, powercurve, screens (comma list)
npm run verify -- --campaign ishetar    balance for one campaign folder only
npm run baselines                       accept the current screenshots as the new baselines (see below)
npm run balance / npm run powercurve    the balance runner / the power-curve report on their own
```

Only one verify runs at a time per working tree (agents share it): a second one waits for the first
(`qa/out/.verify.lock`). Never use, restart or kill the dev server on port 5174: verify starts its own Vite on 5199
(or the next free port) and stops it afterwards.

## What it runs

| # | Step | Gated | What |
|---|------|-------|------|
| 1 | Static | yes | `npm run typecheck`, `npm run test`, `npm run validate-content`, and `qa/selftest.mjs` (the gate's own logic) |
| 2 | Balance | yes | `qa/balance/run.mjs`: N seeded battles per encounter, both sides on the rules engine's AI, against `targets.json` |
| 3 | Power-curve measurements | no, a report | `qa/balance/powercurve.mjs` writes `qa/out/power-curve-measurements.md` |
| 4 | Screenshots | yes | `qa/screens/run.mjs`: cases from `qa/screens.json` in headless Chromium, diffed against `qa/baselines/` |

`--quick` runs step 1 only. A step that crashes fails the run even when it is report-only: a broken gate must never look green.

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

**Targets live in `qa/balance/targets.json`**, keyed by campaign folder id and then encounter id, because the
content format has no difficulty field. An encounter with no entry is **measure-only**: reported, never failing.

```json
"campaigns": {
  "ishetar": {
    "b03-hellhound-den": { "tier": "hard", "n": 150, "party": [{ "hero": "vicas", "level": 2 }, { "hero": "azrael", "level": 2 }] },
    "b01-ridge":         { "winRate": [0.90, 1.0], "note": "an explicit band, no tier" }
  }
}
```

- `tier` picks a band from `tiers` (power-curve.md 11.2: normal 95-100%, hard 70-90%, boss 40-65%, plus party-HP-left
  and KO bands). `winRate`, `hpLeft` and `kos` on the encounter override the tier's. Edit `tiers` to retune bands for everyone.
- Win rate and party HP left (within `hpTolerance` of its band) gate. KOs outside their band and battles that hit the round
  limit are warnings only.
- `party` defaults to the campaign's `start.party`, cut to the encounter's number of `heroStarts`. `n` defaults to 100.
- A target naming an encounter that does not exist fails the run (stale target).
- Using a campaign folder id that is not the default: `npm run verify -- --campaign <id>`.

The slice's `ridge` has a **regression pin** (about plus or minus 10 points around the measured 69%): the slice is a
test campaign with a solo level-3 Wren, so the party-of-five tier bands do not fit it. If you change combat on purpose,
re-measure and move the pin.

**Proposed content field** (not added, per the brief): `"difficulty": "normal" | "hard" | "boss"` on `EncounterDef`, plus an
optional `"party"` for the level the encounter is tuned for. Then targets.json would shrink to tier bands only and a new
encounter could never be forgotten.

## Power-curve measurements (a report)

Uses a measurement-only fixture in `qa/balance/fixtures/` (**not game content**; see its README): the five heroes from
heroes.md and generic tier monsters from power-curve.md 10, built in memory on top of a copy of the slice files, with
30 encounters (3 tiers x levels 1 to 10). It measures what power-curve.md 15 asks: P (XP per hero per battle at X = 1),
Azrael's damage share, Lyra's XP lag, and what a catch-up bonus does over a 20-battle story. The numbers are always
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
