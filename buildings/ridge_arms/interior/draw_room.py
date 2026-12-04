"""RIDGE ARMS interior shell, drawn at the shared shop-camera scale."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (400, 259)


def shell():
    image = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(image)
    rect, line = draw.rectangle, draw.line
    edge, grain, timber = "#554d45", "#94735e", "#ae896e"
    pine, trim = "#859080", "#dfc8a5"
    rect((54, 22, 345, 231), "#bfb4a4", edge)
    # Broad, lightly joined flags, so the display silhouettes stay distinct.
    for row, y in enumerate(range(90, 222, 22)):
        line((58, y, 341, y), fill="#b5ab9c")
        for x in range(66 + (row % 3) * 22, 340, 71):
            line((x, y + 1, x, y + 21), fill="#b5ab9c")
    rect((55, 24, 344, 72), timber, edge)
    for x in range(62, 342, 13):
        line((x, 29, x, 70), fill=grain)
        line((x + 1, 30, x + 1, 70), fill="#b99679")
    rect((55, 72, 344, 89), pine, "#697267")
    for x in range(62, 342, 13):
        line((x, 75, x, 86), fill="#758170")
    rect((55, 70, 344, 73), trim, "#947b64")
    rect((55, 88, 344, 92), "#c7ac8c", "#837563")
    rect((54, 22, 345, 29), "#9a7760", edge)
    line((56, 24, 343, 24), fill="#c19e7f")
    # The exposed knee braces tie this wall to the timber roadside facade.
    for post, direction in ((60, 1), (339, -1)):
        brace = [(post, 53), (post, 44), (post + direction * 16, 29),
                 (post + direction * 24, 29)]
        draw.polygon(brace, fill="#a78468", outline="#816953")
        line((post + direction, 45, post + direction * 16, 30), fill="#bc9a7a")
        draw.point((post + direction * 4, 43), fill="#6e604f")
    for x in (54, 338):
        rect((x, 23, x + 7, 93), "#9b7962", edge)
        line((x + 1, 26, x + 1, 89), fill="#c19e80")
        rect((x, 93, x + 5, 230), "#927e69", edge)
        line((x + 2, 94, x + 2, 226), fill=trim)
    for start, end in ((54, 249), (294, 345)):
        rect((start, 217, end, 231), pine, edge)
        rect((start, 216, end, 220), trim, "#93826a")
        line((start + 1, 229, end - 1, 229), fill="#687667")
    # Cutaway of the wide front window. The merchandise sits just inside it.
    rect((77, 215, 160, 228), "#acb9ab", "#776b58")
    for x in (78, 105, 132, 158):
        rect((x, 216, x + 1, 226), trim)
    rect((75, 226, 162, 230), trim, "#95836c")
    rect((250, 218, 293, 231), "#bbac92", edge)
    line((251, 220, 292, 220), fill="#ddd0b5")
    rect((253, 198, 290, 214), "#7d8777", "#5d675c")
    rect((255, 200, 288, 212), outline="#a0a58d")
    for x in range(258, 286, 4):
        line((x, 203, x, 209), fill="#747e6e")
    # Ridge trademark carved into the lintel, in the same amber as the facade.
    plaque = [(141, 25), (154, 25), (164, 20), (175, 25), (188, 25),
              (191, 28), (188, 33), (141, 33), (138, 30)]
    draw.polygon(plaque, fill="#d9bc90", outline=edge)
    line([(150, 30), (157, 26), (161, 29), (167, 24), (178, 30)], fill="#9d6a4b", width=2)
    image.save(HERE / "room.png")


if __name__ == "__main__":
    shell()
