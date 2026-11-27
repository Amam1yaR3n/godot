"""Native pixels for joined boxwood. Each cell covers 32 × 20 projected pixels."""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
PORTS = ("EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N")
EDGE, SHADE, LEAF, TOP, SUN = ("#344538", "#4d6350", "#68805b", "#9da879", "#bdbe88")


def frame(ports, height, half_width=7, half_depth=5, cell_height=36):
    # Extend the roof beyond connected edges for silhouette tests across a join.
    def roof(x, y):
        left = -32 if "W" in ports else 16 - half_width
        right = 64 if "E" in ports else 16 + half_width
        back = -40 if "N" in ports else 10 - half_depth
        front = 60 if "S" in ports else 10 + half_depth
        edge_step = (0, 0, 1, 1, 0, 0, -1, 0)[(x % 32) // 4]
        lateral = (
            left <= x < right
            and 10 - half_depth + edge_step <= y < 10 + half_depth + edge_step
        )
        return lateral or (16 - half_width <= x < 16 + half_width and back <= y < front)

    def solid(x, y):
        return any(roof(x, y - drop) for drop in range(height + 1))

    image = Image.new("RGBA", (32, cell_height))
    for y in range(20 + height):
        for x in range(32):
            if y >= 20 and "S" in ports and 16 - half_width <= x < 16 + half_width:
                continue
            if not solid(x, y):
                continue
            if not all(
                solid(x + dx, y + dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0))
            ):
                color = EDGE
            elif roof(x, y):
                color = TOP
                if (
                    (x + 2 * (y % 20)) % 17 in (2, 3, 4)
                    and y % 10 in (7, 8)
                    or x % 16 in (4, 5, 6)
                    and y % 10 == 7
                ):
                    color = SUN
                elif (
                    x % 19 in (10, 11)
                    and y % 10 == 9
                    or not roof(x + 1, y + 1)
                    or not roof(x, y + 2)
                    and x % 8 < 5
                ):
                    color = LEAF
            else:
                color = (
                    SHADE if not solid(x, y + 3) or x % 13 < 4 and y % 5 == 0 else LEAF
                )
            image.putpixel((x, y), (*bytes.fromhex(color[1:]), 255))
    shade = Image.new("RGBA", (32, 20))
    for y in range(20):
        for x in range(32):
            if roof(x - height // 2, y - height // 4) and not roof(x, y):
                shade.putpixel((x, y), (67, 61, 73, 52))
    return image, shade


if __name__ == "__main__":
    atlas = Image.new("RGBA", (32 * len(PORTS), 72))
    shadows = Image.new("RGBA", (32 * len(PORTS), 40))
    for row, height in enumerate((15, 8)):
        for col, ports in enumerate(PORTS):
            foliage, shade = frame(ports, height)
            atlas.paste(foliage, (32 * col, 36 * row))
            shadows.paste(shade, (32 * col, 20 * row))
    atlas.save(HERE / "modules.png")
    shadows.save(HERE / "shadows.png")
