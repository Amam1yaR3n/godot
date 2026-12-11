"""HighwayPantry cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(51, 75), (378, 75), (378, 190), (355, 190), (355, 229), (301, 229), (245, 229), (44, 229),
 (44, 182), (10, 182), (10, 115), (51, 115)]
DOOR_EDGE = 5
WALL_TOP = 15
WALL_COLORS = ('#e6d2ac', '#8c9a80', '#65715e', '#c9b494')
GROUND = ('terrazzo', ('#d2c7b1', '#d6c9b3', '#bdb39f'), (27, 24))
WINDOWS = [('sea', (56, 28, 145, 54)), ('shutter', (350, 31, 373, 66))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
