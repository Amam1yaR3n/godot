"""Pack the native street frames from capture_estate_photos.gd for the 4× phone UI."""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BUILDINGS = HERE.parents[1] / "buildings"
# Same order as GarageCatalog.LISTINGS.
PHOTOS = ("single", "quay", "headland", "strand", "orchard", "civic")
PHOTO_SIZE = (528, 444)
COLUMNS = 3


def draw():
    width, height = PHOTO_SIZE
    sheet = Image.new("RGB", (width * COLUMNS, height * 2))
    for index, site in enumerate(PHOTOS):
        with Image.open(BUILDINGS / f"{site}_garage/art/street_day.png") as frame:
            if frame.size != (2304, 1280):
                raise ValueError(f"{site}: expected a 2304×1280 street frame")
            # Fit each roof and threshold. The two shorter garages allow a tighter crop.
            cw, ch = (792, 666) if site in ("single", "strand") else (924, 777)
            left, top = (frame.width - cw) // 2, (frame.height - ch) // 2
            crop = frame.crop((left, top, left + cw, top + ch))
            photo = crop.convert("RGB").resize(PHOTO_SIZE, Image.Resampling.BOX)
            sheet.paste(photo, (index % COLUMNS * width, index // COLUMNS * height))
    sheet.save(HERE / "estate_photos.png", optimize=True)


if __name__ == "__main__":
    draw()
