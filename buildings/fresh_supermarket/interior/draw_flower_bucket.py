"""A galvanised florist's pail and one bunch of black-eyed Susans."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA",(28,37))
d = ImageDraw.Draw(image)
leaf, stem = "#839161", "#637653"
for x,y in [(3,11),(6,4),(13,7),(19,3),(24,9),(17,13),(8,13)]:
    d.line([(13,24),((13+x)//2,y+5),(x,y)],fill=stem)
for points in [[(13,19),(8,16),(5,17),(7,14),(10,14)],[(15,19),(18,14),(21,14),(20,16)],
               [(11,14),(8,11),(6,11),(7,9),(10,10)],[(17,13),(18,8),(20,7),(20,10)]]:
    d.polygon(points,fill=leaf,outline=stem)
for x,y,r in [(4,9,3),(8,5,3),(18,3,3),(24,8,3),(14,7,4),(18,13,3),(8,13,4)]:
    shadow, petal = "#ac8550", "#dbad59"
    d.polygon([(x-r,y-1),(x-2,y-2),(x-1,y-r),(x,y-2),(x+2,y-r),
               (x+2,y-2),(x+r,y-1),(x+2,y+1),(x+2,y+3),(x,y+2),
               (x-2,y+3),(x-2,y+1),(x-r,y+1)],fill=petal,outline=shadow)
    d.line((x-2,y-1,x-1,y-2),fill="#edc776")
    d.ellipse((x-1,y-1,x+1,y+1),fill="#836444")
rim, steel, shaded = "#63756e", "#a3b5aa", "#82988f"
d.polygon([(6,20),(21,20),(19,34),(17,36),(10,36),(8,34)],fill=steel,outline=rim)
d.polygon([(18,22),(20,21),(18,34),(16,35)],fill=shaded)
d.line((9,24,10,31),fill="#c6d1bd")
d.ellipse((5,18,22,22),fill="#899e90",outline=rim)
d.line((7,21,11,22,17,22,21,20),fill="#c8d2bf")
for x in (10,13,16):
    d.line((x,18,x+1,20),fill=stem)
d.line((8,27,11,28,17,28,20,27),fill=rim)
d.line((9,28,12,29,17,29),fill="#b8c4b4")
d.line((10,34,12,35,16,35,18,34),fill="#c5cebc")
image.save(Path(__file__).with_name("flower_bucket.png"))
