"""One post per module; two half-spans meet on a 28 by 16 map-pixel grid."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PORTS = ("EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N")
# Each slice's baseline is its *own* depth. Godot sorts it against pedestrians.
FRAME = (32, 24)
X, FOOT = 16, 21
EDGE, DARK, PAINT = "#455951", "#596e66", "#7c9489"
LIGHT = "#a4b4a0"


def draw_post(d, ports):
    # Bolted foot, round upright and a modest cap. Front lip hides the shaft.
    d.ellipse((X-3, FOOT-2, X+3, FOOT+1), fill=EDGE)
    d.line((X-2, FOOT-1, X+2, FOOT-1), fill=PAINT)
    d.rectangle((X-2, FOOT-17, X+1, FOOT-1), fill=EDGE)
    d.line((X-1, FOOT-16, X-1, FOOT-2), fill=PAINT)
    d.line((X, FOOT-16, X, FOOT-2), fill=DARK)
    if len(ports) == 1:
        d.rounded_rectangle((X-2, FOOT-20, X+2, FOOT-16), radius=2, fill=EDGE)
        d.line((X-1, FOOT-18, X+1, FOOT-18), fill=LIGHT)
        d.point((X-1, FOOT-19), fill=PAINT)
    else:
        d.ellipse((X-2, FOOT-19, X+2, FOOT-16), fill=EDGE)
        d.line((X-1, FOOT-18, X+1, FOOT-18), fill=LIGHT)
    for port, dx in (("W", -3), ("E", 2)):
        if port in ports:
            d.point((X+dx, FOOT-15), fill=LIGHT)
            d.point((X+dx, FOOT-8), fill=PAINT)
    if "N" in ports or "S" in ports:
        # Side-mounted sleeves let the profile stay visible beside the post.
        for height in (8, 15):
            d.rectangle((X, FOOT-height-1, X+3, FOOT-height+1), fill=EDGE)
            d.line((X+1, FOOT-height, X+3, FOOT-height), fill=PAINT)
    d.point((X-2, FOOT), fill=LIGHT)


def slice_at(ports, depth):
    image = Image.new("RGBA", FRAME)
    d = ImageDraw.Draw(image)
    if depth == 0:
        for port, left, right in (("W", X-14, X), ("E", X, X+13)):
            if port in ports:
                d.rectangle((left, FOOT-16, right, FOOT-14), fill=EDGE)
                d.line((left, FOOT-15, right, FOOT-15), fill=LIGHT)
                d.line((left, FOOT-9, right, FOOT-9), fill=PAINT)
                d.line((left, FOOT-8, right, FOOT-8), fill=EDGE)
        draw_post(d, ports)
    if (depth < 0 and "N" in ports) or (depth >= 0 and "S" in ports):
        # Both pipes recede on the same axis. Nearer samples cover farther ones.
        for height, paint in ((8, PAINT), (15, LIGHT)):
            d.line((X+1, FOOT-height, X+3, FOOT-height), fill=EDGE)
            d.point((X+2, FOOT-height), fill=paint)
    return image


def shadow(ports):
    im = Image.new("RGBA", (40, 30))
    d = ImageDraw.Draw(im)
    shade = (67, 61, 73, 62)
    ox, oy = 18, 12
    d.ellipse((ox-3, oy-1, ox+3, oy+2), fill=shade)
    d.line((ox, oy, ox+5, oy+4), fill=shade, width=3)
    # Heights project to different lines so the ground shows between them.
    for dx, dy in ((2, 2), (5, 4)):
        x, y = ox+dx, oy+dy
        if "W" in ports:
            d.line((x-14, y, x, y), fill=shade)
        if "E" in ports:
            d.line((x, y, x+13, y), fill=shade)
        if "N" in ports:
            d.line((x+2, y-8, x+2, y), fill=shade)
        if "S" in ports:
            d.line((x+2, y, x+2, y+7), fill=shade)
    return im


if __name__ == "__main__":
    atlas = Image.new("RGBA", (FRAME[0]*len(PORTS), FRAME[1]*16))
    shadows = Image.new("RGBA", (40*len(PORTS), 30))
    for col, ports in enumerate(PORTS):
        for depth in range(-8, 8):
            atlas.paste(slice_at(ports, depth), (col*FRAME[0], (depth+8)*FRAME[1]))
        shadows.paste(shadow(ports), (col*40, 0))
    atlas.save(HERE/"rail.png")
    shadows.save(HERE/"shadow.png")
