"""Render native pixel slices for a capped stucco wall on a 32×20 ground grid."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PORTS = ("EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N")
WIDTH, DEPTH, FRAME_H = 32, 20, 22
INK, PLINTH, PLASTER = "#806f60", "#b9a184", "#d8c7af"
TILE, TILE_LIP, TILE_EDGE = "#c28b72", "#b77c63", "#89685a"


def footprint(ports, x, y, half_x, half_y):
    horizontal = -half_y <= y < half_y and (
        -half_x <= x < half_x or x < 0 and "W" in ports or x >= 0 and "E" in ports)
    vertical = -half_x <= x < half_x and (
        -half_y <= y < half_y or y < 0 and "N" in ports or y >= 0 and "S" in ports)
    return horizontal or vertical


def pixel(ports, x, y, z):
    # A terminal pier has a slightly wider sandstone foot and a square cap.
    end = len(ports) == 1
    if end:
        w, h = (6, 4) if z >= 16 or z < 4 else (5, 3)
        if -w <= x < w and -h <= y < h:
            edge = x in (-w, w-1)
            if z == 19:
                return INK if edge or y in (-h, h-1) else "#e4d7bd"
            if z in (0, 16):
                return INK
            if edge:
                return "#9b8770"
            if z >= 17:
                return "#cbb79a"
            if z < 4:
                return PLINTH
            return "#e0cfb6" if x == -w+1 else "#cebaa1"
    if z > 16:
        return None
    w, h = (4, 3) if z < 4 or z >= 13 else (3, 2)
    if not footprint(ports, x, y, w, h):
        return None
    side = not all(footprint(ports, x+s, y, w, h) for s in (-1, 1))
    if z == 16:
        if side or not footprint(ports, x, y-1, w, h):
            return TILE_EDGE
        if not footprint(ports, x, y+1, w, h):
            return "#deb195"
        return "#a67e69" if x == -9 or y == -6 else TILE
    if z in (0, 13) or side:
        return TILE_EDGE if z >= 13 else INK
    if z >= 14:
        return TILE_LIP
    if z == 3:
        return "#d9c8ac"
    if z < 3:
        return PLINTH
    return "#c8b59e" if z == 12 else PLASTER


if __name__ == "__main__":
    atlas = Image.new("RGBA", (WIDTH*len(PORTS), FRAME_H*DEPTH))
    shadow = Image.new("RGBA", (WIDTH*len(PORTS), DEPTH))
    for col, ports in enumerate(PORTS):
        for y in range(-10, 10):
            for x in range(-16, 16):
                u, v = col*WIDTH + x+16, y+10
                for z in range(20):
                    color = pixel(ports, x, y, z)
                    if color is not None:
                        # Each slice is anchored at its own depth in the scene.
                        from_color = bytes.fromhex(color[1:])
                        atlas.putpixel((u, v*FRAME_H + 20-z), (*from_color, 255))
                if pixel(ports, x, y, 0) is not None:
                    shadow.putpixel((u, v), (75, 66, 55, 46))
    atlas.save(HERE / "wall.png")
    shadow.save(HERE / "shadow.png")
