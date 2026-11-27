from tile_art import atlas, draw, tile


def threshold(style, mat):
    image = tile()
    pen = draw(image)
    x0, x1 = {"single": (4, 27), "left": (1, 31), "right": (0, 30), "offset": (0, 21)}[
        style
    ]
    pen.rectangle((x0, 4, x1, 8), fill="#c7beaa")
    pen.line((x0, 4, x1, 4), fill="#e2d6bc")
    pen.line((x0, 8, x1, 8), fill="#a79e89")
    if mat:
        a = x0 if style == "right" else x0 + 1
        b = x1 if style == "left" else x1 - 1
        pen.rectangle((a, 9, b, 19), fill="#a18d66")
        pen.rectangle(
            (a + (style != "right"), 10, b - (style != "left"), 18), fill="#53635d"
        )
        for y in (12, 15, 18):
            pen.line(
                (a + (style != "right"), y, b - (style != "left"), y), fill="#738076"
            )
    return image


tiles = [
    threshold(s, m)
    for m in (True, False)
    for s in ("single", "left", "right", "offset")
]
atlas("08_threshold", tiles)
