"""Miss Tibbets's shipped 48x64 portrait: version D, the style-A reskin on SF2's Mitula (miss_tibbets_d.py).

    python3 -I miss_tibbets.py           # writes out/miss-tibbets-portrait.png (neutral, talking, eyes closed)
    python3 -I miss_tibbets.py neutral   # ruled ASCII of one expression
    python3 -I present.py miss_tibbets   # the review sheet of the shipped portrait

The user approved D for now ("definitely best so far"). This module names the shipped version and writes it
under her own key; the drawing lives in miss_tibbets_d.py. A (miss_tibbets_a.py) and C (miss_tibbets_c.py)
are kept as records. To ship another version, point the import below at it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
from miss_tibbets_d import *  # noqa: E402,F401,F403  (the shipped version)

KEY = "miss-tibbets"
SHIPPED = "d"
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
