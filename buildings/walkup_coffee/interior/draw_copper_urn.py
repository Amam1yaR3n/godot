"""Copper water urn, from lid knob to the removable drip tray."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im = Image.new("RGBA", (29, 39))
    d = ImageDraw.Draw(im)
    ink, seam, mid = "#76533f", "#976a4c", "#bb8059"
    light, brass, gold = "#cd946a", "#d4a364", "#eed09a"
    green, iron = "#557267", "#43594e"
    # The loop interiors stay open behind the boiler.
    for left in (1, 22):
        d.rounded_rectangle((left, 13, left + 5, 19), 2, fill=brass, outline=ink)
        d.rectangle((left + 2, 15, left + 3, 17), fill=(0,0,0,0), outline=None)
    d.polygon([(5,29),(22,29),(23,32),(26,35),(26,37),(23,38),
               (5,38),(2,37),(2,35),(5,32)], fill=green, outline=iron)
    d.line((4,35,24,35), fill="#829080")
    d.rounded_rectangle((5,27,23,31), 2, fill="#6c8575", outline=iron)
    d.rounded_rectangle((5,8,23,29), 3, fill=mid, outline=ink)
    d.rectangle((7,11,10,27), fill=light)
    d.rectangle((20,10,22,26), fill="#a56b50")
    d.rectangle((6,16,22,18), fill=brass)
    d.line((6,18,22,18), fill=seam)
    for x in (8,15,21):
        d.point((x,16), fill=gold)
    d.polygon([(4,9),(6,7),(8,5),(12,3),(17,3),(20,5),(23,8),(24,9),
               (23,11),(6,11)], fill=mid, outline=ink)
    d.line([(7,8),(9,6),(12,5)], fill="#e8b985", width=2)
    d.line((6,10,22,10), fill=light)
    d.rounded_rectangle((12,0,16,4), 1, fill="#8b6149", outline=ink)
    d.point((13,1), fill=light)
    d.rounded_rectangle((11,21,16,24), 1, fill=brass, outline=ink)
    d.line((15,21,20,21), fill=ink)
    d.point((19,20), fill=mid)
    d.rectangle((13,23,15,27), fill=brass, outline=ink)
    d.point((14,24), fill=gold)
    d.rounded_rectangle((7,34,22,37), 1, fill=brass, outline=ink)
    for x in (9,12,15,18,20):
        d.line((x,35,x,36), fill=seam)
    im.save(HERE / "copper_urn.png")


if __name__ == "__main__":
    draw()
