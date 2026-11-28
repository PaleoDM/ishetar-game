"""Azrael's Wings of Dawn set (from level 6) as its own module, for measure.py and present.py: the
body is azrael.py's, untouched; the wings are posed after Shining Force II's Luke (and Peter).

    python3 -I measure.py azrael_winged
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import azrael as Z  # noqa: E402

PAL = Z.PAL
frames = Z.frames_winged
# the wings' pose reference; the body's base is Bowie (azrael.BASE_FRAMES)
BASE_FRAMES = {"idle": ("luke", 0), "attack": ("luke", 1)}
BASE_AT = {"idle": (8, 10), "attack": (1, 23)}
