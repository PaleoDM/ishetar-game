# Ishetar

An SNES-style tactical RPG built from the Ishetar campaign, and the engine for future Astoria campaigns. Plan, decisions and design live in the sibling `../planning/` folder (start at its `README.md`); the pre-production prototype is archived at `../Archive/prototype-preproduction-slice/`.

**Play it:** https://www.peredocm.com/ishetar-game/

**The engine's architecture and the content format (the source of truth): [`docs/architecture.md`](docs/architecture.md).**

## Run it

```bash
npm install
npm run dev     # http://localhost:5174 (also on the LAN, for the phone)
```

- `dev.html` shows the desktop view and the Razr phone side by side.
- `gallery.html` is the art review page, and `audio.html` is the music and sound-effect review page. Both are dev-only.

## Publishing

Every push to `main` goes live at the address above (D-263, D-265): `.github/workflows/deploy.yml` builds the game and publishes `dist/` to GitHub Pages. The gate runs before each commit, locally, so the workflow only builds.

The game installs to a phone's Home Screen (D-269, D-270): `public/manifest.webmanifest`, and the icons in `public/icons/` written by `python3 -I tools/app-icon/make.py` from the title painting.

## URL flags

`?campaign=<id>` · `?scene=title` (default) `| saves | field | battle | cutaway | cutscene` · `&map=<id>&spot=<spot>` · `&encounter=<id>` · `&id=<illustration>` · `&slot=N` (load a save) · `&seed=N` · `&debug=1` (Auto win, dev builds only) · `&ai=1` (the enemy AI's trace overlay) · `&cutaways=0` · `&pad=1` (touch pad on desktop) · `&dpr=N`. Details in architecture.md §6.5.

## Layout

| Path | What |
|---|---|
| `content/ishetar/` | The real game as data: Chapters 1 and 2 (see "Chapter 2" below). Its art pack is `content/ishetar/art/`. |
| `content/slice/` | The engine's test campaign. Its values are frozen. |
| `src/campaign/` | Content types, zod schemas, the compiler, the registry, the loader. |
| `src/rules/` | The pure rules engine. |
| `src/engine/` | Boot, session, saves, story events, the scenes (title, saves, field, battle, cutaway, cutscene). |
| `src/art/`, `src/ui/`, `src/platform/`, `src/hud/`, `src/audio/` | Art toolkit, UI kit, input and scaling, the companion panel, generated music and sound. |
| `qa/` | The verify gate, screenshot baselines, the balance runner. See `qa/README.md`. |
| `scripts/` | `validate-content`, the player-text check, the Combat Guide check, the story-script export and import, `snap-art`. |
| `tools/` | The art tools (Python), one folder per kind of art. Each has a README listing what is approved. |
| `docs/` | `architecture.md`. |

## Checks

```bash
npm run verify          # the gate: typecheck, tests, validate-content, balance, screenshots (about a minute)
npm run verify:quick    # the static part only
npm run verify:head     # the whole gate on a clean copy of HEAD
npm run baselines       # accept the current screenshots as the new baselines
npm run typecheck && npm test && npm run validate-content && npm run check:text
```

`npm run balance` runs the balance runner on its own; `npm run guide:check` is the Combat Guide's staleness check. `node qa/balance/chapter2.mjs` is Chapter 2's pacing and per-fight balance report (a report, not a gate; writes `qa/out/chapter-2-balance.md`). `node qa/play-ch2.mjs` is the headless start-to-finish Chapter 2 playthrough from the kept end-of-Chapter-1 save, and `node qa/check-ch2-music.mjs` checks the Red Vale, village and fight tracks.

## Art tools

Python with PIL, run with `python3 -I <script>` from the tool's own folder. Each tool's `export.py` writes the approved art as data into `content/ishetar/art/`.

| Folder | Makes |
|---|---|
| `tools/art-tiles/` | Terrain tiles, town objects, and Chapter 1's five battle maps |
| `tools/art-map/` | 24×24 map sprites |
| `tools/art-battle/` | 96×96 attack-scene sprites |
| `tools/art-portrait/` | 48×64 dialogue portraits: the user's paintings shrunk straight by `shrink.py` (D-242) |
| `tools/art-title/` | The title screen |
| `tools/art-review/` | The review sheets and `status.json`, the approval record |
| `tools/original-ref/` | Reference shots from the original game |

Review output goes to `.snaps/` (git-ignored and Dropbox-ignored).

## Chapter 2

Chapter 2 (the Red Vale) is playable end to end: the card and Ishetar's new lines, Pinto's wagon and the road, Vegepygmy Village and Sprigg (a guest in the sixth seat), the five fights (the ambush, the three sites, Kareth Varn's release), the release, the village afterward and Sprigg's farewell, ending in Ishetar. A Chapter 1 save carries straight into it. Where each piece lives:

| What | Where |
|---|---|
| Story events and lines | `content/ishetar/events/c2-*.json`, `content/ishetar/dialogue/c2-*.json` |
| Maps, fights, monsters | `content/ishetar/maps/` (`red-vale`, `vegepygmy-village`, `great-pike`), `encounters/` (five fights), `monsters.json` |
| Music | `content/ishetar/audio/music/` (`red-vale`, `vegepygmy-village`, `great-pike-release`; fights 1 to 4 keep `battle`) |
| Dev checkpoints | `content/ishetar/dev-checkpoints.json` (`?debug=1&at=<id>`; `c2-*` ones) |
| What was built, piece by piece | `docs/architecture.md`, section 8.2 (the Chapter 2 notes) |
| Balance | `qa/balance/chapter2.mjs`; `qa/out/chapter-2-balance.md` |

Chapter 3 onward has no story yet (D-201). The content folder still holds maps drawn for later chapters, none of them live. Every ability, monster, encounter and item not in the original game was removed (D-260), except Chapter 2's, which were made with the user.
