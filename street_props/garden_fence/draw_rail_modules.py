"""Garden rail fittings in native pixels. Both end anchors are post centres."""

from PIL import Image, ImageDraw

from draw_fence import HERE, wood_post


def boards(draw, span, left_levels, right_levels):
    for left, right in zip(left_levels, right_levels):
        for x in range(3, span + 4):
            y = left + round((x - 3) * (right - left) / span)
            draw.line((x, y, x, y + 4), fill="#536153")
            draw.line((x, y + 1, x, y + 3), fill="#859b7e")
            draw.point((x, y + 1), fill="#aab59b")


def height_transition():
    image = Image.new("RGBA", (55, 23))
    draw = ImageDraw.Draw(image)
    boards(draw, 48, (5, 13), (10, 16))
    wood_post(draw, 0, 0)
    wood_post(draw, 48, 7, height=14)
    image.save(HERE / "height_transition.png")


def half_rails():
    for name, height, levels in (
        ("half_rail", 21, (5, 13)),
        ("half_low_rail", 14, (10, 16)),
    ):
        image = Image.new("RGBA", (31, 23))
        draw = ImageDraw.Draw(image)
        boards(draw, 24, levels, levels)
        for x in (0, 24):
            wood_post(draw, x, 21 - height, height)
        image.save(HERE / (name + ".png"))


def graded_rail():
    image = Image.new("RGBA", (55, 30))
    draw = ImageDraw.Draw(image)
    boards(draw, 48, (5, 13), (12, 20))
    wood_post(draw, 0, 0)
    wood_post(draw, 48, 7)
    image.save(HERE / "graded_rail.png")


def wall_rail():
    image = Image.new("RGBA", (55, 23))
    draw = ImageDraw.Draw(image)
    boards(draw, 48, (5, 13), (5, 13))
    for y in (5, 13):
        draw.rectangle((2, y, 5, y + 4), fill="#545d55")
        draw.line((3, y + 1, 5, y + 1), fill="#c1bcaa")
        draw.line((3, y + 2, 3, y + 3), fill="#938f81")
    wood_post(draw, 48, 0)
    image.save(HERE / "wall_rail.png")


if __name__ == "__main__":
    height_transition()
    half_rails()
    graded_rail()
    wall_rail()
