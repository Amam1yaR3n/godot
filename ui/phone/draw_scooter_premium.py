"""Draw the Premium card directly at the in-game phone's 122 × 92 resolution."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGB", (122, 92), "#0c0c11")
draw = ImageDraw.Draw(image)
for radius in (95, 61):
    draw.ellipse((139-radius, 82-radius, 139+radius, 82+radius), outline="#292a31", width=15)
draw.rounded_rectangle((0, 0, 121, 91), radius=5, outline="#a4a5ae")

# Continuous parallel strokes give the two-line wordmark its tubular lettering.
glyphs = {
    "s": [(8,0),(3,0),(1,2),(1,4),(3,6),(6,6),(8,8),(8,10),(6,12),(0,12)],
    "c": [(8,1),(6,0),(3,0),(0,3),(0,9),(3,12),(7,12),(9,10)],
    "o": [(3,0),(6,0),(9,3),(9,9),(6,12),(3,12),(0,9),(0,3),(3,0)],
    "t": [(1,-4),(1,9),(4,12),(8,12)],
    "e": [(8,10),(6,12),(3,12),(0,9),(0,3),(3,0),(6,0),(9,3),(9,6),(2,6)],
    "r": [(0,12),(0,5),(2,2),(5,0),(8,0)],
    "b": [(0,-5),(0,9),(3,12),(6,12),(9,9),(9,3),(6,0),(3,0),(0,3)],
}
for word, y in (("scooter",23), ("bros",43)):
    for i, char in enumerate(word):
        x = 20 + i*12
        paths = [glyphs[char]]
        if char == "t":
            paths.append([(1,1),(7,1)])
        for path in paths:
            points = [(x+dx,y+dy) for dx,dy in path]
            draw.line(points, fill="#94eddb", width=3, joint="curve")
            draw.line(points, fill="#23534e", width=1)
draw.line((21,65,101,65), fill="#757780")
draw.line((21,80,101,80), fill="#757780")
image.save(Path(__file__).with_name("scooter_premium.png"))
