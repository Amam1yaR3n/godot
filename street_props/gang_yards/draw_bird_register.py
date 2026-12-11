"""Draw the public bird log at map scale from art/bird_register_concept.png."""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def register():
    image = Image.new("RGBA", (60, 57))
    d = ImageDraw.Draw(image)
    ink, timber, cut = "#584d45", "#99816c", "#b79c80"
    for x in (9, 46):
        d.rectangle((x, 12, x + 5, 55), fill=timber, outline=ink)
        d.line((x + 1, 42, x + 1, 53), fill=cut)
        d.line((x + 4, 43, x + 4, 49), fill="#806b60")
    d.rectangle((6, 8, 53, 40), fill=timber, outline=ink)
    d.rectangle((9, 12, 50, 36), fill="#857260", outline="#6e5b50")
    paper = [
        (11, 13),
        (48, 13),
        (49, 14),
        (49, 32),
        (46, 35),
        (11, 35),
        (10, 33),
        (10, 15),
    ]
    d.polygon(paper, fill="#e0cda1", outline="#a98e6e")
    d.line([(46, 34), (46, 32), (48, 32)], fill="#b69c78")
    for x in (12, 46):
        d.point((x, 15), fill=ink)
    bird = "#7b6467"
    d.polygon(
        [
            (13, 27),
            (17, 24),
            (20, 23),
            (21, 20),
            (21, 18),
            (23, 17),
            (25, 18),
            (25, 20),
            (23, 20),
            (22, 25),
            (19, 27),
            (15, 28),
        ],
        fill=bird,
    )
    d.line((25, 19, 28, 20), fill=bird)
    for x in (18, 21):
        d.line([(x, 27), (x - 1, 30), (x - 1, 32), (x + 1, 32)], fill=bird)
    d.line((15, 33, 23, 33), fill="#c2ad86")
    d.line((30, 17, 30, 32), fill="#bca584")
    for y, marks in ((19, 5), (24, 3), (29, 4)):
        for i in range(marks):
            d.line((33 + i * 2, y, 33 + i * 2, y + 2), fill="#896a79")
        if marks >= 4:
            d.line((32, y + 2, 39, y), fill="#80616e")
    hood = [(6, 1), (53, 1), (58, 8), (58, 11), (1, 11), (1, 8)]
    d.polygon(hood, fill="#909c7e", outline="#506055")
    d.line((7, 2, 52, 2), fill="#b9bd9b")
    d.line((2, 9, 56, 9), fill="#6d7d68")
    for x in (17, 41):
        d.line((x, 2, x - 1, 7), fill="#78866f")
    d.rectangle((4, 38, 55, 41), fill=cut, outline=ink)
    d.line((6, 38, 51, 38), fill="#c5ad8d")
    d.line((33, 37, 42, 37), fill="#795869")
    d.line((34, 36, 40, 36), fill="#b8937c")
    # A purple strip tied round the right post hangs clear of the paper.
    d.line((46, 45, 51, 44), fill="#775771", width=2)
    d.polygon(
        [(49, 45), (52, 45), (55, 49), (52, 48), (51, 51)],
        fill="#926c7e",
        outline="#735768",
    )
    image.save(HERE / "bird_register.png")


if __name__ == "__main__":
    register()
