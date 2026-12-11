"""ExchangeMart cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(8, 63), (391, 63), (391, 199), (370, 199), (370, 234), (253, 234), (244, 247), (224, 247),
 (172, 247), (146, 247), (135, 234), (31, 234), (31, 209), (8, 209)]
DOOR_EDGE = 7
WALL_TOP = 4
WALL_COLORS = ('#e4d3b4', '#bd8a76', '#907466', '#d8bb96')
GROUND = ('terrazzo', ('#d9ccad', '#dcd0b7', '#cbbda3'), (16, 16))
WINDOWS = [('arch', (24, 18, 87, 48)), ('arch', (95, 18, 158, 48)), ('arch', (245, 15, 283, 44))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
