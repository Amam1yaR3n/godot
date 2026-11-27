"""Blanket flowers with two-tone rays and chestnut centres."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
im = Image.new("RGBA", (38, 31))
d = ImageDraw.Draw(im)
for x, y in [(15, 6), (7, 14), (27, 12), (18, 19)]:
    d.line([(16, 26), ((x+16)//2, 21), (x, y)], fill="#657354", width=2)
for x, y in [(3, 20), (8, 27), (21, 14), (30, 19), (27, 27)]:
    d.polygon([(16, 26), (x, y), ((x+18)//2, (y+26)//2-3)],
              fill="#96a077", outline="#637655")
d.line([(18, 22), (21, 8), (24, 5)], fill="#6e7857")
d.ellipse((22, 3, 26, 7), fill="#ad7758", outline="#687654")
for x, y in [(15, 7), (7, 15), (28, 12), (18, 20)]:
    for dx, dy in [(-4, 0), (-2, -2), (1, -3), (4, -1), (3, 2), (0, 3), (-3, 2)]:
        cx, cy = x+dx, y+dy
        d.ellipse((cx-2, cy-1, cx+2, cy+1), fill="#c78360", outline="#956444")
        d.point((cx+(1 if dx>0 else -1), cy), fill="#efc378")
    d.ellipse((x-2, y-1, x+2, y+1), fill="#85553e")
    d.point((x-1, y-1), fill="#b8925e")
im.save(HERE/"sprite.png")
shade = Image.new("RGBA", im.size)
ImageDraw.Draw(shade).ellipse((7, 24, 34, 29), fill=(72, 66, 48, 47))
shade.save(HERE/"shadow.png")
