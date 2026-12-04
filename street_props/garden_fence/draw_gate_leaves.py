"""Ground-hinged leaf profiles. Front and open designs follow art/gate_front and gate_open."""
from PIL import Image, ImageDraw

from draw_fence import HERE


def leaf(draw, x, foot, span, inward, opened):
    def rect(start, end, top, bottom, color):
        left, right = sorted((x + inward * start, x + inward * end))
        draw.rectangle((left, foot + top, right, foot + bottom), fill=color)

    if opened:
        depth = round(span * 0.60)
        rect(0, 3, -16 - depth, -1, "#525c50")
        rect(1, 2, -15 - depth, -14, "#b6bba1")
        rect(1, 2, -11 - depth, -6, "#80967b")
        rect(1, 1, -depth, -7, "#9aab8e")
        rect(0, 2, -13, -12, "#5e5a4c")
        return
    draw.line((x, foot - 3, x + inward * span, foot - 15), fill="#566250", width=3)
    draw.line((x, foot - 4, x + inward * span, foot - 16), fill="#879b7b")
    for top in (-16, -7):
        rect(0, span, top, top + 4, "#536153")
        rect(1, span - 1, top + 1, top + 3, "#859b7e")
        rect(1, span - 1, top + 1, top + 1, "#aab59b")
        rect(0, 4, top + 2, top + 3, "#605b4e")
        rect(1, 1, top + 2, top + 2, "#b2a78d")
    rect(span - 3, span, -12, -11, "#826c4c")


def wicket():
    image = Image.new("RGBA", (50, 34))
    for index in range(2):
        panel = Image.new("RGBA", (25, 34))
        leaf(ImageDraw.Draw(panel), 0, 32, 24, 1, bool(index))
        image.paste(panel, (25 * index, 0))
    image.save(HERE / "wicket.png")


def vehicle_gate():
    from draw_fence import wood_post

    atlas = Image.new("RGBA", (154, 42))
    for index in range(2):
        image = Image.new("RGBA", (77, 42))
        draw = ImageDraw.Draw(image)
        for hinge, direction in ((6, 1), (70, -1)):
            leaf(draw, hinge, 40, 32, direction, bool(index))
        if not index:
            draw.rectangle((35, 25, 41, 27), fill="#70634d")
            draw.line((36, 26, 40, 26), fill="#c9ab79")
            draw.line((39, 35, 39, 39), fill="#766b56")
        else:
            draw.line((9, 6, 11, 6), fill="#a69978")
        wood_post(draw, 0, 20)
        wood_post(draw, 70, 20)
        atlas.paste(image, (index * 77, 0))
    atlas.save(HERE / "vehicle_gate.png")


def detached_parts():
    from draw_fence import wood_post

    atlas = Image.new("RGBA", (154, 126))
    for pose in range(2):
        for side, (hinge, direction) in enumerate(((6, 1), (70, -1))):
            panel = Image.new("RGBA", (77, 42))
            draw = ImageDraw.Draw(panel)
            leaf(draw, hinge, 40, 32, direction, bool(pose))
            if side == 0 and not pose:
                draw.rectangle((35, 25, 41, 27), fill="#70634d")
                draw.line((36, 26, 40, 26), fill="#c9ab79")
                draw.line((39, 35, 39, 39), fill="#766b56")
            atlas.paste(panel, (pose * 77, side * 42))
        posts = Image.new("RGBA", (77, 42))
        for x in (0, 70):
            wood_post(ImageDraw.Draw(posts), x, 20)
        atlas.paste(posts, (pose * 77, 84))
    atlas.save(HERE / "vehicle_gate_parts.png")


if __name__ == "__main__":
    wicket()
    vehicle_gate()
    detached_parts()
