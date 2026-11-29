# Ishetar

An SNES-style tactical RPG built from the Ishetar campaign, and the engine for future Astoria campaigns.

- Plan and status: `../planning/PLAN.md`
- Decisions: `../planning/DECISIONS.md`
- **Architecture and the content format (the source of truth): [`docs/architecture.md`](docs/architecture.md)**
- Prototype-to-engine module map and porter notes: [`docs/PORTING.md`](docs/PORTING.md)

The pre-production slice that proved the approach lives in `../prototype/`. Its proven modules were promoted here (D-063); the scenes were rebuilt on the engine's scene and story-event framework.

## Run it

```bash
npm install
npm run dev               # http://localhost:5174 (also on the LAN, for the phone)
npm run typecheck
npm test                  # rules, campaign compiler, story runner, saves, art toolkit and pack
npm run validate-content  # every campaign folder against the schemas and its references
```

`dev.html` shows the desktop view and the Razr side by side.

## URL shortcuts

`?campaign=<id>` · `?scene=field` (default) `| battle | cutaway | cutscene` · `&map=<id>&spot=<spot>` · `&encounter=<id>` · `&id=<illustration>` · `&slot=N` (load a save) · `&seed=N` · `&debug=1` (Auto win, dev build) · `&ai=1` (the AI trace overlay) · `&cutaways=0` · `&pad=1` · `&dpr=N`. Details in architecture.md §6.5.

## Layout

| Path | What |
|---|---|
| `content/<campaign>/` | A campaign as data. `slice` is the test campaign (the pre-production slice); `ishetar` is the real game (a stub until Chapter 1). |
| `src/campaign/` | Content types, zod schemas, the compiler, the registry, the loader. |
| `src/rules/` | The pure rules engine. |
| `src/engine/` | Boot, session, saves, story events, the scenes (field, battle, cutaway, cutscene). |
| `src/art/`, `src/ui/`, `src/platform/`, `src/hud/` | Art toolkit, UI kit, input and scaling, the companion panel. |
