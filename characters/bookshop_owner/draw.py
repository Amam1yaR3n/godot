"""Bookshop proprietor in a blackberry cardigan with a straight bob; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#4d4048",
    "c": "#755267",
    "b": "#997980",
    "v": "#674c58",
    "a": "#e3d2b1",
    "d": "#9f907b",
    "H": "#503e39",
    "h": "#76584f",
    "l": "#987766",
    "J": "#796152",
    "s": "#e5b895",
    "t": "#c49879",
    "e": "#3b302c",
}
front = silhouette([(7,0), (11,2), (12,4), (13,8), (13,16), (12,20), (10,21)])
side = silhouette([(4,0), (6,2), (7,4), (8,8), (8,16), (7,20), (6,21)])
MARKS = {
    "front": [("b",[(-12,6), (-8,2), (-5,1), (-6,4), (-10,7)]), ("d",[(-5,1), (5,1), (4,20), (-4,20)]), ("a",[(-4,1), (4,1), (3,21), (-3,21)]), ("v",[(11,8), (13,8), (13,16), (11,20), (8,21), (10,17)])],
    "back": [("b",[(-12,6), (-8,2), (-5,1), (-6,4), (-10,7)]), ("v",[(11,8), (13,8), (13,16), (11,20), (8,21), (10,17)])],
    "side": [("b",[(-7,5), (-5,2), (-2,1), (-3,4)]), ("a",[(5,3), (8,6), (8,19), (6,21), (5,21)]), ("v",[(-8,17), (-5,20), (4,20), (4,21), (-5,21)])],
}
CROWNS = {
    "front": [(3,10), (3,6), (5,3), (8,1), (13,1), (16,3), (17,6), (17,10)],
    "back": [(3,10), (3,6), (5,3), (8,1), (13,1), (16,3), (17,6), (17,10)],
    "side": [(3,10), (3,6), (5,3), (8,1), (13,1), (16,3), (17,6), (17,10)],
}
HAIRLINES = {
    "front": [(18,13), (14,13), (14,8), (13,6), (12,5), (10,7), (7,7), (6,8), (6,13), (2,13)],
    "back": [(18,13), (17,14), (4,14), (2,13)],
    "side": [(17,8), (15,7), (14,6), (13,7), (11,8), (10,9), (10,13), (3,13), (2,12)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "square"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,34,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
