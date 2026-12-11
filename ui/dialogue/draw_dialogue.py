"""Native UI pixels. Stretch only the plain middle of the wooden frame."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent


def frame():
    image = Image.new("RGBA", (35, 35))
    d = ImageDraw.Draw(image)
    # Stepped joinery, upper bevel and the dark rebate against the paper.
    for inset, cut, color in [
        (0, 3, "#47352f"), (1, 2, "#85583e"), (2, 1, "#d9a372"),
        (3, 0, "#a77551"), (5, 1, "#704e3f"), (6, 2, "#4f4236"),
        (7, 2, "#d2b78c"), (8, 2, "#f2e2bf"),
    ]:
        a, b = inset, 34 - inset
        d.polygon([(a+cut,a),(b-cut,a),(b,a+cut),(b,b-cut),(b-cut,b),
                   (a+cut,b),(a,b-cut),(a,a+cut)], fill=color)
    for x, y in [(4,4), (30,4), (4,30), (30,30)]:
        d.rectangle((x-1, y-1, x+1, y+1), fill="#654834")
        d.point((x-1, y-1), fill="#f3d698")
        d.line((x,y-1,x,y), fill="#d9ac64")
    image.save(ROOT / "frame.png")


def coast():
    image = Image.new("RGB", (94, 64), "#a9beb0")
    d = ImageDraw.Draw(image)
    d.ellipse((12, 8, 22, 18), fill="#e8d9a8")
    for x, y in [(4, 17), (65, 10), (77, 19)]:
        d.line((x,y,x+12,y), fill="#ced4bd")
        d.line((x+3,y-1,x+8,y-1), fill="#ced4bd")
    d.polygon([(0,31),(8,29),(19,29),(25,31),(40,31),(54,27),(67,26),
               (75,23),(87,25),(93,24),(93,43),(0,43)], fill="#849f94")
    for x,y,w in [(59,30,5),(67,27,7),(78,26,6),(86,28,5)]:
        d.rectangle((x,y,x+w,y+8), fill="#bfbd9f")
        d.polygon([(x-1,y),(x+2,y-3),(x+w-2,y-3),(x+w+1,y)], fill="#788e80")
        d.point((x+2,y+2), fill="#7b8a79")
    d.rectangle((0,36,93,63), fill="#749990")
    d.line((0,36,93,36), fill="#aec0a8")
    d.polygon([(0,33),(6,32),(13,32),(19,35),(25,36),(25,37),(0,37)], fill="#708b7a")
    d.polygon([(7,32),(8,22),(10,22),(11,32)], fill="#e6d6af")
    d.rectangle((7,21,11,22), fill="#726e5e")
    d.line((8,19,10,19), fill="#6c776b")
    d.point((9,20), fill="#efdaa4")
    for x,y,w in [(3,40,14),(19,42,6),(64,40,12),(75,43,14),(7,49,8),
                  (24,51,13),(80,52,9),(66,58,12),(0,58,9),(17,61,7)]:
        d.line((x,y,x+w,y), fill="#92aba0")
    d.polygon([(14,40),(14,47),(9,47)], fill="#e9dcba")
    d.polygon([(16,43),(18,47),(16,47)], fill="#cfcaab")
    d.line((9,48,18,48), fill="#5f766e")
    d.line((11,49,16,49), fill="#5f766e")
    image.save(ROOT / "coast.png")


if __name__ == "__main__":
    frame()
    coast()
