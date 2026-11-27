"""Eight 11 px navigation arrows, clockwise from east in ground coordinates."""
from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw

size = 11
sheet = Image.new("RGBA", (8*size, size))
for direction in range(8):
    angle = direction*pi/4
    frame = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(frame)
    for profile, color in [
        ([(5,0),(-4,4),(-2,0),(-4,-4)], "#293b3a"),
        ([(3,0),(-2,2),(-1,0),(-2,-2)], "#fff5db"),
    ]:
        points = [(round(5+x*cos(angle)-y*sin(angle)), round(5+x*sin(angle)+y*cos(angle)))
                  for x,y in profile]
        draw.polygon(points, fill=color)
    sheet.paste(frame, (direction*size, 0))
sheet.save(Path(__file__).with_name("arrow.png"))
