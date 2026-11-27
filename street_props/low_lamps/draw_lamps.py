from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def lamp_layers(name, image, glass, shade):
    image.save(HERE / (name + ".png"))
    glow = Image.new("RGBA", image.size)
    g = ImageDraw.Draw(glow)
    g.polygon(glass, fill="#ffe6aa")
    glow.save(HERE / (name + "_glass.png"))
    shadow = Image.new("RGBA", image.size)
    ImageDraw.Draw(shadow).polygon(shade, fill=(70, 62, 68, 54))
    shadow.save(HERE / (name + "_shadow.png"))


def path_light():
    im = Image.new("RGBA", (26, 29))
    d = ImageDraw.Draw(im)
    rim = "#394943"
    d.rounded_rectangle((4, 20, 14, 25), 2, fill=rim)
    d.ellipse((4, 19, 14, 23), fill="#7f897d", outline=rim)
    d.rounded_rectangle((6, 5, 12, 22), 1, fill=rim)
    d.rectangle((7, 10, 11, 20), fill="#616f65")
    d.line((7, 10, 7, 18), fill="#859081")
    d.rectangle((6, 5, 12, 9), fill="#847f69")
    d.rectangle((7, 5, 11, 8), fill="#dfd3a8")
    d.line((7, 6, 8, 6), fill="#f1e7bd")
    d.rounded_rectangle((3, 2, 15, 6), 2, fill=rim)
    d.ellipse((4, 1, 14, 4), fill="#808b7e", outline=rim)
    lamp_layers(
        "path_light",
        im,
        [(7, 7), (11, 7), (11, 8), (7, 8)],
        [(5, 22), (9, 20), (23, 23), (25, 25), (16, 26), (6, 25)],
    )


def courtyard():
    im = Image.new("RGBA", (36, 38))
    d = ImageDraw.Draw(im)
    stone = "#827563"
    d.rounded_rectangle((4, 17, 16, 32), 1, fill=stone)
    d.rectangle((5, 18, 15, 30), fill="#d5c6ab")
    d.line((15, 19, 15, 30), fill="#b9ab94")
    d.rectangle((3, 14, 17, 18), fill=stone)
    d.rectangle((4, 14, 16, 16), fill="#e2d4b8")
    d.rectangle((6, 6, 14, 14), fill="#514f42")
    d.rectangle((7, 7, 13, 12), fill="#d4b887")
    d.line((10, 7, 10, 12), fill="#71694f")
    d.line((7, 10, 13, 10), fill="#9d8c68")
    d.polygon([(4, 7), (5, 5), (9, 2), (10, 0), (11, 2), (15, 5), (16, 7)], fill="#505345")
    d.line((6, 5, 10, 2), fill="#929780")
    d.line((5, 6, 15, 6), fill="#747b69")
    lamp_layers(
        "courtyard",
        im,
        [(7, 7), (13, 7), (13, 12), (7, 12)],
        [(4, 30), (12, 27), (29, 30), (34, 33), (29, 35), (7, 33)],
    )
    glow = Image.open(HERE / "courtyard_glass.png")
    g = ImageDraw.Draw(glow)
    g.line((10, 7, 10, 12), fill=(0, 0, 0, 0))
    g.line((7, 10, 13, 10), fill=(0, 0, 0, 0))
    glow.save(HERE / "courtyard_glass.png")


if __name__ == "__main__":
    path_light()
    courtyard()
