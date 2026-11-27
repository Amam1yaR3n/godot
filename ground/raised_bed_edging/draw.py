"""Eight 32 px edge pieces; cut the completed stone loop to keep joints aligned."""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def stone_loop():
    im = Image.new("RGBA", (96, 96))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 95, 95), radius=4, fill="#827564")
    d.rounded_rectangle((1, 1, 94, 93), radius=3, fill="#aa9b81")
    d.rounded_rectangle((1, 1, 94, 90), radius=3, fill="#d4c4a4")
    d.rounded_rectangle((5, 3, 90, 88), radius=2, fill="#807562")
    d.rounded_rectangle((6, 6, 89, 87), radius=1, fill=(0, 0, 0, 0))
    d.line((5, 1, 90, 1), fill="#e6d7b7")
    d.line((5, 90, 90, 90), fill="#eddfbd")
    for x in range(16, 92, 32):
        d.line((x, 0, x, 4), fill="#a99a81")
        d.line((x, 89, x, 94), fill="#a99a81")
    for y in range(15, 89, 32):
        d.line((0, y, 5, y), fill="#a99a81")
        d.line((90, y, 95, y), fill="#a99a81")
    return im


if __name__ == "__main__":
    stone_loop().save(HERE / "edging.png")
