"""Native 32 px tile painting and atlas packing for commercial paving."""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
SIZE = 32


def tile(color=None):
    return Image.new("RGBA", (SIZE, SIZE), color)


def draw(image):
    return ImageDraw.Draw(image)


def turn(image, quarter):
    return image.rotate(-90 * (quarter % 4))


def rotations(image):
    return [turn(image, n) for n in range(4)]


def atlas(name, tiles):
    width = min(8, len(tiles))
    sheet = Image.new(
        "RGBA", (width * SIZE, ((len(tiles) + width - 1) // width) * SIZE)
    )
    for n, image in enumerate(tiles):
        assert image.size == (SIZE, SIZE) and image.getbbox()
        sheet.paste(image, (n % width * SIZE, n // width * SIZE))
    sheet.save(ROOT / (name + ".png"))


def sample(name, index):
    with Image.open(ROOT / (name + ".png")) as sheet:
        cols = sheet.width // SIZE
        x, y = index % cols * SIZE, index // cols * SIZE
        return sheet.crop((x, y, x + SIZE, y + SIZE)).convert("RGBA")
