"""Silver crew cut and brick-red swim club jacket; directional shape references in art/."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS

PALETTE = {
    "C": "#624240",
    "c": "#af594e",
    "b": "#c27f6e",
    "v": "#8e5047",
    "a": "#e8d7b8",
    "d": "#a2927f",
    "H": "#746d68",
    "h": "#d0ccc4",
    "l": "#d6c7b7",
    "J": "#705546",
    "s": "#c7906e",
    "t": "#b17e60",
    "e": "#3b302c",
}
front = silhouette([(7,0), (12,2), (14,4), (14,7), (12,14), (10,22), (9,24)])
side = silhouette([(4,0), (6,2), (8,4), (8,7), (7,14), (6,22), (5,24)])
MARKS = {
    "front": [("b",[(-13,6), (-10,2), (-5,1), (-7,4), (-11,8)]), ("a",[(-3,1), (3,1), (1,7), (0,23), (-1,7)]), ("d",[(1,7), (1,23)]), ("v",[(-6,1), (-3,1), (-1,5), (-4,4)]), ("v",[(6,1), (3,1), (1,5), (4,4)]), ("v",[(-10,22), (10,22), (9,24), (-9,24)])],
    "back": [("b",[(-13,6), (-10,2), (-5,1), (-7,4), (-11,8)]), ("v",[(-6,1), (6,1), (5,3), (-5,3)]), ("v",[(-10,22), (10,22), (9,24), (-9,24)])],
    "side": [("b",[(-7,5), (-5,1), (1,1), (-3,4)]), ("v",[(-4,1), (4,1), (6,3), (4,4), (0,3)]), ("a",[(6,4), (7,7), (6,22), (5,22)]), ("v",[(-6,22), (6,22), (5,24), (-5,24)])],
}
CROWNS = {
    "front": [(4,8), (4,5), (5,3), (7,2), (14,2), (15,3), (16,5), (16,8)],
    "back": [(4,8), (4,5), (5,3), (7,2), (14,2), (15,3), (16,5), (16,8)],
    "side": [(4,8), (4,5), (5,3), (7,2), (14,2), (15,3), (16,5), (16,8)],
}
HAIRLINES = {
    "front": [(15,10), (14,8), (14,6), (12,5), (8,5), (7,6), (6,6), (6,9), (5,10)],
    "back": [(16,10), (15,12), (13,13), (8,13), (6,12), (4,10)],
    "side": [(15,6), (14,5), (12,6), (11,7), (10,7), (10,9), (8,9), (8,12), (6,12), (5,10)],
}
LOCKS = {
    "front": [],
    "back": [],
    "side": [],
}

def design(face=None):
    heads = {view: portrait(view,JAWS[face or "square"],CROWNS[view],HAIRLINES[view],[(6,5), (8,3), (11,3)],LOCKS[view]) for view in CROWNS}
    return (__file__,37,{"front":front,"back":front,"side":side},MARKS,heads,PALETTE,8)


if __name__ == "__main__":
    export(*design())
