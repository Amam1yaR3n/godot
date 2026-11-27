"""Record shop clerk, tall column silhouette with asymmetric fringe; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#524953",
    "c": "#826d84",
    "b": "#a28d95",
    "v": "#705e6c",
    "a": "#ded3bd",
    "d": "#9c9082",
    "H": "#403537",
    "h": "#4d424a",
    "l": "#7c6862",
    "J": "#786154",
    "s": "#e2b79a",
    "t": "#c2977d",
    "e": "#3b302c",
}
front = silhouette([(4,0), (6,2), (7,4), (7,25), (7,27), (6,28)])
side = silhouette([(2,0), (4,2), (4,26), (4,28)])
MARKS = {
    "front": [("b",[(-6,4), (-4,1), (-2,1), (-5,4), (-5,24), (-6,24)]), ("a",[(-4,1), (4,1), (2,3), (-2,3)]), ("v",[(5,4), (7,4), (7,28), (5,28)])],
    "back": [("b",[(-6,4), (-4,1), (2,1), (-5,4), (-5,24), (-6,24)]), ("a",[(-3,1), (3,1), (2,2), (-2,2)]), ("v",[(5,4), (7,4), (7,28), (5,28)])],
    "side": [("b",[(-4,3), (-2,1), (2,1), (-2,3), (-2,23), (-3,23)]), ("a",[(0,1), (3,1), (4,2), (3,3)]), ("v",[(3,4), (4,4), (4,28), (3,28)])],
}
CROWNS = {
    "front": [(2,9), (2,6), (4,3), (7,1), (11,0), (14,2), (15,3), (17,4), (17,7), (16,9)],
    "back": [(2,9), (2,6), (4,3), (7,1), (11,0), (14,2), (15,3), (17,4), (17,7), (16,9)],
    "side": [(2,9), (2,6), (4,3), (7,1), (11,0), (14,2), (15,3), (17,4), (17,7), (16,9)],
}
HAIRLINES = {
    "front": [(15,11), (14,8), (14,5), (12,6), (9,8), (8,8), (6,10), (4,11), (3,10)],
    "back": [(16,10), (14,12), (11,14), (9,13), (6,12), (4,11)],
    "side": [(15,8), (14,6), (13,7), (11,8), (9,9), (9,11), (7,11), (7,13), (5,12), (3,10)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "long"],CROWNS[view],HAIRLINES[view],[(4,6), (6,3), (10,2)],LOCKS[view]) for view in CROWNS}
    return (__file__,40,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
