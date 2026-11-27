"""Hibiscus with a high flowering stem and broad coral trumpets."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

plant = Scenery((41, 35))
d = plant.pen
d.line([(10,23),(14,28),(13,30)],fill="#746049",width=2)
d.line([(25,21),(20,27),(18,29)],fill="#746049",width=2)
d.polygon([(3,22),(4,17),(6,16),(5,12),(9,9),(7,7),(8,5),(12,5),
           (12,2),(16,3),(17,6),(20,5),(22,6),(21,11),(22,13),(26,10),
           (28,10),(28,12),(31,12),(30,16),(33,18),(31,21),(34,24),
           (30,24),(29,27),(26,26),(24,28),(20,26),(17,28),(14,26),
           (11,28),(9,26),(6,27),(7,24),(3,25)],fill="#53694a")
for x,y,dx,dy in [(14,7,-5,-4),(15,8,5,-2),(10,14,-5,2),(12,16,-4,-5),
                   (14,19,5,-3),(8,22,-4,2),(12,23,-3,4),(23,16,4,-5),
                   (26,21,5,1),(25,23,3,4),(19,23,2,4)]:
    d.polygon([(x,y),(x+dx//2,y+dy//2-2),(x+dx,y+dy),
               (x+dx//2,y+dy//2+2)], fill="#90a168" if y<20 else "#788e5f")

def blossom(x,y,small=False):
    radius = 1 if small else 2
    for u,v in [(0,-2),(2,-1),(2,2),(-1,2),(-2,0)]:
        xx = x+u if small else x+round(1.5*u)
        yy = y+v if small else y+round(1.5*v)
        d.ellipse((xx-radius,yy-radius,xx+radius,yy+radius),
                  fill="#d87867" if v<1 else "#c96c5c")
    # The trumpet opens towards its stamen. Two short petal laps meet the throat.
    if not small:
        d.line([(x-4,y-1),(x-2,y),(x-1,y+1)],fill="#a66050")
        d.line([(x+1,y+3),(x+2,y+1),(x+2,y)],fill="#ab6052")
    d.rectangle((x-1,y,x,y+1),fill="#94574a")
    d.point((x-1,y-2),fill="#ec9780")
    d.line((x+1,y-1,x+3,y-3),fill="#eac282")
    d.point((x+3,y-3),fill="#f3d79a")

blossom(12,10,True)
blossom(12,20)
blossom(25,17,True)
plant.ground_shadow([(5,27),(15,24),(29,24),(37,27),(32,30),(14,31),(5,29)],
                    (10,27,22,30))
plant.save(__file__, "#475b43", {"#8b574e": ["#d87867","#c96c5c","#eac282","#f3d79a"],
                                "#63533f": ["#746049"]})
