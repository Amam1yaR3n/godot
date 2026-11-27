"""Retired teacher, inward-curled white bob and smoke-blue cardigan; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#52575b",
    "c": "#83949d",
    "b": "#a3a9a7",
    "v": "#70787d",
    "a": "#e4cfb2",
    "d": "#a08e7c",
    "H": "#7a726b",
    "h": "#ded9cb",
    "l": "#e0d0bc",
    "J": "#776054",
    "s": "#deb49c",
    "t": "#c0957e",
    "e": "#3b302c",
}
front = silhouette([(4,0), (6,2), (7,4), (7,17), (6,18)])
side = silhouette([(3,0), (4,2), (5,4), (5,17), (4,18)])
MARKS = {
    "front": [("b",[(-7,4), (-4,1), (-1,1), (-4,3)]), ("a",[(-4,1), (4,1), (3,4), (0,8), (-3,4)]), ("v",[(0,8), (0,17)]), ("v",[(-7,17), (7,17)]), ("d",[(1,10), (1,10)]), ("d",[(1,14), (1,14)])],
    "back": [("b",[(-7,4), (-4,1), (-1,1), (-4,3)]), ("a",[(-3,0), (3,0), (3,2), (-3,2)]), ("v",[(-7,17), (7,17)])],
    "side": [("b",[(-4,4), (-2,1), (1,1), (-2,3)]), ("a",[(1,1), (4,1), (5,3), (5,6), (3,4)]), ("v",[(4,6), (4,17)])],
}
CROWNS = {
    "front": [(2,10), (3,6), (4,4), (6,2), (8,1), (13,1), (15,3), (17,6), (18,10)],
    "back": [(2,10), (3,6), (4,4), (6,2), (8,1), (13,1), (15,3), (17,6), (18,10)],
    "side": [(2,10), (3,6), (4,4), (6,2), (8,1), (13,1), (15,3), (17,6), (18,10)],
}
HAIRLINES = {
    "front": [(18,12), (17,14), (14,14), (13,13), (14,12), (14,8), (13,6), (11,5), (9,7), (7,7), (6,8), (6,12), (7,14), (4,14), (2,12)],
    "back": [(18,12), (16,14), (14,15), (8,15), (4,14), (2,12)],
    "side": [(17,8), (15,6), (14,7), (12,8), (11,10), (10,12), (11,14), (9,15), (5,14), (3,12)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "long"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,32,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,7)


if __name__ == "__main__":
    export(*design())
