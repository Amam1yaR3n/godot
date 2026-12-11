"""Street-hatch dispenser, nested kraft cups and press-on lids at shelf scale."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    frame = Image.new("RGBA", (32, 23))
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle((1, 7, 30, 20), 2, fill="#ae8764", outline="#795f4a")
    d.line((3, 8, 28, 8), "#cda680")
    d.rectangle((2, 12, 29, 20), fill="#5e7166")
    d.line((16, 10, 16, 20), "#897357")
    frame.save(HERE / "takeaway_cups.png")

    rail = Image.new("RGBA", (32, 13))
    d = ImageDraw.Draw(rail)
    for x in (0, 29):
        d.rounded_rectangle((x, 0, x+2, 11), 1, fill="#69867c", outline="#49685d")
        d.point((x+1, 1), "#a6b39c")
    d.rectangle((1, 6, 30, 8), fill="#789586", outline="#49685d")
    d.line((2, 6, 29, 6), "#a4b69f")
    d.rectangle((0, 10, 31, 12), fill="#648173", outline="#49685d")
    rail.save(HERE / "takeaway_rail.png")

    # A full cup remains visible if the cups above it are lifted out.
    cup = Image.new("RGBA", (21, 18))
    d = ImageDraw.Draw(cup)
    d.polygon([(1, 4), (19, 4), (17, 14), (16, 16), (13, 17),
               (7, 17), (4, 16), (3, 14)], "#c29262", "#896848")
    d.polygon([(3, 6), (6, 7), (8, 15), (5, 14)], "#d5ad7c")
    d.arc((4, 12, 17, 16), 15, 160, "#a47a52")
    d.ellipse((0, 0, 20, 8), "#f4dfba", "#8a6e53")
    d.ellipse((2, 1, 18, 6), "#bd9775", "#a78463")
    d.arc((3, 2, 17, 6), 0, 170, "#d5b897")
    cup.save(HERE / "kraft_cup.png")
    # The receiving cup hides the inserted cup below the front half of its rim.
    d.rectangle((0, 0, 20, 4), fill=(0, 0, 0, 0))
    d.pieslice((0, 0, 20, 8), 0, 180, fill=(0, 0, 0, 0))
    d.arc((0, 0, 20, 8), 0, 180, fill="#896848", width=2)
    d.arc((1, 0, 19, 7), 0, 180, fill="#ead2a7")
    cup.save(HERE / "kraft_cup_nested.png")

    lid = Image.new("RGBA", (18, 9))
    d = ImageDraw.Draw(lid)
    d.ellipse((0, 2, 17, 8), "#cfbba1", "#9f8972")
    d.ellipse((0, 1, 17, 6), "#ebd7ba", "#ac957b")
    d.ellipse((3, 0, 14, 5), "#e8d5b8", "#b6a084")
    d.arc((4, 1, 13, 4), 180, 300, "#fae9cc")
    d.line((10, 2, 12, 2), "#a68a6d")
    lid.save(HERE / "takeaway_lid.png")


if __name__ == "__main__":
    draw()
