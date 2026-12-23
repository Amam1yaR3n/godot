"""Paint parked residential variants on the existing native vehicle animation sheets."""
from pathlib import Path

from PIL import Image, ImageColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def paint(model, kind, colors):
    directory = ROOT / "vehicles" / model
    sheet = directory / "rolling.png"
    source = Image.open(sheet if sheet.exists() else directory / "art" / "rolling.png").convert("RGBA")
    mapping = {ImageColor.getrgb(a): ImageColor.getrgb(b) for a, b in colors.items()}
    source.putdata([(*mapping.get(pixel[:3], pixel[:3]), pixel[3]) for pixel in source.getdata()])
    source.save(HERE / f"{kind}.png")


if __name__ == "__main__":
    paint("compact_sedan", "YardCoralSedan", {
        "#8b9ea7": "#ad8270", "#acbabe": "#d4ad8c",
        "#677e89": "#946f62", "#52636d": "#70564e", "#657c84": "#516674",
    })
    paint("compact_sedan", "YardCompactSedan", {
        "#677e89": "#707e71", "#8b9ea7": "#99a389", "#acbabe": "#bcc3a3",
        "#657c84": "#566558", "#52636d": "#48564e",
    })
