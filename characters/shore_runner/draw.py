"""Compact seaside runner with faded sides and ochre athletic shirt; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#6f5c41",
    "c": "#d5a352",
    "b": "#deb471",
    "v": "#a8834a",
    "a": "#674e40",
    "d": "#5a463c",
    "H": "#483831",
    "h": "#61483a",
    "l": "#896c57",
    "J": "#674c3e",
    "s": "#a97554",
    "t": "#9d6c4f",
    "e": "#3b302c",
}
front = silhouette([(6,0), (10,2), (12,4), (12,7), (10,14), (8,17), (7,18)])
side = silhouette([(3,0), (5,2), (7,4), (7,7), (6,14), (5,18)])
MARKS = {
    "front": [("a",[(-12,3), (-6,0), (-3,0), (-4,2), (-8,5), (-12,7)]), ("a",[(12,3), (6,0), (3,0), (4,2), (8,5), (12,7)]), ("v",[(-9,16), (9,16), (8,18), (-8,18)])],
    "back": [("a",[(-12,3), (-6,0), (-3,0), (-4,2), (-8,5), (-12,7)]), ("a",[(12,3), (6,0), (3,0), (4,2), (8,5), (12,7)]), ("v",[(-9,16), (9,16), (8,18), (-8,18)])],
    "side": [("a",[(-6,3), (-3,0), (4,1), (6,3), (2,5), (-6,7)]), ("v",[(-5,16), (5,16), (5,18), (-5,18)])],
}
CROWNS = {
    "front": [(5,7), (5,4), (6,4), (6,2), (8,2), (9,0), (11,1), (13,0), (14,2), (15,2), (15,4), (16,5), (15,7)],
    "back": [(5,7), (5,4), (6,4), (6,2), (8,2), (9,0), (11,1), (13,0), (14,2), (15,2), (15,4), (16,5), (15,7)],
    "side": [(5,7), (5,4), (6,4), (6,2), (8,2), (9,0), (11,1), (13,0), (14,2), (15,2), (15,4), (16,5), (15,7)],
}
HAIRLINES = {
    "front": [(14,6), (13,7), (11,6), (9,7), (7,6), (6,7)],
    "back": [(14,7), (13,8), (11,8), (9,9), (7,8), (6,7)],
    "side": [(14,6), (13,7), (12,6), (11,8), (9,8), (7,9), (6,8)],
}
LOCKS = {
    "front": [],
    "back": [("under","J","t",[(4,6), (15,6), (16,9), (15,12), (13,13), (7,13), (5,11)])],
    "side": [("under","J","t",[(5,6), (12,6), (12,8), (10,9), (10,11), (8,12), (6,11)])],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "square"],CROWNS[view],HAIRLINES[view],[(7,4), (8,3), (9,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,31,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
