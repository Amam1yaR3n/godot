"""Coffee clerk with a tucked bob and fitted terracotta shirt; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#614742",
    "c": "#ad6755",
    "b": "#c18974",
    "v": "#8d5a4c",
    "a": "#e7c8a6",
    "d": "#a18a75",
    "H": "#413838",
    "h": "#51494c",
    "l": "#7e6d64",
    "J": "#7a6254",
    "s": "#e6ba9c",
    "t": "#c5997e",
    "e": "#3b302c",
}
front = silhouette([(4,0), (8,2), (8,5), (6,10), (6,12), (9,17), (9,18)])
side = silhouette([(3,0), (5,2), (5,5), (4,10), (4,12), (6,17), (6,18)])
MARKS = {
    "front": [("b",[(-7,4), (-5,1), (-2,1), (-5,4)]), ("a",[(-6,1), (-2,2), (0,4), (-3,6), (-5,4)]), ("a",[(6,1), (2,2), (0,4), (3,6), (5,4)]), ("d",[(0,7), (0,8)]), ("d",[(0,11), (0,12)])],
    "back": [("b",[(-7,4), (-4,1), (3,1), (-3,3)]), ("a",[(-5,1), (5,1), (3,3), (0,2), (-3,3)]), ("v",[(5,10), (6,11), (8,16), (7,16)])],
    "side": [("b",[(-5,4), (-3,1), (2,1), (-2,3)]), ("a",[(-3,1), (3,1), (5,3), (3,5), (1,3)]), ("v",[(3,10), (4,10), (6,17), (5,17)])],
}
CROWNS = {
    "front": [(3,9), (3,6), (5,3), (8,1), (12,1), (15,3), (16,5), (17,9)],
    "back": [(3,9), (3,6), (5,3), (8,1), (12,1), (15,3), (16,5), (17,9)],
    "side": [(3,9), (3,6), (5,3), (8,1), (12,1), (15,3), (16,5), (17,9)],
}
HAIRLINES = {
    "front": [(17,12), (15,12), (15,9), (14,7), (13,5), (11,6), (7,8), (7,14), (4,14), (3,13)],
    "back": [(17,14), (14,14), (12,15), (6,15), (3,14)],
    "side": [(16,8), (14,6), (13,8), (11,9), (10,11), (10,15), (6,15), (4,14), (3,12)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "square"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,32,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,7)


if __name__ == "__main__":
    export(*design())
