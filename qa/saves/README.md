# Kept saves (D-268)

A real save file from each published point of the live game. `src/engine/chapterSeam.test.ts` loads every `*.json` here on each `npm test` (so on each `npm run verify`), and checks that it loads with no repairs, in the same place with the same party and story flags.

A save that stops leading anywhere sensible fails the gate until an upgrade rule is written (`MIGRATIONS` in `src/engine/save.ts`, or a story event in the content).

**Adding one at a new published point:** play (or use a dev checkpoint) to the point, export the slot's `.json` from Miss Tibbets's Export menu, and drop it here named `v<format>-<date>-<what>.json`. Never edit a kept file, and never re-save one with a newer engine: the point of it is the older format.

The three `v5-2026-12-03-*` files were made from the published game's session shape (save format 5) with the dev checkpoints `start`, `battle-maple` and `town-end` (the end of Chapter 1, in Ishetar after the maple), the party led by Azrael.

`v6-2026-12-04-sprigg-in-party.json` is a format 6 save with Sprigg in the guest seat, wearing a Wardstone: the end of Chapter 1 kept save above, with the `guestJoin` event's result (`guest_sprigg_joined`) and a piece of gear put on him, built once with `buildSaveFile`. It stands for a save made while he is in the party; it must load with no repairs.
