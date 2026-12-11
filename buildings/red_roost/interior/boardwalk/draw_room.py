"""BoardwalkRoost cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import aperture, draw_room
sys.path.insert(0, str(HERE.parents[2] / "gull_burger" / "interior"))
from draw_kitchen_pass import striped_valance

OUTLINE = [(21, 67), (378, 67), (378, 174), (367, 174), (367, 215), (233, 215), (213, 225), (117, 225),
 (105, 237), (51, 237), (42, 226), (18, 226), (18, 156), (8, 146), (8, 96), (21, 84)]
DOOR_EDGE = 8
WALL_TOP = 6
WALL_COLORS = ('#ead0ab', '#b77b6a', '#926154', '#d5ae8a')
GROUND = ('boards', ('#e1c09a', '#e6c8a3', '#ccad8b'), (48, 9))
# The kitchen tile ends beneath the service counter, ahead of the dining floor.
ZONES = [([(132, 67), (378, 67), (378, 134), (132, 134)],
          ('tile', ('#e2c3a0', '#d1a88c', '#c5a084'), (8, 8)))]


if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, ZONES, [])
    window = Image.new("RGBA", (76, 41))
    aperture(ImageDraw.Draw(window), "plain", (1, 0, 74, 37), WALL_COLORS[1])
    window.save(HERE / "boardwalk_window.png")
    striped_valance(9).save(HERE / "window_valance.png")
