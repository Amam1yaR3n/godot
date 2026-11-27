"""Ink the exposed edge of a native RGBA drawing before packing its atlas."""
from PIL import ImageChops, ImageColor, ImageOps


def ink_silhouette(image, default_ink, materials=None):
    """Keep existing dark strokes, holes, translucent pixels and the exact footprint.

    Each material maps a chosen edge ink to its fill and highlight swatches.
    Use this on a complete solid or animation pose, before cutting sorting layers.
    """
    opaque = image.getchannel("A").point(lambda a: 255 if a == 255 else 0)
    padded = ImageOps.expand(opaque, border=1)
    inside = padded
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        inside = ImageChops.darker(inside, ImageChops.offset(padded, dx, dy))
    rim = ImageChops.subtract(padded, inside).crop((1, 1, image.width + 1, image.height + 1))
    bounds = rim.getbbox()
    if bounds is None:
        return
    fallback = ImageColor.getrgb(default_ink)
    palette = {ImageColor.getrgb(swatch): ImageColor.getrgb(ink)
               for ink, swatches in (materials or {}).items() for swatch in swatches}
    pixels = image.load()
    mask = rim.load()
    for y in range(bounds[1], bounds[3]):
        for x in range(bounds[0], bounds[2]):
            if mask[x, y]:
                r, g, b, _ = pixels[x, y]
                ir, ig, ib = palette.get((r, g, b), fallback)
                if 3*r + 6*g + b > 3*ir + 6*ig + ib:
                    pixels[x, y] = (ir, ig, ib, 255)
