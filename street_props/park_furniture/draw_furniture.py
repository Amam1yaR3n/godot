from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def short_bench():
    im = Image.new("RGBA", (43, 21))
    d = ImageDraw.Draw(im)
    for x in (5, 34):
        d.line([(x + 2, 8), (x, 12), (x, 18)], fill="#46504a", width=3)
        d.line((x, 12, x, 17), fill="#80877b")
        d.line((x + 3, 8, x + 3, 14), fill="#51584f", width=2)
        d.line((x - 2, 18, x + 1, 18), fill="#424d46")
    for i in range(3):
        y = 1 + i * 3
        d.rounded_rectangle((1, y, 41, y + 3), 1, fill="#765641")
        d.line((2, y + 1, 40, y + 1), fill=("#cb9e70", "#c4986d", "#ce9f70")[i])
        d.line((2, y + 2, 40, y + 2), fill="#b88b63")
        if i:
            d.line((2, y, 40, y), fill="#a27c5b")
    im.save(HERE / "short_bench.png")


def picnic():
    im = Image.new("RGBA", (73, 45))
    d = ImageDraw.Draw(im)

    def plank(x, y, w, h):
        d.rounded_rectangle((x, y, x + w - 1, y + h - 1), 1, fill="#785b45")
        d.rectangle((x + 1, y + 1, x + w - 2, y + h - 3), fill="#cda375")
        d.line((x + 2, y + 1, x + w - 3, y + 1), fill="#ddba8b")
        d.line((x + 2, y + h - 2, x + w - 3, y + h - 2), fill="#ae805c")

    plank(4, 1, 65, 5)
    for x, lean in [(14, -1), (58, 1)]:
        for start, delta in [(x + lean * 3, -lean * 8), (x - lean * 3, lean * 9)]:
            d.line((start, 12, start + delta, 40), fill="#735c48", width=5)
            d.line((start, 12, start + delta, 39), fill="#ab8c6c", width=3)
    d.rectangle((10, 25, 62, 28), fill="#86694f")
    d.rounded_rectangle((1, 6, 71, 22), 1, fill="#765c48")
    for j in range(3):
        y = 7 + 4 * j
        d.rectangle((2, y, 70, y + 3), fill="#cba173")
        d.line((2, y, 70, y), fill="#d9b68b")
        d.point((12, y + 2), fill="#99846a")
        d.point((60, y + 2), fill="#99846a")
    d.rectangle((2, 19, 70, 20), fill="#b38b67")
    plank(0, 30, 73, 7)
    im.save(HERE / "picnic.png")


def fountain():
    im = Image.new("RGBA", (21, 29))
    d = ImageDraw.Draw(im)
    edge = "#4c5859"
    d.rounded_rectangle((4, 22, 16, 26), 2, fill=edge)
    d.line((6, 23, 14, 23), fill="#90a09e")
    d.rectangle((7, 9, 13, 24), fill=edge)
    d.rectangle((8, 10, 12, 23), fill="#6e858a")
    d.line((8, 12, 8, 21), fill="#94a4a2")
    d.ellipse((0, 5, 20, 13), fill="#758383", outline=edge)
    d.ellipse((0, 3, 20, 10), fill="#d0cfc1", outline=edge)
    d.ellipse((3, 5, 17, 9), fill="#a7aaa2", outline="#97a19a")
    d.line((8, 8, 10, 8), fill="#697574")
    d.line([(8, 4), (8, 2), (10, 1), (12, 2), (12, 5)], fill=edge, width=2)
    d.line((9, 2, 11, 2), fill="#cfcdc0")
    d.point((15, 4), fill="#707d79")
    im.save(HERE / "fountain.png")


if __name__ == "__main__":
    short_bench()
    picnic()
    fountain()
