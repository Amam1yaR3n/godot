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


pad = disc(31, FACE)
d = ImageDraw.Draw(pad)
for x, y, dx, dy in [(31, 5, 0, 3), (31, 57, 0, -3), (5, 31, 3, 0), (57, 31, -3, 0)]:
    d.line((x, y, x + dx, y + dy), fill=EDGE)
pad.save(OUT / "pad.png")
disc(9, (210, 210, 210, 180)).save(OUT / "thumb.png")
button = disc(15, (30, 30, 30, 145))
button.save(OUT / "button.png")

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
aim = Image.new("RGBA", (21, 21))
d = ImageDraw.Draw(aim)
d.ellipse((3, 3, 17, 17), outline=INK, width=2)
for segment in [(10, 0, 10, 5), (10, 15, 10, 20), (0, 10, 5, 10), (15, 10, 20, 10)]:
    d.line(segment, fill=INK, width=2)
d.rectangle((10, 10, 11, 11), fill=INK)
aim.save(OUT / "aim.png")

# Keep the roof meter exactly aligned with the keyboard version.
roof = Image.open(OUT.parent / "vehicle_key.png").convert("RGBA")
d = ImageDraw.Draw(roof)
for x in range(0, roof.width, roof.height):
    d.rectangle((x + 9, 7, x + 18, 20), fill=(0, 0, 0, 0))
    d.polygon([(x + 7, 14), (x + 10, 10), (x + 17, 10), (x + 20, 14),
               (x + 20, 18), (x + 7, 18)], fill=INK, outline=(24, 24, 24, 255))
    d.rectangle((x + 11, 12, x + 16, 13), fill=(56, 56, 56, 255))
    for wheel in (8, 17):
        d.rectangle((x + wheel, 17, x + wheel + 2, 19), fill=(24, 24, 24, 255))
roof.save(OUT / "vehicle_meter.png")
