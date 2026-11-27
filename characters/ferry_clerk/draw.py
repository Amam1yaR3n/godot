"""Ferry ticket clerk with a mist-blue bomber and low bun; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#585e65",
    "c": "#92a8b8",
    "b": "#adb7bb",
    "v": "#7b868f",
    "a": "#e1d2bb",
    "d": "#9e9081",
    "H": "#423937",
    "h": "#534a49",
    "l": "#806e62",
    "J": "#796154",
    "s": "#e3b89b",
    "t": "#c3987d",
    "e": "#3b302c",
}
front = silhouette([(5,0), (9,2), (10,4), (10,17), (9,20), (7,21)])
side = silhouette([(3,0), (5,2), (6,4), (6,17), (5,20), (4,21)])
MARKS = {
    "front": [("b",[(-9,4), (-5,1), (3,1), (-5,4), (-9,6)]), ("a",[(-2,1), (2,1), (1,16), (-1,16)]), ("v",[(-10,17), (10,17), (10,21), (-10,21)]), ("v",[(-4,1), (-4,4), (-2,5), (-1,6)]), ("v",[(4,1), (4,4), (2,5), (1,6)])],
    "back": [("b",[(-9,4), (-5,1), (3,1), (-5,4), (-9,6)]), ("v",[(-5,1), (5,1), (3,3), (-3,3)]), ("v",[(-10,17), (10,17), (10,21), (-10,21)])],
    "side": [("b",[(-5,4), (-3,1), (1,1), (-2,4)]), ("a",[(5,3), (6,3), (6,16), (5,16)]), ("v",[(-6,17), (6,17), (6,21), (-6,21)])],
}
CROWNS = {
    "front": [(4,8), (4,5), (6,2), (9,1), (13,1), (15,3), (16,6), (16,8)],
    "back": [(4,8), (4,5), (6,2), (9,1), (13,1), (15,3), (16,6), (16,8)],
    "side": [(4,8), (4,5), (6,2), (9,1), (13,1), (15,3), (16,6), (16,8)],
}
HAIRLINES = {
    "front": [(16,10), (14,8), (12,6), (10,4), (8,6), (6,8), (4,10)],
    "back": [(16,10), (14,12), (11,13), (8,13), (6,12), (4,10)],
    "side": [(15,6), (14,5), (13,7), (11,8), (10,9), (10,11), (8,12), (5,12), (4,10)],
}
LOCKS = {
    "front": [],
    "back": [("over","H","h",[(11,12), (13,10), (15,10), (17,12), (16,14), (14,16), (12,15)])],
    "side": [("behind","H","h",[(4,10), (7,10), (8,12), (7,15), (5,16), (3,15), (2,13)])],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "oval"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,34,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
