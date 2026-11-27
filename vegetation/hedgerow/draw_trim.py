"""Additional trims retain the project's 32 × 20 connection pitch."""

from math import hypot, sqrt
from pathlib import Path

from PIL import Image, ImageDraw
from draw_hedge import PORTS, frame

OUT = Path(__file__).parent


def broad():
    art = Image.new("RGBA", (320, 88))
    shade = Image.new("RGBA", (320, 40))
    for r, height in enumerate((23, 14)):
        for col, ports in enumerate(PORTS):
            leaves, shadow = frame(ports, height, 11, 7, 44)
            d = ImageDraw.Draw(leaves)
            # A small forked spray breaks up the flat face of each clipped bay.
            for x, y in ((5, 14), (23, 18), (14, 21), (29, 10)):
                if leaves.getpixel((x, y))[:3] == (104, 128, 91):
                    d.line((x - 1, y, x + 1, y - 1), fill="#839466")
                    d.point((x + 2, y - 2), fill="#a1ab78")
            art.paste(leaves, (col * 32, r * 44))
            shade.paste(shadow, (col * 32, r * 20))
    art.save(OUT / "broad.png")
    shade.save(OUT / "broad_shadows.png")


def crown_height(radius, height):
    return round(3 + (height - 3) * sqrt(max(0, 1 - radius**2)))


def rounded():
    art = Image.new("RGBA", (320, 72))
    shadow = Image.new("RGBA", (320, 40))
    half_width = 8
    for row, height in enumerate((15, 8)):
        for col, ports in enumerate(PORTS):
            xmin = -40 if "W" in ports else 16
            xmax = 68 if "E" in ports else 16
            ymin = -40 if "N" in ports else 10
            ymax = 64 if "S" in ports else 10

            def radius(x, y):
                return min(
                    hypot(max(xmin - x, 0, x - xmax) / half_width, (y - 10) / 5),
                    hypot((x - 16) / half_width, max(ymin - y, 0, y - ymax) / 5),
                )

            dots = {}
            owned = set()
            for x in range(-1, 33):
                for gy in range(-23, 45):
                    r = radius(x, gy)
                    if r > 1:
                        continue
                    top = crown_height(r, height)
                    for z in range(top + 1):
                        sy = gy + height - z
                        color = "#5c7356"
                        if z == top:
                            color = "#a2ac7b" if gy % 20 <= 11 else "#859766"
                            if (x + 2 * gy) % 21 in (3, 4, 5) and x % 11 < 8:
                                color = "#b9bb86"
                        if (
                            z > 2
                            and z < top
                            and (x * 3 + sy) % 29 in (6, 7, 8)
                            and sy % 5 in (1, 2)
                        ):
                            color = "#758861"
                        dots[x, sy] = color
                        if 0 <= x < 32 and 0 <= gy < 20:
                            owned.add((x, sy))
            for x, y in owned:
                # Split the two sprites along the projected top of the south
                # cross-section. The horizontal arm keeps its entire front face.
                r = abs(x - 16) / half_width
                if "S" in ports and r <= 1:
                    seam_top = crown_height(r, height)
                    if y >= 20 + height - seam_top:
                        continue
                color = dots[x, y]
                if any(
                    (x + dx, y + dy) not in dots
                    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0))
                ):
                    color = "#445741"
                art.putpixel(
                    (col * 32 + x, row * 36 + y),
                    tuple(bytes.fromhex(color[1:])) + (255,),
                )
            for y in range(20):
                for x in range(32):
                    if radius(x - height // 2, y - 2) <= 1 and radius(x, y) > 1:
                        shadow.putpixel((32 * col + x, row * 20 + y), (67, 61, 73, 52))
    art.save(OUT / "rounded.png")
    shadow.save(OUT / "rounded_shadow.png")


def sparse():
    art = Image.new("RGBA", (320, 72))
    for r, height in enumerate((15, 8)):
        for col, ports in enumerate(PORTS):
            leaves, _ = frame(ports, height)
            d = ImageDraw.Draw(leaves)
            # Keep both connection boundaries identical to an intact hedge.
            if "N" not in ports:
                for x in range(15, 20):
                    top = next(y for y in range(20) if leaves.getpixel((x, y))[3])
                    loss = 1 + int(x in (17, 18))
                    d.line((x, top, x, top + loss - 1), fill=(0, 0, 0, 0))
                    d.point((x, top + loss), fill="#344538")
            y = 16 + height // 4 if "S" not in ports else 11
            d.polygon(
                [
                    (13, y + 2),
                    (15, y),
                    (18, y + 1),
                    (20, y + 3),
                    (18, y + 5),
                    (15, y + 5),
                ],
                fill="#455944",
            )
            d.line([(15, y + 4), (17, y + 3), (19, y + 1)], fill="#8d795f")
            d.line((17, y + 3, 16, y + 1), fill="#9d896b")
            art.paste(leaves, (col * 32, r * 36))
    art.save(OUT / "sparse.png")


if __name__ == "__main__":
    broad()
    rounded()
    sparse()
