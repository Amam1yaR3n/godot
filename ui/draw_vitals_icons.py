"""Draw at the 44 px diameter rendered by the 2304×1280 game window.

Shape reference: https://www.gtavicecityhub.com/assets/img/hud/hud-mk-bars-health-stamina.webp
Focus reference: https://gtavivicecityhub.com/assets/img/hud/hud-mk-bar-focus.webp
"""
from pathlib import Path

from PIL import Image, ImageDraw

DIAMETER = 44


def badge(rim, rim_light, well):
    image = Image.new("RGBA", (DIAMETER, DIAMETER))
    draw = ImageDraw.Draw(image)
    draw.ellipse((0, 0, 43, 43), fill="#1c191e")
    draw.ellipse((2, 2, 41, 41), fill=rim)
    draw.arc((2, 2, 41, 41), 180, 280, fill=rim_light)
    draw.ellipse((5, 5, 38, 38), fill="#18151a")
    draw.ellipse((7, 7, 36, 36), fill=well)
    return image


health = badge("#dca0bb", "#f1c0d2", "#392b35")
heart = ImageDraw.Draw(health)
heart.polygon([
    (9, 17), (10, 14), (13, 11), (17, 11), (20, 12), (22, 15),
    (24, 12), (27, 11), (30, 11), (33, 13), (35, 17), (34, 22),
    (31, 26), (22, 34), (14, 28), (10, 23),
], fill="#9e647d")
heart.polygon([
    (10, 17), (11, 14), (14, 12), (17, 12), (20, 14), (22, 17),
    (25, 13), (27, 12), (30, 12), (33, 14), (34, 17), (33, 21),
    (30, 25), (22, 32), (15, 26), (12, 23), (10, 20),
], fill="#efb2cd")
heart.line([(12, 17), (14, 14), (17, 14)], fill="#f7cadd")

stamina = badge("#80d4c0", "#afe8d8", "#253638")
bolt = ImageDraw.Draw(stamina)
bolt.polygon([
    (28, 8), (25, 18), (35, 18), (16, 36), (19, 25), (9, 25),
], fill="#438779")
bolt.polygon([
    (28, 8), (24, 18), (34, 18), (16, 35), (20, 24), (10, 24),
], fill="#87eed5")
bolt.line([(12, 23), (26, 11)], fill="#aff5df")

focus = badge("#a38adf", "#cdb9ff", "#30283c")
eye = ImageDraw.Draw(focus)
eye.polygon([
    (8, 22), (12, 17), (17, 14), (22, 13), (27, 14), (32, 17), (36, 22),
    (32, 27), (27, 30), (22, 31), (17, 30), (12, 27),
], fill="#b599fa")
eye.ellipse((17, 17, 27, 27), fill="#30283c")

atlas = Image.new("RGBA", (DIAMETER, DIAMETER * 3))
atlas.paste(health, (0, 0))
atlas.paste(stamina, (0, DIAMETER))
atlas.paste(focus, (0, DIAMETER * 2))
atlas.save(Path(__file__).with_name("vitals_icons.png"))
