"""Parking bay identification and local wear on the stock concrete wheel stop."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent


def number_sign():
    image = Image.new("RGBA", (15, 21))
    d = ImageDraw.Draw(image)
    d.rectangle((4, 17, 10, 20), fill="#545e53")
    d.line((5, 17, 9, 17), fill="#a7ad99")
    d.rectangle((6, 9, 8, 18), fill="#56695f")
    d.line((7, 10, 7, 17), fill="#a4b19c")
    d.rounded_rectangle((0, 0, 14, 10), 2, fill="#575e54")
    d.rounded_rectangle((1, 1, 13, 9), 1, fill="#d4c4a0")
    d.rectangle((2, 2, 12, 8), fill="#476c66")
    image.save(ROOT / "bay_number.png")


def worn_stop():
    image = Image.open(ROOT / "stop.png").convert("RGBA")
    width = image.width // 4
    for frame in range(4):
        left = frame * width
        tile = image.crop((left, 0, left + width, image.height))
        mask = tile.getchannel("A")
        x0, y0, x1, y1 = mask.getbbox()
        for y in range(y0 + 1, y1 - 1):
            for x in range(x0 + 1, x1 - 1):
                if not mask.getpixel((x, y)):
                    continue
                along = x - x0 if frame < 2 else y - y0
                across = y - y0 if frame < 2 else x - x0
                if 4 <= along <= 8 or 16 <= along <= 21:
                    if (along + 2 * across + frame) % 7 in (1, 2):
                        continue
                    shade = "#b39965" if across > 3 else "#d6bb7a"
                    image.putpixel(
                        (left + x, y), tuple(bytes.fromhex(shade[1:])) + (255,)
                    )
                elif (along, across) in ((12, 3), (13, 3), (14, 4), (10, 5)):
                    image.putpixel((left + x, y), (153, 144, 126, 255))
    image.save(ROOT / "worn_stop.png")


if __name__ == "__main__":
    number_sign()
    worn_stop()
