"""Native 32 × 20 projected footprint. Walls continue beyond each open port."""

from pathlib import Path
from PIL import Image, ImageDraw
from draw_containers import swords

OUT = Path(__file__).parent
PORTS = ("EW", "NS")


def mesh(links, planted=True):
    def pad(x, y, inset=0):
        rx, ry = 8 - inset, 5 - inset
        left = -60 if "W" in links else 16 - rx
        right = 70 if "E" in links else 16 + rx
        back = -60 if "N" in links else 10 - ry
        front = 60 if "S" in links else 10 + ry
        return (left <= x < right and 10 - ry <= y < 10 + ry) or (
            16 - rx <= x < 16 + rx and back <= y < front
        )

    art = Image.new("RGBA", (32, 40))
    d = ImageDraw.Draw(art)
    for gy in range(-12, 21):
        for x in range(32):
            if not pad(x, gy):
                continue
            # The next 20px cell owns the north-south continuation.
            if gy < 0:
                continue
            top = gy + 9
            if not pad(x, gy + 1):
                d.line((x, top, x, top + 9), fill="#b9a99b")
                d.point((x, top + 8), fill="#9f9084")
                d.point((x, top + 9), fill="#70695e")
            color = "#806750" if pad(x, gy, 2) else "#dacbb8"
            if not pad(x, gy + 1) or not pad(x, gy - 1) or not pad(x - 1, gy) or not pad(x + 1, gy):
                color = "#807768"
            if pad(x, gy, 2) and (x * 7 + gy * 3) % 29 < 2:
                color = "#94775e"
            d.point((x, top), fill=color)
    if planted:
        for x, y in (
            ((6, 10), (16, 10), (27, 10)) if links == "EW" else ((16, 4), (16, 15))
        ):
            if pad(x, y, 2):
                swords(d, x, y + 8)
    return art


def straight():
    for i, links in enumerate(PORTS):
        mesh(links).save(OUT / ("middle_" + links.lower() + ".png"))


def caps():
    for stem, w, depth in (("side_cap", 5, 10), ("cross_cap", 16, 4)):
        im = Image.new("RGBA", (w, depth + 9))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(
            (0, 0, w - 1, depth + 8), 1, fill="#a49688", outline="#70695e"
        )
        d.rectangle((1, depth, w - 2, depth + 6), fill="#b9a99b")
        d.rounded_rectangle(
            (0, 0, w - 1, depth - 1), 1, fill="#daccb8", outline="#8b8173"
        )
        d.line((1, 1, w - 2, 1), fill="#e6d7c3")
        im.save(OUT / (stem + ".png"))


def elbows():
    atlas = Image.new("RGBA", (128, 40))
    for col, links in enumerate(("WN", "EN", "ES", "WS")):
        atlas.paste(mesh(links), (32 * col, 0))
    atlas.save(OUT / "elbows.png")


if __name__ == "__main__":
    straight()
    caps()
    elbows()
