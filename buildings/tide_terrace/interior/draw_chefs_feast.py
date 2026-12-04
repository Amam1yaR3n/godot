"""Split lobster tail and seared scallops on a gilt teal plate."""
from pathlib import Path
from PIL import Image, ImageDraw

plate = Image.new("RGBA", (33, 18))
draw = ImageDraw.Draw(plate)
draw.ellipse((0, 1, 32, 17), fill="#335959", outline="#364446")
draw.ellipse((1, 1, 31, 15), fill="#426c67", outline="#b9955b")
draw.arc((2, 2, 30, 14), 180, 292, fill="#e1bd79")
for x in (12, 16):
    draw.line((x, 5, x+6, 3), fill="#435b39", width=2)
    draw.line((x, 4, x+6, 2), fill="#93a563")
draw.polygon([(2, 5), (4, 3), (7, 5), (9, 8), (7, 10), (4, 10),
              (3, 9), (5, 8), (2, 7)], fill="#b9583d", outline="#794536")
draw.line((4, 5, 6, 7), fill="#e4804e")
for x, y in [(8, 4), (9, 8)]:
    draw.polygon([(x, y+3), (x+3, y+1), (x+5, y), (x+9, y+1), (x+12, y+4),
                  (x+11, y+6), (x+4, y+5), (x+1, y+6)], fill="#c96546", outline="#874a39")
    draw.polygon([(x+4, y+3), (x+6, y+1), (x+9, y+2), (x+10, y+4),
                  (x+7, y+3), (x+4, y+4)], fill="#f2c994")
    draw.point((x+7, y+2), fill="#fff0c4")
for x, y in [(24, 5), (21, 9)]:
    draw.ellipse((x, y, x+6, y+5), outline="#816d50", fill="#cfab82")
    draw.ellipse((x+1, y, x+5, y+3), fill="#e7c69a")
    draw.line((x+2, y+1, x+4, y+1), fill="#bb854e")
plate.save(Path(__file__).with_name("chefs_feast.png"))
