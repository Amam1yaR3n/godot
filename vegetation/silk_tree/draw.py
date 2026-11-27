"""A spreading silk tree, with forked limbs visible through feathered crowns."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
im = Image.new("RGBA", (112, 82))
d = ImageDraw.Draw(im)
bark = "#766d60"
d.polygon([(41,72),(44,66),(44,54),(39,48),(21,42),(13,33),(17,32),(25,39),
           (40,43),(47,48),(51,41),(52,31),(47,23),(50,22),(56,31),(56,40),
           (68,34),(78,33),(87,25),(89,27),(81,36),(69,38),(55,48),
           (51,55),(51,66),(55,71),(50,73)], fill="#a18f78",outline=bark)
d.line([(45,66),(46,54),(52,47),(69,36)],fill="#c2af92",width=2)
d.line([(30,43),(28,34),(30,28)],fill=bark,width=3)

def bough(x, y, width, height, lit):
    profile = [(0,9),(3,6),(9,5),(12,2),(21,2),(24,0),(33,1),(36,3),
               (42,3),(45,5),(50,6),(52,9),(48,9),(48,11),(43,10),
               (40,12),(36,11),(34,13),(29,11),(25,12),(21,10),(16,12),
               (14,10),(10,11),(8,9),(4,10),(5,8)]
    def point(a,b):
        return x+a*width//52, y+b*height//13
    d.polygon([point(a,b) for a,b in profile], fill="#758361",outline="#576e58")
    for a,b in [(6,7),(16,5),(23,3),(34,5)]:
        pts=[(a,b),(a+4,b-2),(a+8,b-1),(a+11,b+1),(a+7,b),
             (a+8,b+2),(a+5,b+1),(a+3,b+3),(a+3,b+1)]
        d.polygon([point(i,j) for i,j in pts], fill=lit)

for args in [(17,10,49,20,"#a5ad7a"),(46,8,44,21,"#a2ab77"),
             (30,2,46,18,"#b5b882"),(3,25,43,20,"#a8b079"),
             (36,18,41,17,"#9fa977"),(61,24,41,17,"#b1b77f")]:
    bough(*args)
for x,y in [(17,31),(27,35),(42,14),(53,10),(74,30),(84,28)]:
    d.line([(x-2,y-2),(x,y),(x+3,y-2)],fill="#bd8e83",width=2)
    d.point((x,y-2),fill="#e5b7a2")
im.save(HERE/"sprite.png")
shade = Image.new("RGBA", im.size)
s = ImageDraw.Draw(shade)
for box in [(23,65,65,75),(43,62,88,74),(64,65,106,78),(33,70,76,79)]:
    s.ellipse(box,fill=(67,75,53,48))
s.ellipse((41,68,59,75),fill=(65,66,50,66))
shade.save(HERE/"shadow.png")
