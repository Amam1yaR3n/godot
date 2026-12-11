"""InletSloop cutaway, based on art/room_concept.png."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room

OUTLINE = [(20, 84), (368, 84), (380, 98), (380, 141), (343, 141), (343, 173), (303, 201), (242, 217),
 (152, 217), (138, 234), (107, 234), (52, 234), (28, 216), (28, 174), (13, 166), (13, 104)]
DOOR_EDGE = 10
WALL_TOP = 17
WALL_COLORS = ('#899298', '#78858a', '#5e686d', '#b69d81')
GROUND = ('boards', ('#bca187', '#b99c81', '#aa9078'), (10, 49))
ZONES = [([(252, 84), (369, 84), (369, 129), (252, 129)],
  ('boards', ('#9c7e69', '#a1836d', '#8c735f'), (46, 7))),
 ([(252, 129), (369, 129), (369, 133), (252, 133)],
  ('tile', ('#c1a67a', '#c9ae80', '#aa916e'), (15, 4)))]


if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, ZONES, [])
    # The tongue-and-groove panel behind the independently hung curtains.
    panel = Image.new("RGBA", (86,48))
    d = ImageDraw.Draw(panel)
    d.rectangle((0,0,85,47),fill="#987a65",outline="#776354")
    for y in range(5,46,7):
        d.line((1,y,84,y), fill="#826d5c")
        d.line((3,y+1,82,y+1), fill="#ac8d73")
    d.line((2,45,83,45), fill="#ad9073")
    panel.save(HERE/"stage_panel.png")
