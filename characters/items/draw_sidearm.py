"""Rebuild the factory pistol and its muzzle flash."""
from pathlib import Path
from runpy import run_path

from PIL import Image

# The factory and modular version share one native artwork source.
source = Path(__file__).resolve().parents[2] / "buildings/ridge_arms/workbench/draw_parts.py"
run_path(str(source))["export_factory"]()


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
