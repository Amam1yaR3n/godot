from PIL import Image, ImageDraw
from tile_art import ROOT, atlas, draw, rotations, sample, turn


def join(kind):
    stone = sample("01_promenade", 0)
    with Image.open(ROOT.parent / "harbor_boardwalk.png") as sheet:
        wood = sheet.convert("RGBA").crop((32, 128, 64, 160))
    if kind == "endgrain":
        wood = turn(wood, 1)
    mask = Image.new("1", (32, 32))
    md = ImageDraw.Draw(mask)
    if kind == "corner":
        md.rectangle((0, 0, 16, 16), fill=1)
        seam = [(0, 16), (16, 16), (16, 0)]
    else:
        md.rectangle((0, 0, 31, 15), fill=1)
        seam = [(0, 16), (31, 16)]
    stone.paste(wood, (0, 0), mask)
    p = draw(stone)
    p.line(seam, fill="#807c6a", width=3)
    p.line(seam, fill="#b4a388")
    p.point((5, 16), fill="#e2cfab")
    if kind != "corner":
        p.point((26, 16), fill="#e2cfab")
    if kind == "narrow":
        p.rectangle((0, 0, 3, 15), fill="#bc9c73")
        p.rectangle((28, 0, 31, 15), fill="#bc9c73")
    return stone


tiles = [
    v for k in ("parallel", "endgrain", "corner", "narrow") for v in rotations(join(k))
]
atlas("09_boardwalk_join", tiles)
