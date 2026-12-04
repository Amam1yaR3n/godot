"""Draw the roof prompts at 1x. References: art/vehicle_key_concept.png, touch/art/concept.png."""
from math import atan2, pi, tau
from pathlib import Path

from PIL import Image, ImageDraw

SIZE, STEPS = 28, 64
INK, FACE, TRACK, FILL = '#191919', '#eeeeee', '#727272', '#ffffff'
OUT = Path(__file__).parent


def ring(fill):
    image = Image.new('RGBA', (SIZE, SIZE))
    pen = ImageDraw.Draw(image)
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - 13.5, y - 13.5
            radius = dx * dx + dy * dy
            if radius >= 13.7 ** 2:
                continue
            color = (34, 34, 34, 226)
            if radius > 9.3 ** 2:
                color = INK
                if 10.1 ** 2 < radius < 12.8 ** 2:
                    angle = (atan2(dy, dx) + pi / 2) % tau
                    color = FILL if angle < fill * tau else TRACK
            pen.point((x, y), fill=color)
    return image


def symbol(touch, pressed):
    image = Image.new('RGBA', (SIZE, SIZE))
    pen = ImageDraw.Draw(image)
    y = int(pressed)
    if touch:
        body = '#aaaaaa' if pressed else FACE
        pen.polygon([(6, 15+y), (10, 9+y), (17, 9+y), (21, 15+y),
                     (21, 18+y), (6, 18+y)], fill=body, outline=INK)
        pen.rectangle((11, 11+y, 16, 13+y), fill=INK)
        for x in (8, 17):
            pen.rectangle((x, 17+y, x+2, 19+y), fill=INK)
    else:
        pen.rounded_rectangle((7, 6+y, 20, 21), radius=2, fill=INK)
        pen.rounded_rectangle((8, 7+y, 19, 19+y), radius=1,
                              fill=FACE if pressed else '#333333', outline=FACE)
        if not pressed:
            pen.line((9, 20, 18, 20), fill='#878787')
        ink = INK if pressed else FILL
        pen.rectangle((11, 9+y, 12, 17+y), fill=ink)
        for row, end in ((9, 16), (13, 15), (16, 16)):
            pen.rectangle((11, row+y, end, row+y+1), fill=ink)
    return image


def atlas(touch):
    # Prompt, 65 meter steps, two outcomes. Row 1 is the pressed pose.
    sheet = Image.new('RGBA', (SIZE * (STEPS + 4), SIZE * 2))
    for row in range(2):
        icon = symbol(touch, bool(row))
        sheet.paste(icon, (0, row * SIZE))
        for step in range(STEPS + 1):
            image = ring(step / STEPS)
            image.alpha_composite(icon)
            sheet.paste(image, ((step + 1) * SIZE, row * SIZE))
    for column, won in enumerate((True, False), STEPS + 2):
        image = ring(float(won))
        pen = ImageDraw.Draw(image)
        if won:
            pen.line([(8, 14), (12, 18), (20, 10)], fill=FILL, width=3)
        else:
            pen.line([(9, 9), (18, 18)], fill=FACE, width=2)
            pen.line([(18, 9), (9, 18)], fill=FACE, width=2)
        sheet.paste(image, (column * SIZE, 0))
    return sheet


if __name__ == '__main__':
    atlas(False).save(OUT / 'vehicle_key.png')
    atlas(True).save(OUT / 'touch' / 'vehicle_meter.png')
