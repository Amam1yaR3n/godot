"""Fit the authored vest layers to the three native police uniform cuts."""
from pathlib import Path
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
BUILDS = ("lean", "stocky", "broad")
# On the 80px player canvas the sleeve-free torso occupies these rectangles.
TORSO = ((19, 27, 61, 72), (19, 27, 61, 72), (26, 27, 52, 72))


def fit(uniform, vest, view):
    left, top, right, bottom = uniform.getbbox()
    source = vest.crop(tuple(v + view * 80 if i % 2 == 0 else v
                             for i, v in enumerate(TORSO[view])))
    layer = Image.new("RGBA", uniform.size)
    layer.paste(source.resize((right-left, bottom-top), Image.Resampling.NEAREST), (left, top))
    layer.putalpha(ImageChops.darker(layer.getchannel("A"), uniform.getchannel("A")))
    return Image.alpha_composite(uniform, layer)


if __name__ == "__main__":
    output = HERE / "armor"
    output.mkdir(exist_ok=True)
    for file in sorted((HERE.parent / "armor").glob("*/vest.png")):
        vest = Image.open(file).convert("RGBA")
        sheet = Image.new("RGBA", (144, 96))
        for row, build in enumerate(BUILDS):
            uniform = Image.open(HERE / build / "fall_parts.png").convert("RGBA")
            for view in range(3):
                x = 48 * view
                shirt = uniform.crop((x, 0, x + 48, 32))
                sheet.paste(fit(shirt, vest, view), (x, row * 32))
        sheet.save(output / (file.parent.name + ".png"))
