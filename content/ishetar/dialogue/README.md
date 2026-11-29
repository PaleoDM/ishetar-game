# Chapter 1 dialogue: which file covers which beat

*Rebuilt in Q-26a to `planning/story/chapter-1-build-spec.md` (D-173 to D-188). Every line is the user's locked text. Chapter 1 has two halves: 1A (the South Gate, the Hunting Paths, Quetzi's Shrine) and 1B (the Hellhound Den, the Old Maple Tree, the end-of-chapter town).*

Every dialogue is one `{ "id", "lines" }` object, used through a `say` action. Speakers are NPC or hero ids; `label` names a one-off speaker (Wilderness). Lines without a speaker are narration. The front door and the pre-gate town keep their keyed lines (`@id`) in `../text.json`.

| File | Dialogue ids | Beat |
|---|---|---|
| `../illustrations.json` | `c1-opening` | The opening monologue. |
| `c1-start.json` | `c1-start-*` | The town before the gate (keyed lines), Hrothgar's and Sombra's openers. |
| `c1-gate.json` | `c1-gate-alarm`, `c1-gate-intro`, `c1-gate-win`, `c1-gate-meris` | The alarm shouts, the narrator before the gate battle, the win line, Meris's thanks. |
| `c1-town-gate.json` | `c1-gate-*` (Rowena, Meris, guards, Azzana, Gertrude, the children, Sombra, the four heroes) | Ishetar after the gate (1A): the original's `IshetarScene2` lines. |
| `c1-paths.json` | `c1-ogres-intro`, `c1-ogres-win` | The Hunting Paths. |
| `c1-shrine.json` | `c1-shrine-intro`, `c1-shrine-win`, `c1-shrine-cleared` | Quetzi's Shrine (Vessan); the end of 1A. |
| `c1-town-end.json` | `c1-quetzi-*` | 1B opens: Rowena, the four heroes, Sombra opening the den (`IshetarScene3`, the Quetzi lines). |
| | `c1-end-*` | The end of the chapter: Rowena, guards, Azzana, Gertrude, the children, Pelor's shrine. |
| `c1-den.json` | `c1-den-sealed`, `c1-den-enter`, `c1-den-intro`, `c1-den-win`, `c1-den-cleared` | The Hellhound Den. |
| `c1-maple.json` | `c1-maple-quiet`, `c1-maple-ritual`, `c1-maple-win` | The Old Maple Tree: the sealed description, the ritual, Quetzi wakes. |
| `c1-world.json` | `c1-world-ishetar`, `c1-world-paths`, `c1-world-paths-cleared`, `c1-world-shrine`, `c1-world-redvale` | The world map's arrival descriptions (the original's `travel.json` lines) and the cleared line. |
| `shrine-vespa.json` | `vespa-gatekeeper`, `shrine-vespa-greet`, `shrine-vespa-rest-done` | Keeper Vespa's one Gatekeeper line (in Ishetar from the start, D-189), and the shrine's rest lines from Chapter 2 on. |

Cut from Chapter 1 (in git history): Kivan and the gate scene, Dirty Gerty's plea, the ogre toll, the offering markers and Quetzi's boon, the Thornsong fae, the heart harvest, the elk phase, the captives, the rune of resolve, the five-step surgery, Rowena's meat-cart briefing and the harbor picture.
