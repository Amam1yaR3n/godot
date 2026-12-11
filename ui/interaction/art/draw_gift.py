from pathlib import Path
from PIL import Image, ImageDraw

im = Image.new("RGBA", (18, 18))
d = ImageDraw.Draw(im)
outline, seam, gold, light = "#4c3433", "#945742", "#efbb66", "#ffe2a0"
d.rectangle((2, 9, 15, 16), fill=outline)
d.rectangle((3, 10, 14, 15), fill="#c56659")
d.rectangle((3, 11, 4, 14), fill="#dd846b")
d.rectangle((7, 10, 10, 15), fill=seam)
d.rectangle((8, 10, 9, 15), fill=gold)
d.rectangle((1, 6, 16, 10), fill=outline)
d.rectangle((2, 7, 15, 9), fill="#e58b73")
d.line((2, 9, 15, 9), fill="#ad5e50")
d.rectangle((7, 7, 10, 9), fill=gold)
for points in [[(3, 2), (5, 1), (7, 2), (9, 5), (8, 7), (4, 6), (2, 4)],
               [(14, 2), (12, 1), (10, 2), (8, 5), (9, 7), (13, 6), (15, 4)]]:
    d.polygon(points, fill=gold, outline=outline)
d.line((4, 3, 6, 4), fill=light)
d.point((5, 4), fill=seam)
d.point((12, 4), fill=seam)
d.rectangle((7, 4, 10, 6), fill=outline)
d.line((8, 5, 9, 5), fill=light)
im.save(Path(__file__).resolve().parents[1] / "gift.png")
