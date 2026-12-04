"""Ivory plate with seared sirloin, potatoes and greens, at native size."""
from pathlib import Path
from PIL import Image, ImageDraw

plate = Image.new("RGBA", (29, 17))
draw = ImageDraw.Draw(plate)
draw.ellipse((0, 1, 28, 16), fill="#bbab96", outline="#655c55")
draw.ellipse((1, 1, 27, 14), fill="#e6d8bd", outline="#827669")
draw.arc((2, 2, 26, 13), 15, 160, fill="#f3e6ce")
draw.polygon([(12, 5), (13, 2), (15, 3), (17, 1), (19, 2), (17, 6)],
             fill="#83904f", outline="#53613d")
draw.line((15, 5, 17, 3), fill="#adad68")
draw.polygon([(3, 8), (5, 5), (10, 3), (15, 4), (18, 6), (17, 9),
              (13, 12), (8, 12), (4, 11)], fill="#9b5d40", outline="#624337")
draw.polygon([(4, 8), (7, 5), (11, 4), (15, 5), (16, 7), (12, 10),
              (7, 10)], fill="#ba7853")
draw.line((6, 8, 10, 5), fill="#85513b")
draw.line((10, 9, 14, 6), fill="#85513b")
draw.line((6, 10, 9, 11), fill="#d09369")
for x, y in [(20, 5), (17, 8), (21, 9)]:
    draw.polygon([(x, y+1), (x+2, y), (x+4, y+1), (x+3, y+3), (x+1, y+3)],
                 fill="#cd9a55", outline="#937044")
    draw.line((x+1, y+1, x+2, y+1), fill="#ebc77d")
plate.save(Path(__file__).with_name("steak_set.png"))
