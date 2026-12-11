"""WindwardGull cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(24, 69), (378, 69), (378, 158), (364, 158), (364, 226), (299, 226), (289, 237), (235, 237),
 (225, 219), (42, 219), (22, 203), (22, 141), (9, 131), (9, 91)]
DOOR_EDGE = 6
WALL_TOP = 6
WALL_COLORS = ('#e8cfae', '#bb8271', '#996a5b', '#dbc1a0')
GROUND = ('boards', ('#e1c4a4', '#e4c8a9', '#d2b496'), (62, 12))
WINDOWS = [('sea', (47, 18, 150, 58))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
