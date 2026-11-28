"""The hounds' shared body (the death dog and the hellhound, as their map sprites share one walking body): a
quadruped facing right, built from shaded volumes in mkit. Each hound passes its own fur ramp, proportions, legs,
heads and extras. Not a monster on its own.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell, chain  # noqa: E402


def leg(pts, radii, ramp, claw, bias=0.0):
    """A leg through its joints, the paw at the last joint with three claws pointing forward (claw: lit, mid, dark)."""
    p = B.new()
    K.shade(p, chain(pts, radii), ramp, R=3, bias=bias)
    px, py = pts[-1]
    K.shade(p, ell(px + 1, py, radii[-1] + 2, radii[-1] + 0.5), ramp, R=2, bias=bias)
    c = B.new()
    for dx in (1, 3, 5):
        K.lit_spike(c, (px + dx - 1, py), (px + dx + 1, py + 2), 0.9, *claw)
    B.layer(p, c)
    K.ink(p, [(px, py - 1), (px, py + 1)])           # the toes' parting
    K.ink(p, [(px + 2, py - 1), (px + 2, py + 1)])
    return p


def torso(chest, waist, haunch, ramp, R=5):
    """chest, waist, haunch: (cx, cy, rx, ry). The haunch and chest lit on their crests, the waist tucked between."""
    p = B.new()
    K.lumps(p, [(ell(*waist), {"bias": -0.05}), (ell(*haunch), {"bias": 0.05}), (ell(*chest), {"bias": 0.05})],
            ramp, span=0.5, R=R)
    return p


def neck(a, b, ra, rb, ramp, bias=0.0):
    p = B.new()
    K.shade(p, K.capsule(a, b, ra, rb), ramp, R=4, bias=bias)
    return p


def tufts(p, path, ramp_lit, ramp_dark, every=3, length=3, seed=0):
    """Ragged fur standing off a back: short jagged spikes along a path, pointing up and back."""
    pts = []
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        pts += B.line_pts(ax, ay, bx, by)
    for i, (x, y) in enumerate(pts[::every]):
        ln = length + K.h(x, y, seed) % 3
        K.lit_spike(p, (x, y + 1), (x - ln // 2, y - ln), 1.4, ramp_lit, ramp_lit, ramp_dark)
    return p


def scale_pose(P, s, ox=48, oy=91):
    """Shrink a pose toward the feet line's centre: points, volumes (cx, cy, rx, ry), the neck (a, b, ra, rb), the
    shadow (cx, w) and the flame length scale by s; a head (hx, hy, gape) moves but keeps its own size, so the heads
    stay large on the smaller body, as SF2's beasts' do."""
    pt = lambda q: (ox + (q[0] - ox) * s, oy + (q[1] - oy) * s)
    ipt = lambda q: tuple(int(round(v)) for v in pt(q))
    out = {}
    for k, v in P.items():
        if k in ("chest", "waist", "haunch"):
            out[k] = pt(v[:2]) + (v[2] * s, v[3] * s)
        elif k == "neck":
            out[k] = (pt(v[0]), pt(v[1]), v[2] * s, v[3] * s)
        elif k == "shadow":
            out[k] = (int(round(ox + (v[0] - ox) * s)), int(round(v[1] * s)))
        elif k == "flame":
            out[k] = int(round(v * s))
        elif k.endswith("head"):
            out[k] = ipt(v[:2]) + tuple(v[2:])
        elif k == "extra":
            out[k] = v
        elif isinstance(v, list):
            out[k] = [ipt(q) for q in v]
            if k.endswith(("_hind", "_fore")):        # the paws stay on the ground
                out[k][-1] = (out[k][-1][0], 88)
        else:
            out[k] = v
    return out
