"""Native HUD master. Shape reference: buildings/jewelry/art/diamond_hud.png."""
from pathlib import Path
from PIL import Image, ImageColor

rows = (
    "................",
    "...##########...",
    "..#hhwwwwlllm#..",
    ".#hhwwwwwwlllm#.",
    "#hhhhwwwwwwllll#",
    "#lllmccccccssss#",
    ".#lllmccccssss#.",
    "..#llmccccsss#..",
    "...#llmccsss#...",
    "....#lmccss#....",
    ".....#mccs#.....",
    "......#cc#......",
    ".......##.......",
    "................",
)
colors = {"#": "#314553", "h": "#f4f6ec", "w": "#dce7e8", "l": "#acbac9",
          "m": "#849ead", "c": "#b1d7df", "s": "#8293a9"}
image = Image.new("RGBA", (16, 14))
for y, row in enumerate(rows):
    assert len(row) == image.width
    for x, pixel in enumerate(row):
        if pixel in colors:
            image.putpixel((x, y), ImageColor.getcolor(colors[pixel], "RGBA"))
image.save(Path(__file__).with_name("jewelry_diamond.png"))
