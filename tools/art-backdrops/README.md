# Attack-scene backdrops

The Red Vale's attack-scene backdrops, first drafts (the art conveyor's item 5; approved by default, D-379). There's one for each Chapter 2 battle map, so the attack scenes stand where the map's fight is. Each is 256×112, with the 48 px ground strip under it (style guide: banded sky, ridged hills, the fighters' ground).

- `python3 -I redvale_backdrops.py [id]` writes the review sheet to `.snaps/art/backdrops/`. It shows each backdrop over its ground strip at 2x, with Lyra and the zombie standing on it, and again at 1x.
- `python3 -I export.py [id ...]` writes `content/ishetar/art/sprites/<id>-backdrop.json`. Each file holds the palette and two frames of keyed rows: `backdrop` (112 rows) and `ground` (48 rows). They're exported, not wired: `backdrops.ts` paints its own, so the build wires these in.

**The method** is Chapter 1's own backdrop's (`backdrops.ts`, `cliff()`):
- Flat colour bands with a short ordered-dither seam, as SNES skies did.
- The big shapes (the crater's wall, its rim, the pines, the channels, the pools) are polygons and polylines whose points are placed by hand.
- The small things (dead trees, scrub, boulders and the rest) are stamps drawn by hand and placed one by one.
- Only the ground's tufts and specks are a seeded scatter, as `cliff()`'s are.
- The colours are the Red Vale tiles' own (`tools/art-tiles/redvale.py`, imported read-only), so each backdrop matches its map. The look follows the user's concept art (read for colour and mood only): tan fluted cliffs, yellow-olive ground, braided rust-red channels, dead trees, pines on the north-east rim. By day, as the tiles are.

| Id | Battle map | What's in it | Colours |
|---|---|---|---|
| `red-vale` | Fight 1, the ambush at Kareth Varn's place | The vale floor, braided channels of the rust bog, dead trees and scrub, the crater's fluted wall with the pines on its rim | 33 |
| `helm-pool` | The Helm-Faced Pool | Still dark pools ringed by boulders in the basin, mist on the water, green brush at the corners, the crater's wall hazed farther off | 33 |
| `hollow` | The Breached Hollow | The crater's cliff close behind, low ridges of boulders, the ruined farmhouse's standing gable with the smaller ruin's stubs and the broken fence, the trail from the breach to its door, torches | 33 |
| `braided-spear` | The Braided Spear | Open olive ground crossed by the two dry rust streaks, the tattered red banner on its pole, a fallen shield and sword, brush at the corners | 36 |
| `great-pike` | Kareth Varn's map, fight 5 | The crater's back wall close behind, the field of broken lances with rags of pennon, dead weeds, the rust's streak | 31 |

The Great Pike backdrop leaves out the pike and Kareth. Whether he hangs there during fight 5 is the story's to say.

Nothing of the story goes in beyond what the battle maps already show.
