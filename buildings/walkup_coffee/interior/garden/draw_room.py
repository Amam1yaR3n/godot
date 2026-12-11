"""GardenCopper cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(39, 101), (352, 101), (388, 129), (388, 178), (359, 200), (345, 200), (345, 216), (320, 229),
 (270, 229), (255, 214), (39, 214)]
DOOR_EDGE = 7
WALL_TOP = 30
WALL_COLORS = ('#e7c9a7', '#829889', '#657c70', '#cab498')
GROUND = ('terrazzo', ('#e2caa8', '#e5d1b0', '#d1b99c'), (23, 17))
# The conservatory starts at the left window mullion. Clip the paving at the room perimeter.
ZONES = [([(242, 101), (388, 101), (388, 229), (242, 229)],
          ('diamond', ('#dcd2b4', '#c7c9ad', '#b8bba2'), (23, 16)))]
WINDOWS = [('glasshouse', (242, 40, 349, 99))]

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, ZONES, WINDOWS)
