# Chapter 1 dialogue: which file covers which beat

*Q-16a. Written to D-093: 1-3 lines per speaker, short scenes, fresh words (no recap quotes), dark beats played straight. Story beats are exactly the storyboard's (Arc 1, §4.5; `planning/story/chapters.md` Ch1). The event wiring (Q-16b) should follow this index.*

Every dialogue is one `{ "id", "lines" }` object, used through a `say` action (`"dialogue": "<id>"`). Speakers are NPC ids (`npcs.json`) or hero ids; `label` names a one-off speaker with no NPC (Old Man, Baker, Young Man, Gate Warden). Lines without a speaker are narration. An art id on an NPC (`art`) points at art that is not drawn yet (a warning while the campaign is "building").

| File | Dialogue ids | Beat |
|---|---|---|
| `../illustrations.json` | `c1-opening` | **I1**, the opening monologue (narration in the box over the sea-star monument). `c1-rowena-harbor` is **I2**, the Arcs 1 to 2 bridge: play it after the briefing. Both name art ids that are not drawn yet. |
| `c1-vignettes.json` | `c1-vig-vicas`, `c1-vig-azrael`, `c1-vig-rooker`, `c1-vig-lyra`, `c1-vig-thump` | The five hero vignettes, one walk-up scene each (Vicas's clinic, Azrael dropping by it, Rooker and Sombra at the library, Lyra's tea cart, Thump's leaves). |
| `c1-gate.json` | `c1-gate-alarm` (before **B1**), `c1-gate-after` (after B1), `c1-gerty-meris` (Meris's plea at Dirty Gerty's), `c1-gerty-arrive` (Hrothgar and Meris speak first, so nobody stands silent), `c1-gerty-agree` (the party sets out), `c1-meris-wait` and `c1-meris-after` (what Meris says on later visits, before and after the Oracle's Shrine) | The South Gate and the plea. |
| `c1-paths.json` | `c1-paths-start`, `c1-ogre-toll` (the toll's challenge, before **O1**), `c1-ogre-pay` / `c1-ogre-refuse` / `c1-ogre-back` (the three answers to its question), `c1-ogre-after` (after O1, optional) | The hunting paths. |
| `c1-den.json` | `c1-den-before` (entering, before **B2**), `c1-den-fae` (the Thornsong parley after B2), `c1-den-harvest` (Thump's harvest) | The Hellhound Den. |
| `c1-offering.json` | `c1-offering-flower` (Thump's flower), `c1-offering-quetzi` (Quetzi speaks through the marker), `c1-offering-boon` (Lyra receives Quetzi's boon), `c1-marker-rest` (resting at any roadside marker later) | The offering marker. |
| `c1-shrine.json` | `c1-shrine-arrival` (Vessan, Rooker keeps it talking, the cut ropes; ends on Azrael's strike, which opens **B3**), `c1-vessan-phase2` (the elk and sparks, the phase change), `c1-vessan-defeat` (the rune R1 reward glimmers), `c1-shrine-after` (the Caldrows freed) | The Oracle's Shrine. |
| `c1-quetzi.json` | `c1-quetzi-explains`, `c1-mickell-trees` (Mickell's "the trees told me" moment, in fresh words), `c1-surgery-plan` (Sombra lists what the ritual needs) | After B3, before the surgery. |
| `c1-surgery.json` | `c1-surgery-start`, then `c1-surgery-1` Vicas (arcane), `-2` Thump (primal), `-3` Lyra (divine, with tea), `-4` Vicas (the surgeon's sight), `-5` Azrael (the soul-blade), then `c1-surgery-done` | The five-step soul surgery. Rooker takes no step and watches. Each step is one short scene; the event can show the hero's roll as flavor between them. `c1-surgery-done` is where Sombra's relearner opens. |
| `c1-rowena.json` | `c1-rowena-briefing` | Rowena's briefing (war, no ships, the meat cart for the Red Vale). |
| `c1-services.json` | `c1-vespa-greet`, `c1-vespa-rest-done` (the shrine at the lighthouse temple; the Yes/No question is inline in the event); `c1-hrothgar-pre` (before B1: he stands in Gerty's from the start and sends the party away), `c1-hrothgar-intro` (first visit after B1), `c1-hrothgar-greet` (later); `c1-sombra-intro` (first visit after the surgery), `c1-sombra-greet` (later) | The service NPCs. For each NPC's talk event: `say` the intro or greet, then the `service` action (`rest`, `blacksmith`, `relearner`). The menus themselves speak as the NPC in the one text box (Q-6); only these opening lines are content. |
| `c1-townfolk.json` | `c1-mickell-talk`, `c1-quetzi-talk`, `c1-rowena-talk` | What Mickell, Quetzi (resting by the maple) and Lady Rowena say when spoken to after the surgery (added from the browser playthrough: they stood in town and said nothing). |

## Notes for the wiring

- **Speakers in `npcs.json`:** meris, talene, kivan, ellie, gertrude, sombra, hrothgar, vespa, minor-key, major-chord, vessan, quetzi, dalrick, bran, jora, mickell, rowena, ogre. Sombra has `relearner`, Hrothgar `blacksmith`, Vespa `rest` and `save`.
- **Ellie** speaks one silent line ("...") in the plea, for the portrait; drop it if a silent line reads badly.
- **Voices:** Vicas is dry and practical; Azrael earnest and quick to act; Lyra calm and few-worded; Thump cheerful and bound to the plants; Rooker sardonic; Sombra precise; Hrothgar gruff and fair; Quetzi formal and tired; Vessan patient and wrong.
