"""Draw the touch HUD at its native logical resolution. Design reference: art/concept.png."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent
EDGE = (234, 234, 234, 178)
SHADOW = (25, 25, 25, 150)
FACE = (30, 30, 30, 95)
INK = (244, 244, 244, 228)


def disc(radius, fill):
    size = radius * 2 + 1
    image = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(image)
    draw.ellipse((0, 0, size - 1, size - 1), fill=fill, outline=SHADOW)
    draw.ellipse((1, 1, size - 2, size - 2), outline=EDGE)
    return image


radius = 42
pad = disc(radius, FACE)
d = ImageDraw.Draw(pad)
for x, y, dx, dy in [(42, 5, 0, 4), (42, 79, 0, -4), (5, 42, 4, 0), (79, 42, -4, 0)]:
    d.line((x, y, x + dx, y + dy), fill=EDGE)
pad.save(OUT / "pad.png")

# The dark keyline keeps each dash readable over both roads and pale pavement.
ring_radius = 56
ring_edge = ring_radius * 2 + 2
ring = Image.new("RGBA", (ring_edge + 1, ring_edge + 1))
ring_draw = ImageDraw.Draw(ring)
for i in range(16):
    angle = i * 22.5
    ring_draw.arc((0, 0, ring_edge, ring_edge), angle - 8, angle + 8,
                  fill=(24, 24, 24, 205), width=3)
    ring_draw.arc((1, 1, ring_edge - 1, ring_edge - 1), angle - 7, angle + 7,
                  fill=(246, 246, 246, 230), width=1)
ring.save(OUT / "sprint_ring.png")

disc(13, (210, 210, 210, 180)).save(OUT / "thumb.png")
button = disc(15, (30, 30, 30, 145))
button.save(OUT / "button.png")
disc(15, (137, 57, 38, 145)).save(OUT / "cancel_throw.png")
disc(21, (30, 30, 30, 145)).save(OUT / "fire_button.png")

# Curled fingers face up-right. The crossing thumb is articulated inside the palm.
d = ImageDraw.Draw(button)
d.polygon([(7,16),(9,13),(10,12),(12,8),(14,8),(15,10),(16,7),
           (18,8),(18,11),(20,9),(22,10),(21,13),(23,12),(24,14),
           (21,19),(18,21),(16,24),(10,22),(11,20)], fill=INK)
d.line([(10,13),(13,12),(17,15),(15,17),(12,16)], fill=SHADOW)
d.line([(15,10),(13,13)], fill=SHADOW)
d.line([(18,11),(16,14)], fill=SHADOW)
d.line([(21,13),(18,16)], fill=SHADOW)
button.save(OUT / "punch.png")

# Isolate the rightmost loose round from the existing gun-counter pixel art.
counter_art = OUT.parents[1] / "buildings/ridge_arms/workbench/ammo/pistol.png"
with Image.open(counter_art) as pistol:
    pistol.crop((97, 42, 118, 79)).save(OUT / "aim.png")
