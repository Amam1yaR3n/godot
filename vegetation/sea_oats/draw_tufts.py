"""Native sea-oat growth and wind profiles. The light stays northwest in either wind."""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).parent
WIDTH, HEIGHT, FOOT = 46, 44, 41
INK = "#5c7054"


def blades(draw, lean, tips):
    for index, (root, tip_x, tip_y) in enumerate(tips):
        start = WIDTH // 2 + lean * root
        end = WIDTH // 2 + lean * tip_x
        knee = (round(start * 0.53 + end * 0.47), FOOT - round(tip_y * 0.77))
        draw.polygon([(start - 1, FOOT), (knee[0] - 1, knee[1]), (end, FOOT - tip_y),
                      (knee[0] + 2, knee[1] + 1), (start + 2, FOOT)],
                     fill=("#8b9b74", "#97a67b", "#7f936a")[index % 3], outline=INK)
        draw.line((min(knee[0] + 1, max(start, end)), knee[1] + 2,
                   start, FOOT - 2), fill="#a4af82")


def render(name, tips, panicles=None):
    atlas = Image.new("RGBA", (WIDTH * 2, HEIGHT))
    for index, lean in enumerate((1, -1)):
        image = Image.new("RGBA", (WIDTH, HEIGHT))
        d = ImageDraw.Draw(image)
        if panicles:
            panicles(d, lean)
        blades(d, lean, tips)
        atlas.paste(image, (index * WIDTH, 0))
    atlas.save(OUT / (name + ".png"))


def short_tuft():
    render("short_tuft", [(-3, -6, 8), (-1, 1, 12), (0, 8, 14),
                          (1, 13, 10), (2, 9, 7), (-2, -8, 5), (3, 11, 4)])


def medium_tuft():
    render("medium_tuft", [(-3, -10, 10), (-4, -7, 17), (-2, 0, 22),
                           (-1, 8, 25), (0, 14, 21), (2, 17, 14), (3, 13, 11),
                           (-2, -9, 6), (2, 9, 14), (4, 14, 6)])


def tall_tuft():
    def panicles(draw, lean):
        for points in (((-2, 0), (0, 15), (3, 29), (8, 36), (14, 39), (18, 38)),
                       ((2, 0), (6, 14), (11, 23), (16, 28), (20, 29))):
            projected = [(WIDTH // 2 + lean * x, FOOT - y) for x, y in points]
            draw.line(projected, fill="#786d50")
            for x, y in projected[-3:]:
                draw.line((x, y, x, y + 2), fill="#827454")
                grain = [(x, y + 1), (x + 2 * lean, y + 2),
                         (x + 3 * lean, y + 7), (x, y + 5)]
                draw.polygon(grain, fill="#c5a56c", outline="#897450")
                draw.point((min(x + lean, x), y + 3), fill="#ddc48c")
    render("tall_tuft", [(-3, -9, 11), (-3, -5, 19), (-1, 3, 23),
                         (1, 14, 18), (3, 17, 12), (-3, -10, 7),
                         (0, 10, 12), (3, 15, 6)], panicles)


if __name__ == "__main__":
    short_tuft()
    medium_tuft()
    tall_tuft()
