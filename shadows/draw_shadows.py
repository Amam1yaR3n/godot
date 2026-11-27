"""Bake map-pixel shadows from simple solid sections under a fixed northwest sun."""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

FRAME = (128, 80)
SUN_SLOPE = (0.12, 0.066)  # Screen displacement per pixel of visible vertical height.
DEPTH_SCALE = 0.6  # The map camera foreshortens distances along the ground's Y axis.
HEADINGS = ("front", "back", "left", "right")


def rect(x, depth, width, length, bevel=0):
    w, d = width / 2, length / 2
    return [(x + u, depth + v) for u, v in (
        (-w + bevel, -d), (w - bevel, -d), (w, -d + bevel), (w, d - bevel),
        (w - bevel, d), (-w + bevel, d), (-w, d - bevel), (-w, -d + bevel))]


def oval(x, depth, width, length):
    return [(x + width / 2 * cos(i * pi / 8), depth + length / 2 * sin(i * pi / 8))
            for i in range(16)]


# Each part has a horizontal footprint and the bottom/top heights of its solid.
# Heights are measured in the elevation artwork. Ground widths and lengths are
# unforeshortened, so rotating a seat also rotates its broad and narrow axes.
def bench():
    parts = [(rect(0, 0, 43, 13, 1), 6, 8),
             (rect(0, -6, 41, 2.5, 1), 10, 18)]
    for x in (-16.5, 16.5):
        for depth in (-5, 5):
            parts.append((rect(x, depth, 2.5, 2.5), 0, 15 if depth < 0 else 6))
    return parts


def lamp():
    return [(oval(0, 0, 12, 10), 0, 6), (oval(0, 0, 4, 4), 6, 45),
            (oval(0, 0, 13, 12), 43, 53), (oval(0, 0, 21, 19), 53, 58),
            (oval(0, 0, 9, 8), 58, 64), (oval(0, 0, 3, 3), 64, 68)]


def planter():
    parts = [(rect(0, 0, 26, 12, 2), 2, 10), (rect(0, 0, 29, 15, 1), 10, 12)]
    for x, depth, height in ((-8, -2, 21), (0, 1, 23), (8, -1, 20)):
        parts.append((oval(x, depth, 12, 12), 12, height))
    return parts


def person():
    return [(oval(0, 0, 11, 8), 0, 7), (oval(0, 0, 15, 10), 7, 14),
            (oval(0, 0, 19, 12), 14, 23), (oval(0, 0, 11, 11), 23, 32)]


def hatchback():
    return [(rect(0, 0, 34, 68, 5), 3, 13), (rect(0, -3, 31, 48, 5), 13, 20),
            (rect(0, -5, 28, 35, 4), 20, 24)]


def orient(x, depth, heading):
    if heading == "front":
        return x, depth
    if heading == "back":
        return -x, -depth
    if heading == "left":
        return -depth, x
    if heading == "right":
        return depth, -x
    # Diagonal car headings, in the same screen axes as the cardinal poses.
    dx = (1 if heading.endswith("right") else -1) * 0.5**0.5
    dy = (1 if heading.startswith("front") else -1) * 0.5**0.5
    return dy*x + dx*depth, -dx*x + dy*depth


def cast(parts, heading, ground_y, slope):
    mask = Image.new("L", FRAME)
    pen = ImageDraw.Draw(mask)
    for footprint, bottom, top in parts:
        base = [orient(x, depth, heading) for x, depth in footprint]
        for h in range(bottom, top + 1):
            points = [(round(FRAME[0] / 2 + x + h * slope[0]),
                       round(FRAME[1] / 2 + ground_y + y * DEPTH_SCALE + h * slope[1]))
                      for x, y in base]
            pen.polygon(points, fill=255)
    assert mask.getbbox() and all(0 < a < limit for a, limit in
                                  zip(mask.getbbox(), FRAME + FRAME))
    return mask


def render(model, heading, ground_y):
    # Two nearby rays soften the distant edge by a few whole pixels. Each ray
    # unions all solids first so an overlap never darkens an object's own shadow.
    samples = [cast(model(), heading, ground_y, (SUN_SLOPE[0] + spread, SUN_SLOPE[1] + spread))
               for spread in (-0.025, 0.025)]
    alpha = ImageChops.add(*samples, scale=2).point(lambda coverage: round(coverage * 0.29))
    image = Image.new("RGBA", FRAME, (67, 61, 73))
    image.putalpha(alpha)
    return image


if __name__ == "__main__":
    # Ground Y is relative to the placed tile or scene origin. Bench and planter
    # tile anchors sit at the near feet, while the car anchor is between axles.
    models = [(bench, -3, -11), (lamp, -1, -1), (planter, -3, -8),
              (person, 0, 0), (hatchback, -2, 0)]
    sheet = Image.new("RGBA", (FRAME[0] * len(HEADINGS), FRAME[1] * len(models)))
    for row, (model, end_y, side_y) in enumerate(models):
        for column, heading in enumerate(HEADINGS):
            shadow = render(model, heading, end_y if column < 2 else side_y)
            sheet.paste(shadow, (column * FRAME[0], row * FRAME[1]))
    sheet.save(Path(__file__).with_name("sun_shadows.png"))

    diagonals = ("front_right", "front_left", "back_left", "back_right")
    car_sheet = Image.new("RGBA", (FRAME[0] * len(diagonals), FRAME[1]))
    for column, heading in enumerate(diagonals):
        car_sheet.paste(render(hatchback, heading, -1), (column * FRAME[0], 0))
    car_sheet.save(Path(__file__).with_name("hatchback_diagonal_shadows.png"))
