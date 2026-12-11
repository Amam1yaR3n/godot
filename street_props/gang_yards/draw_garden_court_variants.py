"""Native courtyard variants of the bocce lane, chalk menu and nursery fittings."""

from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from draw_props import gull

HERE = Path(__file__).resolve().parent


def bocce_lane():
    # The timber cuts follow a north–south lane, with the near rail showing its front edge.
    image = Image.new("RGBA", (58, 144))
    draw = ImageDraw.Draw(image)
    edge, wood, light = "#6e5548", "#ad8562", "#d1ab7c"
    draw.rectangle((1, 2, 56, 141), fill=wood, outline=edge)
    draw.rectangle((5, 6, 52, 134), fill="#dac4a0", outline="#ae916e")
    draw.line((2, 3, 54, 3), fill=light)
    draw.line((2, 5, 2, 137), fill=light)
    draw.line((54, 7, 54, 136), fill="#c89e78")
    draw.line((3, 136, 54, 136), fill=light)
    rng = Random(2895)
    for _ in range(155):
        x, y = rng.randint(7, 47), rng.randint(8, 132)
        draw.line(
            (x, y, x + rng.randint(1, 3), y), fill=rng.choice(["#d2b993", "#e2cdab"])
        )
    for x in (1, 53):
        for y in (2, 47, 91, 136):
            draw.rectangle((x - 1, y - 1, x + 3, y + 4), fill=wood, outline=edge)
            draw.line((x, y, x + 2, y), fill=light)
    for y in (34, 37, 102, 105):
        draw.line((1, y, 4, y), fill="#855c72")
    for x, y, r, color, ink in [
        (24, 27, 3, "#93697d", "#5a445b"),
        (32, 32, 3, "#869789", "#4c615a"),
        (21, 36, 3, "#93697d", "#5a445b"),
        (30, 22, 2, "#eee0b9", "#967c61"),
        (45, 123, 3, "#869789", "#4c615a"),
    ]:
        draw.ellipse((x - r + 1, y - r + 2, x + r + 1, y + r + 1), fill="#bda683")
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=ink)
        draw.point((x - 1, y - 1), fill="#ead7b9")
    image.save(HERE / "garden_bocce.png")


def chalk_score():
    sheet = Image.open(HERE.parent / "nightlife/menu.png").convert("RGBA")
    image = sheet.crop((0, 0, sheet.width // 4, sheet.height))
    draw = ImageDraw.Draw(image)
    draw.rectangle((16, 16, 31, 41), fill="#485e52")
    gull(draw, 17, 17, "#c9b6a0")
    draw.line((16, 26, 31, 26), fill="#829383")
    draw.line((24, 28, 24, 40), fill="#799082")
    for x, y, n, color in [
        (17, 30, 3, "#dab1b5"),
        (26, 30, 2, "#b9d2b1"),
        (17, 36, 2, "#dab1b5"),
        (26, 36, 3, "#b9d2b1"),
    ]:
        for i in range(n):
            draw.line((x + i * 2, y, x + i * 2, y + 3), fill=color)
    image.save(HERE / "garden_score.png")


def potting_apron():
    sheet = Image.open(HERE.parent / "yard_life/PottingBench.png").convert("RGBA")
    image = sheet.crop((0, 0, sheet.width // 4, sheet.height))
    draw = ImageDraw.Draw(image)
    # A patched work apron hangs from the apron rail, the pocket lies over its hem.
    draw.line([(13, 25), (16, 23), (28, 23), (30, 25)], fill="#735463")
    draw.polygon(
        [(14, 25), (29, 25), (30, 36), (28, 38), (14, 37)],
        fill="#a07884",
        outline="#684e60",
    )
    draw.line((15, 26, 28, 26), fill="#c49c9f")
    draw.rectangle((17, 29, 26, 34), fill="#8c677a", outline="#74556b")
    gull(draw, 15, 27, "#dcc2aa")
    image.save(HERE / "nursery_apron.png")


def trellis_ties():
    image = Image.open(HERE.parent / "community_life/BeanTrellis.png").convert("RGBA")
    draw = ImageDraw.Draw(image)
    for x, y in [(33, 7), (59, 7)]:
        draw.line([(x - 2, y), (x + 1, y + 1), (x + 3, y)], fill="#6e5065", width=2)
        draw.line(
            [(x + 1, y + 1), (x + 3, y + 5), (x + 1, y + 8)], fill="#9b7481", width=2
        )
        draw.point((x, y), fill="#ca9b9b")
    image.save(HERE / "nursery_ties.png")


if __name__ == "__main__":
    bocce_lane()
    chalk_score()
    potting_apron()
    trellis_ties()
