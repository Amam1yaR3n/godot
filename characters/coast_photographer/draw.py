"""Rust windbreaker with a chest panel and flick of sandy hair; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#644d42",
    "c": "#b77855",
    "b": "#c89574",
    "v": "#94654c",
    "a": "#755344",
    "d": "#62483e",
    "H": "#6d5845",
    "h": "#bd996b",
    "l": "#c9a479",
    "J": "#7a6455",
    "s": "#e8c39e",
    "t": "#c69f7f",
    "e": "#3b302c",
}
front = silhouette([(4,0), (7,3), (8,8), (9,15), (8,21), (5,25)])
side = silhouette([(2,0), (4,3), (5,8), (6,15), (5,21), (3,25)])
MARKS = {
    "front": [("a",[(-8,3), (8,3), (9,8), (5,8), (4,9), (-5,9), (-6,8), (-9,8)]), ("v",[(7,10), (9,12), (8,21), (5,25), (3,25), (6,19)]), ("d",[(0,3), (0,23)]), ("v",[(-6,23), (6,23), (5,25), (-5,25)])],
    "back": [("a",[(-8,3), (8,3), (9,8), (5,8), (4,9), (-5,9), (-6,8), (-9,8)]), ("v",[(-6,23), (6,23), (5,25), (-5,25)]), ("b",[(-5,2), (-3,0), (4,0), (5,2), (2,3), (-2,3)])],
    "side": [("a",[(-5,3), (5,3), (5,8), (0,9), (-5,8)]), ("v",[(4,10), (6,13), (5,21), (3,25), (1,25), (4,19)]), ("v",[(-4,23), (4,23), (3,25), (-3,25)])],
}
CROWNS = {
    "front": [(2,8), (4,7), (5,4), (7,2), (10,1), (13,1), (15,3), (16,7), (18,8)],
    "back": [(2,8), (4,7), (5,4), (7,2), (10,1), (13,1), (15,3), (16,7), (18,8)],
    "side": [(2,8), (4,7), (5,4), (7,2), (10,1), (13,1), (15,3), (16,7), (18,8)],
}
HAIRLINES = {
    "front": [(16,9), (15,10), (14,8), (12,6), (10,8), (8,8), (7,7), (5,9), (3,9)],
    "back": [(16,10), (14,12), (12,12), (11,14), (9,12), (7,13), (5,11), (3,10)],
    "side": [(16,7), (14,6), (13,8), (11,8), (10,10), (9,10), (9,12), (6,12), (5,10), (2,10), (1,8)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "long"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,37,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
