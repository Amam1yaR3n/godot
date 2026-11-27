"""Hinged cycle shop board with a hand-lettered bicycle silhouette."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

sign = Scenery((37, 36))
d = sign.pen
edge, wood, honey, light = "#6c5645","#ac8159","#c59967","#dec09a"
for leg in [[(5,5),(8,5),(5,25),(1,25)],[(20,5),(22,5),(27,24),(24,25)]]:
    d.polygon(leg, fill="#927052",outline=edge)
d.polygon([(6,4),(22,4),(25,31),(22,31),(21,27),(7,27),(6,31),(3,31)],
          fill=honey,outline=edge)
d.polygon([(8,6),(20,6),(21,24),(7,24)],fill="#425e59",outline="#4c5548")
d.line((8,25,21,25),fill=wood)
d.line([(4,29),(5,20),(5,14)],fill=light)
d.rounded_rectangle((5,2,23,6),radius=1,fill=wood,outline=edge)
d.line((7,3,21,3),fill=light)
chalk = "#f2e6c8"
for x in (10,18):
    d.ellipse((x-2,16,x+2,20),outline=chalk)
d.line([(10,18),(12,14),(14,18),(17,14),(18,18)],fill=chalk)
d.line((12,14,17,14),fill=chalk)
d.line((10,18,14,18),fill=chalk)
d.line((11,13,13,13),fill=chalk)
d.line([(17,14),(16,12),(18,12)],fill=chalk)
sign.ground_shadow([(2,29),(5,26),(19,24),(28,25),(33,28),(32,30),(22,32),(5,32)],
                   (4,29,8,31))
sign.save(__file__,edge)
