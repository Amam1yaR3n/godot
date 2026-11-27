"""Stocky market helper in a tomato polo; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#654340",
    "c": "#b95a50",
    "b": "#ca7f70",
    "v": "#955148",
    "a": "#88463f",
    "d": "#6c413b",
    "H": "#443735",
    "h": "#574744",
    "l": "#826c5e",
    "J": "#796153",
    "s": "#e4b799",
    "t": "#c3977c",
    "e": "#3b302c",
}
front = silhouette([(5,0), (8,2), (10,5), (11,11), (10,15), (8,16)])
side = silhouette([(3,0), (5,2), (6,5), (7,12), (6,15), (4,16)])
MARKS = {
    "front": [("b",[(-8,4), (-4,1), (4,1), (-5,4)]), ("a",[(-6,1), (-1,3), (-3,6), (-6,4)]), ("a",[(6,1), (1,3), (3,6), (6,4)]), ("d",[(0,4), (0,7)]), ("a",[(-10,14), (10,14), (10,16), (-10,16)])],
    "back": [("b",[(-8,4), (-4,1), (4,1), (-5,4)]), ("a",[(-6,1), (6,1), (3,3), (-3,3)]), ("a",[(-10,14), (10,14), (10,16), (-10,16)])],
    "side": [("b",[(-5,4), (-2,1), (2,1), (-2,4)]), ("a",[(-3,1), (4,1), (5,4), (1,3)]), ("a",[(-6,14), (6,14), (6,16), (-6,16)])],
}
CROWNS = {
    "front": [(4,8), (4,5), (6,2), (9,1), (13,1), (15,3), (16,6), (16,8)],
    "back": [(4,8), (4,5), (6,2), (9,1), (13,1), (15,3), (16,6), (16,8)],
    "side": [(4,8), (4,5), (6,2), (9,1), (13,1), (15,3), (16,6), (16,8)],
}
HAIRLINES = {
    "front": [(15,9), (14,7), (13,5), (11,6), (9,7), (6,7), (5,10)],
    "back": [(16,10), (14,12), (11,13), (8,12), (5,11)],
    "side": [(15,6), (14,5), (12,7), (10,7), (10,9), (8,9), (8,12), (5,11)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "broad"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,30,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,7)


if __name__ == "__main__":
    export(*design())
