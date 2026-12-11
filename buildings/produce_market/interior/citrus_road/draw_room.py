"""CitrusRoadGrove cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room
from draw_trellis import draw as draw_trellis

OUTLINE = [(29, 71), (379, 71), (379, 188), (356, 188), (356, 226), (130, 226), (117, 237), (65, 237),
 (54, 226), (14, 226), (8, 213), (8, 158), (24, 148), (24, 90)]
DOOR_EDGE = 6
WALL_TOP = 8
WALL_COLORS = ('#e4caa3', '#8b9d84', '#6a7966', '#c4af8a')
GROUND = ('tile', ('#dec6a1', '#e2cba9', '#cdb593'), (26, 20))
WINDOWS = [('sea', (275, 24, 341, 53))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS)
    draw_trellis()
