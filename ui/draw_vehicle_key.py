"""Native-pixel E and radial meter. Design reference: art/vehicle_key_concept.png."""
from math import atan2, pi, tau
from pathlib import Path

from PIL import Image, ImageDraw

WIDTH, HEIGHT = 28, 28
STEPS = 64
INK, FACE, TRACK, FILL = '#161616', '#ffffff', '#686868', '#ffffff'


def letter(image):
    pen = ImageDraw.Draw(image)
    strokes = [(10, 8, 11, 19), (10, 8, 17, 9),
               (10, 13, 15, 14), (10, 18, 17, 19)]
    for left, top, right, bottom in strokes:
        pen.rectangle((left-1, top-1, right+1, bottom+1), fill=INK)
    for rect in strokes:
        pen.rectangle(rect, fill=FACE)


def frame(fill=None):
    image = Image.new('RGBA', (WIDTH, HEIGHT))
    letter(image)
    if fill is None:
        return image
    pen = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            dx, dy = x-13.5, y-13.5
            radius_squared = dx*dx + dy*dy
            if not 9.3**2 < radius_squared < 13.7**2:
                continue
            color = INK
            if 10.3**2 < radius_squared < 12.7**2:
                angle = (atan2(dy, dx) + pi/2) % tau
                color = FILL if angle < fill*tau else TRACK
            pen.point((x, y), fill=color)
    return image


if __name__ == '__main__':
    atlas = Image.new('RGBA', (WIDTH * (STEPS+2), HEIGHT))
    atlas.paste(frame(), (0, 0))
    for step in range(STEPS+1):
        atlas.paste(frame(step/STEPS), ((step+1)*WIDTH, 0))
    atlas.save(Path(__file__).with_name('vehicle_key.png'))
