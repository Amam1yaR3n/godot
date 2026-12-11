"""Beach Pantry's bare floor and walls, independent window and brand sign."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "art_tools"))
from shop_room import draw_room
from PIL import Image, ImageDraw

sys.path.insert(0, str(HERE.parents[3]))
from buildings.bay_pantry.interior.draw_room import shop_sign

OUTLINE = [(49, 74), (349, 74), (377, 95), (377, 189), (350, 226), (308, 226), (259, 226), (53, 226),
 (23, 203), (23, 103)]
DOOR_EDGE = 5
WALL_TOP = 15
WALL_COLORS = ('#dfcfae', '#829e89', '#677c6b', '#cabb99')
GROUND = ('boards', ('#e4c69e', '#dfbf97', '#ceb18d'), (54, 8))
if __name__ == "__main__":
    draw_room(HERE, OUTLINE, DOOR_EDGE, WALL_TOP, WALL_COLORS, GROUND, [], [])
    fixtures = HERE / "furnishings"
    fixtures.mkdir(exist_ok=True)
    sign = Image.new("RGBA", (59, 21))
    shop_sign(ImageDraw.Draw(sign), 29, 8)
    sign.save(fixtures / "store_sign.png")
    window = Image.new("RGBA", (67, 24))
    d = ImageDraw.Draw(window)
    d.rectangle((1, 0, 65, 21), fill="#ccaa80", outline="#635f50")
    d.rectangle((3, 2, 63, 19), fill="#a8c6bf", outline="#57736c")
    d.rectangle((4, 12, 62, 18), fill="#7fa7a1")
    d.line((4, 12, 62, 12), fill="#c6d3b9")
    d.polygon([(38, 12), (45, 9), (49, 9), (53, 7), (58, 8), (62, 7),
               (62, 13), (38, 13)], fill="#709286")
    d.rectangle((54, 5, 56, 10), fill="#efdbb6")
    d.line((53, 5, 57, 5), fill="#a46451")
    d.point((55, 7), fill="#7e715e")
    d.polygon([(11, 13), (17, 5), (17, 13)], fill="#f6e6c4")
    d.polygon([(19, 8), (22, 13), (19, 13)], fill="#cc8b70")
    d.line((18, 5, 18, 14), fill="#786957")
    d.polygon([(10, 14), (23, 14), (20, 16), (13, 16)], fill="#686c60")
    for x, y in ((6, 17), (27, 15), (39, 17), (56, 15)):
        d.line((x, y, x+4, y), fill="#bcd0bf")
    d.rectangle((32, 2, 34, 20), fill="#c4a77d", outline="#6a6a57")
    d.rectangle((0, 20, 66, 23), fill="#b99067", outline="#6a614f")
    d.line((2, 21, 64, 21), fill="#e6c89a")
    window.save(fixtures / "harbor_window.png")
