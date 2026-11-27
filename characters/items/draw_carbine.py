"""Native carbine artwork. Palette reference: art/sidearm_in_game.png.

Right grip (20, 13), support palm (40, 9), flash origin (63, 6).
"""
from pathlib import Path

from PIL import Image, ImageDraw


sprite = Image.new("RGBA", (63, 21))
draw = ImageDraw.Draw(sprite)
edge, dark, steel, glint = "#494651", "#5a636d", "#84949a", "#b9c3bc"
walnut, ochre, honey = "#87634f", "#b28560", "#d7ab77"

# The sloped stock comb and the low heel read beyond the rear palm.
draw.polygon([(0, 6), (2, 4), (10, 4), (15, 6), (21, 6), (24, 9),
              (22, 14), (20, 17), (16, 17), (15, 15), (16, 12),
              (13, 11), (5, 15), (1, 16), (0, 15)], fill=walnut, outline=edge)
draw.polygon([(2, 6), (10, 5), (15, 7), (20, 7), (18, 10), (13, 9),
              (3, 13)], fill=ochre)
draw.line([(2, 6), (9, 6), (13, 7)], fill=honey)
draw.line([(1, 7), (1, 14)], fill=dark)

# Draw the detachable magazine in its own cell. The top six rows are hidden
# when seated; the exposed silhouette matches the normal aim sprite.
magazine = Image.new("RGBA", (11, 18))
mag = ImageDraw.Draw(magazine)
mag.polygon([(0, 0), (6, 0), (6, 6), (7, 11), (10, 14), (10, 15),
             (5, 17), (2, 14), (0, 10)], fill=dark, outline=edge)
mag.line([(2, 8), (3, 12), (6, 15)], fill=steel, width=2)
mag.line((1, 1, 5, 1), fill=glint)
mag.line((2, 3, 2, 5), fill=steel)
magazine.save(Path(__file__).with_name("carbine_magazine.png"))
draw.line([(21, 15), (26, 15), (28, 13), (28, 10)], fill=edge)

# Cool metal top line ties together the action, fore-end and short muzzle.
draw.rectangle((19, 3, 53, 9), fill=edge)
draw.rectangle((51, 4, 62, 7), fill=edge)
draw.line([(51, 5), (61, 5)], fill=steel)
draw.rectangle((19, 2, 23, 4), fill=edge)
draw.line([(20, 3), (22, 3)], fill=steel)
draw.rectangle((49, 1, 51, 5), fill=edge)
draw.point((50, 2), fill=glint)
draw.rectangle((20, 4, 48, 7), fill=steel)
draw.line([(24, 4), (38, 4)], fill=glint)
draw.rectangle((24, 6, 31, 7), fill=dark)
draw.line([(22, 8), (32, 8)], fill=steel)

# The front palm covers the middle of this warm band when equipped.
draw.polygon([(32, 6), (52, 6), (51, 10), (48, 11), (34, 11),
              (32, 10)], fill=walnut, outline=edge)
draw.rectangle((34, 7, 50, 8), fill=ochre)
draw.line([(35, 7), (47, 7)], fill=honey)
draw.line([(48, 7), (48, 10)], fill=dark)
sprite.save(Path(__file__).with_name("carbine_empty.png"))
loaded = Image.new("RGBA", sprite.size)
loaded.paste(magazine.crop((0, 6, 11, 18)), (28, 9))
loaded.alpha_composite(sprite)
loaded.save(Path(__file__).with_name("carbine.png"))
