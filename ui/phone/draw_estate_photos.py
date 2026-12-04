"""Frame the existing in-game garage photographs for the phone listing."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BUILDINGS = HERE.parents[1] / "buildings"
# Catalogue order. Crop away all street HUD and keep the entrance in frame.
PHOTOS = [
    ("single_garage", "street_day", (390, 65, 1250, 787)),
    ("quay_garage", "street_day", (360, 10, 1290, 790)),
    ("wave_garage", "back_in_game", (0, 64, 361, 367)),
    ("strand_garage", "street_day", (348, 18, 1298, 816)),
]


def draw():
    size = (264, 222)
    sheet = Image.new("RGB", (size[0] * len(PHOTOS), size[1]))
    for i, (building, photo, crop) in enumerate(PHOTOS):
        with Image.open(BUILDINGS / building / "art" / (photo + ".png")) as source:
            shot = source.crop(crop).resize(size, Image.Resampling.NEAREST)
            sheet.paste(shot, (i * size[0], 0))
    sheet.save(HERE / "estate_photos.png", optimize=True)


if __name__ == "__main__":
    draw()
