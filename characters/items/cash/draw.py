from pathlib import Path

from PIL import Image


rows = [
    "................",
    "################",
    "#mhhlllgglllhhm#",
    "#lmlllgggglllml#",
    "#lllllghgglllll#",
    "#lmlllgggglllml#",
    "#mhhlllgglllhhm#",
    "################",
    "................",
]
palette = {
    ".": "#00000000",
    "#": "#293e35",
    "m": "#78a577",
    "l": "#a8c996",
    "g": "#47775b",
    "h": "#cde3af",
}

image = Image.new("RGBA", (len(rows[0]), len(rows)))
for y, row in enumerate(rows):
    assert len(row) == image.width
    for x, color in enumerate(row):
        image.paste(palette[color], (x, y, x + 1, y + 1))
image.save(Path(__file__).with_name("banknotes.png"))
