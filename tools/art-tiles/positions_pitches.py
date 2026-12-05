"""The PM's pitches for positions.py (D-392): the same roster, new starting squares, each enemy tagged with its wave.

Chapter 2's five are locked and live (D-392, `3d8d137`); the encounter files are the source now, and these stay as the record of each sheet.
A new fight's pitch goes here as another entry."""


def E(monster, x, y, wave):
    return {"monster": monster, "x": x, "y": y, "wave": wave}


S, A, Z, R = "skeleton-soldier", "skeleton-archer", "zombie", "restless-spirit"
M, W = "mocking-reflection", "wraith"
G, H, L = "ghoul", "ghast", "burning-lieutenant"
SH, T = "shieldbearer", "torchbearer"
ER, HH, I, SD = "erinyes", "ch2-hellhound", "ch2-imp", "ch2-spined-devil"

PITCH = {
    "great-pike-ambush": {
        "title": "three waves up the path (LOCKED)",
        "waves": {1: "the flanks", 2: "the near bank", 3: "holding both fords"},
        "enemies": [
            # wave 1: out on both flanks, beyond reach of the party's first turn (the user: "we dont want enemies hitting players before theyve even moved")
            E(S, 2, 11, 1), E(Z, 3, 12, 1),
            E(S, 18, 12, 1), E(A, 19, 11, 1),
            # wave 2: a square further back, on the near bank of the bog; the spirit hovers over the bog
            E(S, 7, 7, 2), E(A, 5, 6, 2),
            E(S, 12, 7, 2), E(Z, 13, 8, 2), E(R, 14, 6, 2),
            # wave 3: across the bog, holding the path ford's north end and the east ford, archers in scrub behind
            E(Z, 9, 4, 3), E(S, 11, 4, 3), E(A, 8, 3, 3), E(A, 15, 2, 3),
            E(S, 18, 5, 3), E(R, 13, 1, 3),
        ],
    },
    "helm-faced-pool": {
        "title": "up the two lanes, reflections rising from the pools (LOCKED)",
        "waves": {1: "the lanes' mouths", 2: "mid-lanes", 3: "the north pools"},
        "enemies": [
            # wave 1: where the west and east lanes open, a reflection rising from the west pool
            E(S, 6, 11, 1), E(M, 3, 12, 1),
            E(S, 15, 11, 1), E(A, 16, 12, 1),
            # wave 2: halfway up each lane, a wraith in each, a reflection over the central pool
            E(W, 6, 8, 2), E(A, 7, 6, 2),
            E(W, 16, 8, 2), E(M, 13, 7, 2),
            # wave 3: around the north pools, reflections over the water, an archer on the far bank
            E(M, 5, 4, 3), E(S, 8, 4, 3),
            E(M, 11, 4, 3), E(S, 16, 4, 3), E(A, 18, 2, 3),
        ],
    },
    "braided-spear": {
        "title": "the dead rally to the banner (LOCKED)",
        "waves": {1: "the vanguard, both flanks", 2: "behind the banner", 3: "the rear guard"},
        "enemies": [
            # wave 1: a pair on each flank, the nearest enemies, out of first-turn reach
            E(S, 3, 14, 1), E(G, 2, 13, 1),
            E(G, 15, 15, 1), E(A, 16, 14, 1),
            # wave 2: rallied behind the banner: the lieutenant, a ghast and a soldier either side, a ghoul to the west, an archer to the north-east
            E(L, 10, 7, 2), E(H, 9, 8, 2), E(S, 11, 8, 2), E(G, 6, 8, 2), E(A, 13, 6, 2),
            # wave 3: the rear guard in the north-west, an archer in the scrub north of the banner
            E(S, 5, 3, 3), E(H, 6, 4, 3), E(G, 3, 4, 3), E(A, 12, 4, 3),
        ],
    },
    "breached-hollow": {
        "title": "up the path to the farmyard gate (LOCKED)",
        "waves": {1: "the near fields", 2: "the gap in the ridge", 3: "the farmyard gate"},
        "enemies": [
            # wave 1: a pair in each near field, west and east of the path
            E(S, 6, 13, 1), E(T, 5, 12, 1),
            E(S, 15, 13, 1), E(A, 17, 12, 1),
            # wave 2: shieldbearer and soldier holding the path where it passes the rocky ridge; a shieldbearer guarding a torchbearer in the west field; an archer behind the ridge
            E(SH, 12, 8, 2), E(S, 11, 7, 2), E(SH, 8, 9, 2), E(T, 7, 10, 2), E(A, 14, 6, 2),
            # wave 3: the farmyard: a shieldbearer in the gate, an archer in the yard behind it, a soldier and a torchbearer beside it
            E(SH, 11, 4, 3), E(A, 10, 3, 3), E(S, 12, 5, 3), E(T, 13, 3, 3),
        ],
    },
    "great-pike-release": {
        "title": "three packs from the south, the Erinyes last",
        "waves": {1: "up the path", 2: "the west edge", 3: "the Erinyes, south-east corner"},
        "enemies": [
            # every devil still spawns on the edges of the bottom third and charges (D-339); the packs' distances stagger their arrival
            # wave 1: the nearest, at the foot of the path
            E(HH, 9, 19, 1), E(SD, 8, 18, 1), E(SD, 10, 18, 1), E(I, 11, 19, 1),
            # wave 2: the west edge
            E(I, 0, 13, 2), E(SD, 1, 14, 2), E(HH, 0, 15, 2), E(SD, 1, 16, 2),
            # wave 3: the Erinyes and her guard in the south-east corner, the farthest
            E(ER, 18, 18, 3), E(HH, 19, 17, 3), E(I, 17, 19, 3), E(SD, 18, 19, 3), E(SD, 19, 19, 3),
        ],
    },
}
