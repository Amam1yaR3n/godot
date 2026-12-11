"""SouthBankPantry cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(26, 74), (355, 74), (355, 157), (385, 157), (385, 217), (348, 217), (348, 235), (297, 235),
 (248, 235), (193, 235), (193, 226), (26, 226)]
DOOR_EDGE = 7
WALL_TOP = 12
WALL_COLORS = ('#ead5b4', '#81948b', '#677771', '#c4b39b')
GROUND = ('boards', ('#dfbd95', '#e0bd91', '#ccaa86'), (49, 10))
WINDOWS = [('arch', (158, 39, 189, 70)), ('arch', (250, 28, 286, 65)), ('arch', (300, 28, 332, 65))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
