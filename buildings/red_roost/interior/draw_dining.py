"""Draw the honey-maple picnic table and painted steel frame in dining_concept.png."""
from pathlib import Path

from PIL import Image, ImageDraw


image = Image.new("RGBA", (63, 39))
draw = ImageDraw.Draw(image)
wood_edge = "#79523d"
steel_edge = "#693e39"
steel = "#a45449"
steel_light = "#c57860"


def upright(x, top, foot):
    draw.rectangle((x, top, x + 3, foot), fill=steel, outline=steel_edge)
    draw.line((x + 1, top + 1, x + 1, foot - 2), fill=steel_light)
    draw.rectangle((x, foot - 1, x + 3, foot), fill="#614941")


# The end frames carry both seats. The central openings reveal the floor.
for x in (4, 55):
    upright(x, 4, 35)
for x in (8, 51):
    upright(x, 20, 38)
draw.rectangle((7, 20, 55, 23), fill=steel, outline=steel_edge)
draw.rectangle((11, 35, 51, 37), fill=steel, outline=steel_edge)


def plank(left, right, top, surface_depth, surface, face, highlight):
    # Each row spans both outer edges. Inset the lit surface by one pixel.
    for row in range(surface_depth + 3):
        inset = 2 if row == 0 else int(row < (surface_depth + 1) // 2)
        if row > surface_depth:
            inset = 1
        y = top + row
        draw.line((left + inset, y, right - inset, y), fill=wood_edge)
        if 0 < row < surface_depth + 2:
            inner = inset + 1
            color = surface if row < surface_depth else face
            draw.line((left + inner, y, right - inner, y), fill=color)
    draw.line((left + 3, top + 1, right - 3, top + 1), fill=highlight)


plank(4, 58, 0, 4, "#c79362", "#a66e4c", "#ddb487")
plank(0, 62, 9, 10, "#dcab75", "#b47c52", "#efc793")
draw.line((2, 14, 60, 14), fill="#c49366")
plank(2, 60, 27, 4, "#d3a06b", "#ac754f", "#e8ba83")
image.save(Path(__file__).with_name("dining.png"))
