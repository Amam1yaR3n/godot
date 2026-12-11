"""MarketMarlin cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room
sys.path.insert(0, str(HERE.parent))
from cellar_wall import paint_cellar_wall

OUTLINE = [(20, 85), (380, 85), (380, 185), (350, 211), (335, 211), (335, 238), (320, 238), (262, 238),
 (248, 238), (248, 219), (85, 219), (67, 199), (20, 199)]
DOOR_EDGE = 6
WALL_TOP = 14
WALL_COLORS = ('#a5b3af', '#889c99', '#697e7c', '#bcaf94')
GROUND = ('boards', ('#b59377', '#b7957a', '#a98870'), (10, 45))
WINDOWS = []

if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], WINDOWS, paint_cellar_wall)
