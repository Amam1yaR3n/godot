"""Compact orchard kumquat with a pear-shaped crown and paired fruit."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

tree = Scenery((39, 41))
d = tree.pen
wood, ink = "#987757", "#5e503e"
d.polygon([(12,26),(16,27),(21,23),(22,24),(17,31),(17,34),(19,35),
           (13,36),(14,32),(10,28)], fill=wood, outline=ink)
crown = [(3,19),(2,16),(5,13),(5,10),(8,8),(8,6),(11,5),(12,3),
         (16,2),(19,3),(21,5),(23,6),(23,8),(26,10),(25,13),(28,15),
         (27,17),(30,20),(29,23),(27,24),(27,26),(24,26),(22,28),
         (19,27),(17,29),(13,28),(10,29),(8,27),(5,27),(6,24),(2,24),(2,21)]
d.polygon(crown, fill="#526a4d")
def leaf(x,y,dx,dy,col):
    d.polygon([(x,y),(x+dx//2,y+dy//2-2),(x+dx,y+dy),
               (x+dx//2,y+dy//2+1)], fill=col)
for x,y,dx,dy in [(13,6,5,-3),(13,6,-5,4),(18,7,5,1),(9,12,-5,3),
                   (12,10,4,3),(7,18,-5,3),(7,18,6,-4),(17,16,4,-3),
                   (20,20,5,-3),(22,20,5,3),(14,23,-5,4),(15,23,4,3)]:
    leaf(x,y,dx,dy, "#96a365" if x < 15 else "#7b905c")
for x,y in [(14,8),(17,10),(6,18),(9,20),(19,22),(22,20)]:
    d.ellipse((x-1,y-1,x+2,y+2), fill="#b78343")
    d.rectangle((x,y-1,x+1,y), fill="#e4ae57")
    d.point((x,y-1), fill="#f1c578")
tree.ground_shadow([(11,35),(16,32),(26,32),(34,34),(35,36),(28,38),(16,37)],
                   (12,33,19,36))
tree.save(__file__, "#455b44", {ink: [wood]})
