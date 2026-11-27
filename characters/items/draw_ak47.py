"""Native AK-47 sprites, based on art/ak47_concept.png.

Right palm (22, 14), support palm (48, 9), muzzle (71, 7).
The magazine sits at (32, 6) with its first five rows inside the body.
"""

from pathlib import Path

from PIL import Image, ImageDraw


folder = Path(__file__).parent
ink, shadow, steel, glint = "#393a43", "#51555e", "#737f85", "#a0aba7"
wood_edge, walnut, amber, honey = "#503b37", "#89583f", "#b4784e", "#d7a46e"

body = Image.new("RGBA", (71, 25))
draw = ImageDraw.Draw(body)

# The stock drops below the receiver and narrows at the wrist.
draw.polygon([(0, 7), (2, 5), (11, 5), (14, 6), (18, 6), (19, 5),
              (22, 5), (22, 11), (15, 12), (8, 15), (4, 18), (1, 18),
              (0, 17)], fill=walnut, outline=wood_edge)
draw.polygon([(2, 7), (10, 6), (14, 7), (19, 7), (19, 9), (13, 10),
              (6, 13), (2, 16)], fill=amber)
draw.line([(2, 7), (10, 7), (13, 8)], fill=honey)
draw.line((1, 8, 1, 16), fill=wood_edge)
draw.polygon([(22, 10), (27, 11), (24, 18), (22, 19), (19, 18)],
             fill=walnut, outline=wood_edge)
draw.line([(23, 12), (22, 15), (21, 17)], fill=amber)
draw.line([(24, 15), (29, 15), (32, 12), (32, 10)], fill=ink)

# Barrel, open space under the raised sight, and short muzzle cap.
draw.rectangle((52, 6, 69, 8), fill=ink)
draw.line((53, 7, 69, 7), fill=steel)
draw.line([(53, 3), (57, 3), (60, 6)], fill=ink, width=2)
draw.line((54, 4, 57, 4), fill=steel)
draw.polygon([(60, 6), (63, 1), (65, 1), (65, 7)], fill=ink)
draw.line((64, 2, 64, 5), fill=steel)
draw.rectangle((67, 5, 70, 8), fill=ink)
draw.line((68, 6, 69, 6), fill=glint)

draw.polygon([(19, 6), (22, 3), (25, 2), (39, 2), (41, 4),
              (42, 9), (39, 11), (20, 11)], fill=shadow, outline=ink)
draw.polygon([(21, 6), (25, 3), (38, 3), (39, 5), (25, 5), (23, 6)], fill=steel)
draw.line((25, 3, 36, 3), fill=glint)
draw.line([(25, 8), (27, 6), (34, 6)], fill=ink)
draw.line((21, 10, 29, 10), fill=steel)
draw.rectangle((38, 1, 41, 4), fill=ink)
draw.line((39, 2, 40, 2), fill=glint)

draw.polygon([(41, 3), (52, 3), (54, 5), (54, 9), (52, 11),
              (40, 11), (39, 9), (40, 6)], fill=walnut, outline=wood_edge)
draw.line((42, 4, 51, 4), fill=honey)
draw.rectangle((41, 7, 52, 9), fill=amber)
draw.line((41, 7, 50, 7), fill=honey)
draw.line((44, 6, 46, 6), fill=wood_edge)
draw.line((49, 6, 51, 6), fill=wood_edge)
body.save(folder / "ak47_empty.png")

# A widening gap between grip and magazine keeps the curved profile legible.
magazine = Image.new("RGBA", (16, 19))
mag = ImageDraw.Draw(magazine)
mag.polygon([(0, 0), (8, 0), (8, 6), (9, 9), (11, 12), (15, 14),
             (15, 15), (10, 18), (7, 17), (4, 14), (2, 11), (0, 6)],
            fill=shadow, outline=ink)
mag.line([(2, 5), (4, 10), (7, 14), (10, 16)], fill=steel)
mag.line([(6, 5), (7, 9), (9, 12), (12, 14)], fill=steel)
mag.line((2, 2, 6, 2), fill=glint)
mag.line([(10, 17), (14, 15)], fill=steel)
magazine.save(folder / "ak47_magazine.png")

loaded = Image.new("RGBA", body.size)
loaded.alpha_composite(magazine.crop((0, 5, 16, 19)), (32, 11))
loaded.alpha_composite(body)
loaded.save(folder / "ak47.png")
