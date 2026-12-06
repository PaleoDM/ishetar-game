# Kept saves (D-268)

A real save file from each published point of the live game. `src/engine/chapterSeam.test.ts` loads every `*.json` here on each `npm test` (so on each `npm run verify`), and checks that it loads with no repairs, in the same place with the same party and story flags.

A save that stops leading anywhere sensible fails the gate until an upgrade rule is written (`MIGRATIONS` in `src/engine/save.ts`, or a story event in the content).

**Adding one at a new published point:** play (or use a dev checkpoint) to the point, export the slot's `.json` from Miss Tibbets's Export menu, and drop it here named `v<format>-<date>-<what>.json`. Never edit a kept file, and never re-save one with a newer engine: the point of it is the older format.

The three `v5-2026-12-03-*` files were made from the published game's session shape (save format 5) with the dev checkpoints `start`, `battle-maple` and `town-end` (the end of Chapter 1, in Ishetar after the maple), the party led by Azrael.

`v6-2026-12-04-sprigg-in-party.json` is a format 6 save with Sprigg in the guest seat, wearing a Wardstone: the end of Chapter 1 kept save above, with the `guestJoin` event's result (`guest_sprigg_joined`) and a piece of gear put on him, built once with `buildSaveFile`. It stands for a save made while he is in the party; it must load with no repairs.

`v6-2026-12-06-end-of-chapter-2.json` and `v6-2026-12-06-village-before-fast-travel.json` are format 6 saves from the live Chapter 2 build (the dev checkpoints `c2-sprigg-gone` and `c2-village-released`, level 5, built once with `buildSaveFile`): Ishetar after Sprigg has gone, and the village with Sprigg still in the party. Each plays the "CHAPTER 3 / Level Cap: 6" card once when it loads and lands in Ishetar (D-409); the second sends Sprigg home first. The format stays 6 for Chapter 3 (no session field was added: the chapter, the guest seat and the flags were already in it), so the upgrade rule is the `load` event in `content/ishetar/events/c3-01-chapter-seam.json`.
