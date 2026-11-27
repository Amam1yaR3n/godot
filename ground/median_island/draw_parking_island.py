"""Compact end-of-row island with the curb and turf of the town median."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
image = Image.new("RGBA", (22, 66))
d = ImageDraw.Draw(image)
# Each kerb turns into its own end cap. The whole middle crossing is flush.
d.rectangle((1, 21, 20, 44), fill="#d7ceba")
d.line((1, 33, 20, 33), fill="#c8beaa")
for top in (0, 45):
    d.rounded_rectangle((0, top, 21, top + 20), 6, fill="#828779")
    d.rounded_rectangle((1, top + 1, 20, top + 18), 5, fill="#dacfb8")
    d.rounded_rectangle((3, top + 3, 18, top + 16), 4, fill="#9fae80")
    for x, y in ((7, 7), (13, 11), (6, 13)):
        cy = top + y
        d.polygon(
            [
                (x - 3, cy),
                (x - 1, cy - 2),
                (x, cy),
                (x + 2, cy - 3),
                (x + 3, cy - 1),
                (x + 1, cy + 2),
                (x - 2, cy + 2),
            ],
            fill="#75886b",
        )
        d.line((x - 2, cy, x - 1, cy + 1), fill="#b8bd8c")
image.save(ROOT / "parking_island.png")
