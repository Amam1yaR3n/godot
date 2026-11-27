"""Two separately liftable cast-iron lids with the town utility cover pattern."""

from pathlib import Path
from PIL import Image, ImageDraw
from draw_tiles import round_cover

canvas = Image.new("RGBA", (64, 32))
for x in (0, 32):
    lid = Image.new("RGBA", (32, 32))
    round_cover(ImageDraw.Draw(lid))
    canvas.paste(lid, (x, 0))
canvas.save(Path(__file__).with_name("paired_covers.png"))
