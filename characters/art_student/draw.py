"""Painting smock, square patch pocket and flicked bob; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#5a515a",
    "c": "#998299",
    "b": "#b29ca4",
    "v": "#7f6c7a",
    "a": "#816c83",
    "d": "#796777",
    "H": "#5c453b",
    "h": "#946a52",
    "l": "#ac8468",
    "J": "#7a6255",
    "s": "#e8bb9d",
    "t": "#c69a7f",
    "e": "#3b302c",
}
front = silhouette([(4,0), (6,2), (7,6), (9,11), (11,16), (10,19), (8,20)])
side = silhouette([(3,0), (4,2), (4,6), (6,11), (7,16), (6,19), (5,20)])
MARKS = {
    "front": [("b",[(-7,6), (-4,1), (2,1), (-3,3)]), ("v",[(8,9), (10,13), (10,17), (7,19), (0,20), (6,17)]), ("d",[(-5,11), (5,11), (5,16), (3,17), (-4,17), (-5,16)]), ("a",[(-4,12), (4,12), (4,15), (3,16), (-3,16), (-4,15)])],
    "back": [("b",[(-7,6), (-4,1), (2,1), (-3,3)]), ("v",[(8,9), (10,13), (10,17), (7,19), (0,20), (6,17)])],
    "side": [("b",[(-4,6), (-3,1), (2,1), (-2,3)]), ("d",[(4,11), (7,11), (7,16), (4,16)]), ("a",[(5,12), (7,12), (7,15), (5,15)])],
}
CROWNS = {
    "front": [(3,8), (4,5), (5,3), (8,1), (13,1), (16,3), (17,6), (17,8)],
    "back": [(3,8), (4,5), (5,3), (8,1), (13,1), (16,3), (17,6), (17,8)],
    "side": [(3,8), (4,5), (5,3), (8,1), (13,1), (16,3), (17,6), (17,8)],
}
HAIRLINES = {
    "front": [(18,10), (16,10), (15,11), (14,9), (14,6), (13,5), (12,7), (10,7), (9,6), (8,8), (6,8), (6,11), (2,10)],
    "back": [(18,10), (15,11), (14,12), (12,13), (8,13), (5,12), (4,11), (2,11)],
    "side": [(18,9), (16,9), (15,6), (13,6), (12,9), (10,9), (10,12), (9,13), (6,13), (3,11), (1,10)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "oval"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,33,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
