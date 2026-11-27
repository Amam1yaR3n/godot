"""A level strip of sandstone setts that repeats across a gate opening."""
from pathlib import Path

from PIL import Image, ImageDraw

tile = Image.new("RGBA", (32, 32))
draw = ImageDraw.Draw(tile)
draw.rectangle((0, 10, 31, 20), fill="#bcad94")
for x in range(0, 32, 8):
    draw.rectangle((x + 1, 11, x + 7, 12), fill="#d8ccb3")
for x in (0, 16):
    draw.rectangle((x, 14, x + 14, 19), fill="#ddcfb5" if x else "#d7c9af")
    draw.line((x, 14, x + 14, 14), fill="#e5d8bd")
tile.save(Path(__file__).with_name("threshold.png"))
