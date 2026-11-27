"""Bake one approved swimwear pattern onto the wardrobe body silhouettes."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
# Same indices as build_parts.py. Bare torso uses the resident's own skin dyes.
INK, CLOTH, LIGHT, SHADE, TRIM, TRIM_DARK = range(1, 7)
SKIN_INK, SKIN, SKIN_SHADE = 10, 11, 12


def halter(view):
    im = Image.new('L', (33, 33), SKIN)
    d = ImageDraw.Draw(im)
    # High waist with curved leg openings and a narrow binding.
    d.polygon([(0, 22), (32, 22), (32, 26), (26, 27), (21, 32),
               (10, 32), (6, 28), (0, 26)], fill=CLOTH)
    d.line([(0, 22), (9, 23), (23, 23), (32, 22)], fill=TRIM)
    if view == 'front':
        for flip in (False, True):
            def pts(points):
                return [(32-x if flip else x, y) for x, y in points]
            d.line(pts([(12, 0), (9, 6), (6, 10)]), fill=TRIM, width=3)
            d.polygon(pts([(0, 12), (6, 8), (10, 8), (15, 12), (16, 14),
                           (11, 16), (2, 16), (0, 15)]), fill=CLOTH)
        d.rectangle((15, 12, 17, 14), fill=SHADE)
    elif view == 'back':
        d.line([(13, 1), (16, 3), (19, 1)], fill=TRIM)
        d.rectangle((0, 12, 32, 14), fill=TRIM)
        d.line((0, 15, 32, 15), fill=SHADE)
    else:
        d.line([(13, 1), (19, 3), (27, 9)], fill=TRIM, width=3)
        d.rectangle((0, 13, 25, 15), fill=TRIM)
        d.polygon([(20, 12), (27, 8), (32, 11), (32, 16), (22, 16)], fill=CLOTH)
    return np.asarray(im)


def striped(view):
    im = Image.new('L', (33, 33), SKIN)
    d = ImageDraw.Draw(im)
    if view == 'back':
        top = [(0, 11), (9, 10), (13, 6), (9, 0), (13, 0), (16, 4),
               (19, 0), (23, 0), (19, 6), (23, 10), (32, 11)]
    elif view == 'side':
        top = [(0, 9), (9, 11), (15, 9), (18, 1), (23, 1), (22, 9), (32, 8)]
    else:
        top = [(0, 10), (6, 8), (7, 0), (11, 0), (11, 7), (21, 7),
               (21, 0), (25, 0), (26, 8), (32, 10)]
    d.polygon([*top, (32, 17), (0, 17)], fill=CLOTH)
    d.rectangle((0, 11, 32, 14), fill=TRIM)
    d.line((0, 17, 32, 17), fill=INK)
    d.rectangle((0, 23, 32, 32), fill=CLOTH)
    d.rectangle((0, 23, 32, 24), fill=TRIM)
    if view != 'side':
        d.line([(15, 32), (16, 29), (17, 32)], fill=SHADE)
    return np.asarray(im)


def one_piece(view):
    im = Image.new('L', (33, 33), SKIN)
    d = ImageDraw.Draw(im)
    if view == 'side':
        neck = [(0, 12), (9, 10), (16, 1), (21, 1), (24, 6), (32, 8)]
        panels = [[(0, 14), (8, 16), (15, 21), (13, 24), (0, 30),
                   (0, 26), (7, 22), (5, 19)]]
    else:
        dip = 14 if view == 'back' else 8
        neck = [(0, 10), (5, 6), (6, 0), (10, 0), (11, dip-3),
                (14, dip), (19, dip), (22, dip-3), (22, 0), (26, 0),
                (27, 6), (32, 10)]
        panel = [(0, 13), (3, 15), (7, 20), (7, 23),
                 (1, 29), (0, 29), (3, 22)]
        panels = [panel, [(32-x, y) for x, y in panel]]
    d.polygon([*neck, (32, 32), (0, 32)], fill=CLOTH)
    for panel in panels:
        d.polygon(panel, fill=TRIM)
    return np.asarray(im)


def shorts(view):
    im = Image.new('L', (33, 33), SKIN)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 18, 32, 32), fill=CLOTH)
    d.rectangle((0, 18, 32, 20), fill=TRIM)
    if view == 'front':
        d.line([(13, 24), (15, 21), (17, 21), (19, 24)], fill=TRIM)
    for stripe in ([15] if view == 'side' else [3, 28]):
        d.rectangle((stripe, 21, stripe+1, 31), fill=TRIM)
    if view != 'side':
        d.line((16, 30, 16, 32), fill=SHADE)
    return np.asarray(im)


def fit(mask, pattern):
    h, w = mask.shape
    pixels = np.zeros((h, w), dtype=np.uint8)
    for y, row in enumerate(mask):
        xs = np.flatnonzero(row)
        v = y / (h-1)
        # Pull in the waist of the existing shape, leaving the hips and shoulders.
        inset = round(len(xs)*0.085*max(0, 1-abs(v-0.58)/0.30))
        left, right = xs[0]+inset, xs[-1]-inset
        for x in range(left, right+1):
            u = (x-left)/max(1, right-left)
            dye = pattern[round(v*32), round(u*32)]
            if u > 0.78 and dye in (SKIN, CLOTH, TRIM):
                dye = {SKIN: SKIN_SHADE, CLOTH: SHADE, TRIM: TRIM_DARK}[dye]
            elif dye == CLOTH and u < 0.2 and v < 0.9:
                dye = LIGHT
            pixels[y, x] = dye
    mask = pixels != 0
    padded = np.pad(mask, 1)
    edge = mask & ~(padded[1:-1,:-2] & padded[1:-1,2:] & padded[:-2,1:-1] & padded[2:,1:-1])
    pixels[edge] = np.where(pixels[edge] >= SKIN_INK, SKIN_INK, INK)
    return Image.fromarray(pixels)


PATTERNS = {'halter': halter, 'striped': striped, 'one_piece': one_piece, 'shorts': shorts}


def build(style):
    parts = json.loads((ROOT/'parts.json').read_text())['parts']
    shirts = np.asarray(Image.open(ROOT/'shirts.png'))
    atlas = Image.new('L', (48*len(parts), 96))
    for row, view in enumerate(('front', 'back', 'side')):
        pattern = PATTERNS[style](view)
        for i, part in enumerate(parts):
            y = (3*i+row)*32
            mask = shirts[y:y+part['height'][row], i*48:(i+1)*48] != 0
            atlas.paste(fit(mask, pattern), (i*48, row*32))
    atlas.save(ROOT/f'swim_{style}.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('style', choices=PATTERNS)
    build(parser.parse_args().style)
