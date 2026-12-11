"""CollegePantry cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(46, 73), (368, 73), (368, 221), (317, 221), (317, 237), (304, 237), (252, 237), (242, 237),
 (242, 224), (43, 224), (22, 211), (22, 160), (46, 146)]
DOOR_EDGE = 5
WALL_TOP = 12
WALL_COLORS = ('#e2d1ac', '#687e66', '#58674f', '#b6ac85')
GROUND = ('boards', ('#d9b98b', '#e1c396', '#cbab83'), (57, 9))
WINDOWS = [('transom', (85, 24, 141, 42)), ('transom', (212, 22, 278, 41))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
