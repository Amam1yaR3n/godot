"""PromenadeCopper cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(33, 103), (362, 103), (378, 119), (378, 178), (353, 196), (353, 212), (331, 212), (318, 228),
 (261, 228), (249, 214), (47, 214), (47, 182), (17, 166), (12, 145), (12, 124)]
DOOR_EDGE = 7
WALL_TOP = 32
WALL_COLORS = ('#e5cbaa', '#80988c', '#617a6d', '#c8b194')
GROUND = ('tile', ('#e3d2b5', '#e1cdb0', '#d1bfa5'), (31, 23))
ZONES = [([(240, 200), (340, 200), (340, 226), (240, 226)],
          ('fan', ('#d8c8a8', '#a7b7a6', '#b6ac94'), (12, 12)))]
WINDOWS = [('harbor', (41, 49, 105, 92))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, ZONES, WINDOWS)
