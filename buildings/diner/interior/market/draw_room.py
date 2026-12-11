"""MarketDiner cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(19, 76), (350, 76), (350, 144), (380, 144), (388, 156), (388, 191), (370, 209), (310, 209),
 (310, 219), (138, 219), (126, 231), (102, 231), (51, 231), (19, 231), (19, 188), (10, 188),
 (10, 94), (19, 94)]
DOOR_EDGE = 11
WALL_TOP = 12
WALL_COLORS = ('#ead9b9', '#bf8d76', '#9e7963', '#dac4a0')
GROUND = ('tile', ('#e3d0b3', '#d1af99', '#d4bda4'), (18, 16))
WINDOWS = [('sea', (264, 21, 341, 60))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
