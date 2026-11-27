"""Spreading live oak with crooked scaffold limbs and overlapping crown shelves."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

tree = Scenery((113, 91))
d = tree.pen
bark, wood, lit = "#5a4c40", "#8a7159", "#b19873"
d.polygon([(36,80),(43,75),(45,66),(43,60),(36,55),(26,54),(18,49),
           (14,42),(18,41),(23,47),(30,50),(27,43),(31,41),(35,49),
           (44,52),(48,56),(51,49),(52,39),(57,40),(57,48),(54,55),
           (62,51),(72,47),(77,40),(81,41),(78,49),(86,46),(91,40),
           (94,42),(89,49),(80,53),(72,53),(61,59),(55,66),(56,74),
           (63,79),(58,80),(52,78),(49,81),(45,79)], fill=wood, outline=bark)
d.polygon([(47,77),(49,68),(48,59),(43,55),(36,52),(32,48),(34,52),
           (42,57),(46,62),(45,71),(41,77)], fill=lit)
d.polygon([(50,76),(52,66),(56,60),(67,54),(73,51),(79,50),(72,54),
           (62,59),(55,65),(55,74),(60,78),(55,78)], fill="#705a49")
# Irregular scallops around each bough, drawn on a local 24 by 16 grid.
rim = [(0,9),(2,7),(1,6),(4,4),(6,4),(7,2),(10,2),(12,0),(15,0),
       (16,2),(19,1),(21,3),(21,5),(23,6),(22,8),(24,10),(23,12),
       (20,13),(19,15),(16,14),(14,16),(11,15),(9,16),(6,14),(3,14),(3,12),(0,12)]
face = [(0,9),(2,7),(1,6),(4,4),(6,4),(7,2),(10,2),(12,0),(15,0),
        (16,2),(19,1),(21,3),(21,5),(23,6),(22,8),(20,8),(18,11),
        (15,10),(13,12),(10,11),(8,13),(7,11),(4,12),(4,10),(2,11)]
light = [(2,7),(4,5),(7,5),(8,3),(10,3),(12,1),(15,1),(16,3),
         (14,5),(12,5),(11,7),(9,6),(7,8),(6,7),(3,9)]
def canopy(x, y, w, h, colors, flip=False):
    def coords(points):
        return [(x+round((24-u if flip else u)*w/24), y+round(v*h/16)) for u,v in points]
    d.polygon(coords(rim), fill=colors[0])
    d.polygon(coords(face), fill=colors[1])
    d.polygon(coords(light), fill=colors[2])
deep = ("#425749","#617553","#829362")
sun = ("#4e654c","#7e915f","#a5b377")
canopy(29, 2, 42, 26, deep)
canopy(54, 11, 38, 29, deep, True)
canopy(12, 10, 40, 30, sun)
canopy(2, 27, 35, 25, deep)
canopy(71, 29, 29, 24, deep, True)
canopy(8, 24, 39, 24, sun, True)
canopy(47, 23, 40, 24, deep)
canopy(31, 18, 42, 28, sun)
tree.ground_shadow([(38,77),(46,73),(58,71),(76,70),(92,72),(104,76),(107,80),
                    (100,84),(79,86),(61,84),(45,82)], (40,76,60,81))
tree.save(__file__, "#405444", {bark: [wood, lit, "#705a49"]})
