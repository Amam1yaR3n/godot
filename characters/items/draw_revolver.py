"""Right-facing revolver. Design reference: art/revolver_concept.png."""
from pathlib import Path

from PIL import Image


# Grip at (5, 11), barrel ends at (25, 4).
rows = [
    ".........oooooo..........",
    "...oo...ollllllo......oo.",
    "...oso.olccccccoooooooooo",
    "....oooshhhcccslllllllllo",
    ".....osshhccccssmmmmmmmmo",
    "....ollscddddcssoooooooo.",
    "....ommsccccccso.........",
    "...owwbossssssso.........",
    "...owbbmooooooo..........",
    "..owbbbso.s..o...........",
    "..owbbbo..o..o...........",
    ".owbbbo.o...o............",
    ".owbbro..ooo.............",
    "obbbrro..................",
    "obrrro...................",
    ".ooooo...................",
]
palette = {
    "o": "#554e51",  # Warm outline
    "l": "#e9ded0", "m": "#aaa39f",  # Silver frame
    "h": "#c0cbd0", "c": "#8997a4", "s": "#657380", "d": "#545762",
    "w": "#cb946e", "b": "#a56c50", "r": "#835b4c",
}

sprite = Image.new("RGBA", (len(rows[0]), len(rows)))
for y, row in enumerate(rows):
    assert len(row) == sprite.width
    for x, pixel in enumerate(row):
        if pixel != ".":
            sprite.putpixel((x, y), (*bytes.fromhex(palette[pixel][1:]), 255))
sprite.save(Path(__file__).with_name("revolver.png"))
