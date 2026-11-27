"""Right-facing held prop, grip at (4, 8). Reference: art/sidearm_concept.png."""
from pathlib import Path

from PIL import Image, ImageDraw

# The opening under the slide sits ahead of the fingers on the shared rig.
rows = [
    "....oo...........oo.",
    "...ooooooooooooooooo",
    "..olllllsmmlllllllmo",
    "..ommsmssddmmmmmmmmo",
    "..ossssssmmmmmmmmmso",
    ".osmmmsssssssssoooo.",
    "..omggooooosooo.....",
    "...oggo..s...o......",
    "..owggo..ss..o......",
    "..owggo.....oo......",
    ".owgggooooooo.......",
    ".owgggo.............",
    "owgggo..............",
    "oddddo..............",
    ".oooo...............",
]
colors = {
    "o": "#514d50",  # Outline
    "l": "#d6d7ce", "m": "#9aa7aa", "s": "#75838c",  # Brushed steel
    "d": "#626970", "w": "#998c7d", "g": "#756b65",  # Grip panel
}
sprite = Image.new("RGBA", (len(rows[0]), len(rows)))
for y, row in enumerate(rows):
    assert len(row) == sprite.width, f"Uneven pistol sprite row {y}"
    for x, pixel in enumerate(row):
        if pixel != ".":
            sprite.putpixel((x, y), (*bytes.fromhex(colors[pixel][1:]), 255))
sprite.save(Path(__file__).with_name("sidearm.png"))

# The last two rows are the floorplate. The tucked-away upper rows follow
# the slight rake of the grip and are exposed as the left hand withdraws it.
magazine = Image.new("RGBA", (8, 11))
mag_rows = ["...oooo.", "...olmoo", "..oommso", "..olmsso", "..ommsso",
            ".oommso.", ".olmsso.", ".ommsso.", ".ommsso."]
for y, row in enumerate(mag_rows):
    for x, pixel in enumerate(row):
        if pixel != ".":
            magazine.putpixel((x, y), (*bytes.fromhex(colors[pixel][1:]), 255))
magazine.paste(sprite.crop((0, 13, 8, 15)), (0, 9))
magazine.save(Path(__file__).with_name("sidearm_magazine.png"))
empty = sprite.copy()
empty.paste((0, 0, 0, 0), (0, 13, 8, 15))
ImageDraw.Draw(empty).line((1, 12, 4, 12), fill=colors["o"])
empty.save(Path(__file__).with_name("sidearm_empty.png"))


# Three muzzle-anchored poses on a chunky grid matching the street tiles.
# The dark orange edge keeps the burst readable against both brick and sand.
flash_colors = {"r": "#c9582c", "o": "#ff9634", "g": "#ffce52", "w": "#fffce0"}
flash_poses = [
    [
        "....r...........",
        "....or.....oo...",
        ".....go...og....",
        "...r.ggo.gg.....",
        ".rooogwggg..oor.",
        "..gggwwwwggoor..",
        "ogwwwwwwwwgggggo",
        ".ogggwwwggggo...",
        "...oggwggor.....",
        "..roo.gg.oo.....",
        "..r....go.oor...",
        "........or......",
        ".........r......",
    ],
    [
        ".............oo.",
        ".....ro.....go..",
        "......g.........",
        "..........oo....",
        "......og.go.....",
        "...ooogggg......",
        "ogwwwwwggggor...",
        "..oggggggo......",
        ".....ogo........",
        "......ro...og...",
        "...o........or..",
        ".............r..",
        "................",
    ],
    [
        "..............or",
        ".............g..",
        ".......o........",
        "................",
        "................",
        "................",
        ".............go.",
        "................",
        "................",
        "................",
        "................",
        "....o........gr.",
        "..............o.",
    ],
]
flash = Image.new("RGBA", (16 * len(flash_poses), 13))
for pose, rows in enumerate(flash_poses):
    for y, row in enumerate(rows):
        for x, pixel in enumerate(row):
            if pixel != ".":
                flash.putpixel((pose * 16 + x, y), (*bytes.fromhex(flash_colors[pixel][1:]), 255))
flash.resize((96, 26), Image.Resampling.NEAREST).save(Path(__file__).with_name("muzzle_flash.png"))
