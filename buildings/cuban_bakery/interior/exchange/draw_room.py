"""ExchangeBakery cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(18, 69), (358, 69), (380, 91), (380, 163), (352, 185), (352, 227), (338, 236), (278, 236),
 (265, 223), (84, 223), (84, 207), (30, 207), (30, 142), (12, 142), (12, 91)]
DOOR_EDGE = 6
WALL_TOP = 9
WALL_COLORS = ('#dcb197', '#849481', '#6f7967', '#dac39e')
GROUND = ('tile', ('#e4cdab', '#e0c8a4', '#d1b794'), (19, 16))
WINDOWS = [('arch', (330, 18, 353, 47))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
