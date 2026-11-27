"""Depressions painted on transparent ground, at the island's pixel scale."""
from PIL import Image, ImageDraw
from pixel_drawing import ROOT


def bare_tracks():
    art = Image.new('RGBA', (84, 165))
    pen = ImageDraw.Draw(art)
    # Steps curve away from the towel. Each heel, ball and toe points seaward.
    steps = [(4, 2), (8, 14), (6, 27), (14, 41), (15, 55), (25, 69),
             (28, 82), (39, 96), (42, 108), (54, 120), (56, 132),
             (67, 143), (70, 153), (79, 159)]
    for i, (x, y) in enumerate(steps):
        side = 1 if i % 2 else -1
        depth = 132 if i < 11 else 107
        hollow = (136, 99, 67, depth)
        lit = (253, 224, 179, depth)
        pen.line((x, y, x+1, y+1), fill=hollow, width=2)
        pen.line((x+1+side, y+2, x+2+side, y+3), fill=hollow)
        pen.line((x, y+4, x+3, y+3), fill=hollow, width=2)
        pen.point((x, y+5), fill=lit)
        pen.point((x+2-side, y+6), fill=hollow)
        pen.point((x+2+side, y+5), fill=hollow)
    art.save(ROOT / 'bare_tracks.png')


def bird_tracks():
    art = Image.new('RGBA', (49, 19))
    pen = ImageDraw.Draw(art)
    for x, y in [(2, 16), (8, 12), (14, 14), (21, 9), (28, 11), (34, 6), (43, 4)]:
        ink = (122, 94, 74, 135)
        pen.line((x, y, x+2, y-2), fill=ink)
        pen.line((x, y, x+3, y), fill=ink)
        pen.point((x+2, y+1), fill=ink)
        pen.point((x, y+1), fill=(255, 230, 192, 94))
    art.save(ROOT / 'bird_tracks.png')


def crab_tracks():
    art = Image.new('RGBA', (33, 8))
    pen = ImageDraw.Draw(art)
    for i, (x, y) in enumerate([(1, 5), (5, 5), (9, 4), (14, 4), (18, 3), (23, 2), (27, 2), (30, 1)]):
        ink = (117, 86, 64, 77 + 7*i)
        pen.line((x, y, x+1, y-1), fill=ink)
        pen.point((x+1, y+2), fill=ink)
        if i in (2, 4, 6):
            pen.point((x+2, y+1), fill=ink)
    art.save(ROOT / 'crab_tracks.png')


if __name__ == '__main__':
    bare_tracks()
    bird_tracks()
    crab_tracks()
