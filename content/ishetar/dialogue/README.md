# Chapter 1 dialogue: which file covers which beat

*Rebuilt in Q-26a to `planning/story/chapter-1-build-spec.md` (D-173 to D-188). Every line is the user's locked text. Chapter 1 has two halves: 1A (the South Gate, the Hunting Paths, Quetzi's Shrine) and 1B (the Hellhound Den, the Old Maple Tree, the end-of-chapter town).*

Every dialogue is one `{ "id", "lines" }` object, used through a `say` action. Speakers are NPC or hero ids; `label` names a one-off speaker (Wilderness). Lines without a speaker are narration. The front door and the pre-gate town keep their keyed lines (`@id`) in `../text.json`.

| File | Dialogue ids | Beat |
|---|---|---|
| `../illustrations.json` | `c1-opening` | The opening monologue. |
| `c1-start.json` | `c1-start-*` | Ishetar's set 1 (the opening): the people, the four heroes at the well, Hrothgar's and Sombra's openers (keyed lines in `../text.json`). |
| `c1-gate.json` | `c1-gate-alarm`, `c1-gate-intro`, `c1-gate-win`, `c1-gate-meris` | The alarm shouts, the narrator before the gate battle, the win line, Meris's thanks. |
| `c1-town-gate.json` | `c1-gate-*` (Rowena, Meris, guards, Azzana, Gertrude, the children, Hrothgar, Sombra, the four heroes) | Ishetar's set 2 (after the gate): the original's `IshetarScene2` lines. |
| `c1-paths.json` | `c1-ogres-intro`, `c1-ogres-win` | The Hunting Paths battle. |
| `c1-shrine.json` | `c1-shrine-intro`, `c1-shrine-win`, `c1-shrine-cleared` | Quetzi's Shrine (Vessan); the end of 1A. |
| `c1-town-end.json` | `c1-quetzi-*` | Ishetar's set 3 (Quetzi back, kept until the maple is won), D-217. |
| | `c1-end-*` | Ishetar's set 4 (after Chapter 1), a placeholder until the epilogue points at Chapter 2, plus Pelor's shrine flame. |
| `c1-vespa.json` | `c1-vespa-1` to `c1-vespa-4` | Keeper Vespa's four lines, one per set (D-189, note 41); nothing else. |
| `c1-den.json` | `c1-den-sealed`, `c1-den-enter`, `c1-den-intro`, `c1-den-win`, `c1-den-cleared` | The Hellhound Den. |
| `c1-maple.json` | `c1-maple-quiet`, `c1-maple-fire`, `c1-maple-ritual`, `c1-maple-roll`, `c1-maple-win` | The Old Maple Tree: the quiet lines (1A and after the chapter), Thump's line before the den (D-217), the ritual, Quetzi wakes. |
| `c1-world.json` | `c1-world-ishetar`, `c1-world-paths`, `c1-world-shrine`, `c1-world-redvale` | The world map's arrival descriptions (the original's `travel.json` lines). |

Cut from Chapter 1 (in git history): Kivan and the gate scene, Dirty Gerty's plea, the ogre toll, the offering markers and Quetzi's boon, the Thornsong fae, the heart harvest, the elk phase, the captives, the rune of resolve, the five-step surgery, Rowena's meat-cart briefing and the harbor picture.
