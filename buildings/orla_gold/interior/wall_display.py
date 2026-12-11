"""Velvet sample board and independently hung pendants, drawn at shop scale."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im = Image.new("RGBA", (79, 37))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 4), (3, 0), (75, 0), (78, 3), (78, 34),
               (76, 36), (2, 36), (0, 34)], fill="#c3a16e", outline="#806748")
    d.line((3, 2, 75, 2), fill="#efd7a1")
    d.rounded_rectangle((3, 4, 75, 33), 2, fill="#955f5c", outline="#8d704e")
    d.line((5, 32, 73, 32), fill="#ab7870")
    for x in (9,21,33,45,57,69):
        d.line((x, 6, x+1, 6), fill="#ead2a1")
        d.point((x, 7), fill="#74583f")
    im.save(HERE/"chain_board.png")
    for key, gem in (("gold_pendant", "#e0bd78"), ("stone_pendant", "#8cab92")):
        chain = Image.new("RGBA", (13, 24))
        d = ImageDraw.Draw(chain)
        points=[(6, 0), (2, 4), (1, 8), (2, 12), (5, 17), (7, 17),
                (10, 12), (11, 8), (10, 4), (6, 0)]
        d.line(points, fill="#c7a369")
        for x,y in ((4,2),(1,7),(3,13),(10,10),(9,3)):
            d.point((x, y), fill="#f2d9a2")
        d.polygon([(6, 16),(9,19),(8,22),(5,23),(3,20)], fill=gem, outline="#a88554")
        d.point((5, 19), fill="#f3d9a1")
        chain.save(HERE/(key+".png"))


if __name__ == "__main__":
    draw()
