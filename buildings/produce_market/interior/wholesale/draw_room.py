"""WholesaleGrove cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(37, 65), (376, 65), (376, 81), (392, 81), (392, 194), (362, 194), (362, 227), (235, 227),
 (229, 239), (203, 239), (142, 239), (132, 223), (21, 223), (21, 182), (9, 182), (9, 99),
 (37, 99)]
DOOR_EDGE = 9
WALL_TOP = 5
WALL_COLORS = ('#d8c4a0', '#8c9985', '#68776a', '#bda98a')
GROUND = ('tile', ('#b9b5a0', '#bcb9a5', '#aba994'), (32, 21))
# Two fine painted corners locate deliveries directly under the loading shutter.
BAY_PAINT = ('tile', ('#c6b990', '#c6b990', '#c6b990'), (8, 8))
ZONES = [([(280, 106), (281, 106), (281, 119), (293, 119), (293, 120), (280, 120)], BAY_PAINT),
         ([(361, 119), (373, 119), (373, 106), (374, 106), (374, 120), (361, 120)], BAY_PAINT)]
WINDOWS = [('transom', (90, 15, 145, 39)), ('shutter', (279, 22, 347, 65))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, ZONES, WINDOWS)
