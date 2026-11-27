"""Bus driver's cropped sand jacket over a russet polo; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#665a4f",
    "c": "#bc9e79",
    "b": "#ccb08d",
    "v": "#977f64",
    "a": "#96584d",
    "d": "#744b43",
    "H": "#413532",
    "h": "#51403c",
    "l": "#7e6759",
    "J": "#654c3f",
    "s": "#a27358",
    "t": "#996b52",
    "e": "#3b302c",
}
front = silhouette([(8,0), (12,2), (13,4), (13,15), (12,18), (12,19)])
side = silhouette([(4,0), (6,2), (8,4), (8,16), (7,19)])
MARKS = {
    "front": [("a",[(-5,1), (5,1), (3,6), (2,19), (-2,19), (-3,6)]), ("b",[(-9,2), (-5,1), (-2,5), (-5,4), (-8,5)]), ("b",[(9,2), (5,1), (2,5), (5,4), (8,5)]), ("v",[(-13,17), (-3,17), (-3,19), (-13,19)]), ("v",[(3,17), (13,17), (13,19), (3,19)]), ("v",[(-10,13), (-5,13)]), ("v",[(5,13), (10,13)])],
    "back": [("b",[(-10,2), (-6,0), (7,0), (11,3), (6,4), (-7,4)]), ("v",[(-13,17), (13,17), (13,19), (-13,19)])],
    "side": [("b",[(-6,3), (-3,0), (4,1), (6,3), (4,4), (1,3)]), ("a",[(6,3), (8,5), (8,19), (6,19)]), ("v",[(-7,17), (6,17), (6,19), (-7,19)])],
}
CROWNS = {
    "front": [(4,8), (4,5), (5,3), (7,2), (14,2), (16,4), (16,8)],
    "back": [(4,8), (4,5), (5,3), (7,2), (14,2), (16,4), (16,8)],
    "side": [(4,8), (4,5), (5,3), (7,2), (14,2), (16,4), (16,8)],
}
HAIRLINES = {
    "front": [(15,9), (14,7), (14,6), (8,6), (7,7), (6,7), (5,9)],
    "back": [(16,10), (15,12), (7,12), (5,11), (4,10)],
    "side": [(15,7), (14,6), (12,6), (12,7), (10,7), (10,10), (8,10), (8,12), (6,11)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "broad"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,32,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,9)


if __name__ == "__main__":
    export(*design())
