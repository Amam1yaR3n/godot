"""Sea grape thicket with round cupped leaves, coral veins and copper shoots."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

bush = Scenery((54, 32))
d = bush.pen
for x,y,tx,ty in [(13,24,6,14),(16,24,17,7),(23,23,30,11),(24,24,38,16)]:
    d.line((x,y,tx,ty), fill="#685947", width=3)
    d.line((x,y-1,tx,ty), fill="#9b7a5e")

def leaf(x,y,w,h,lean,young=False):
    edge,face,light,vein = (("#a57058","#bc7c60","#d49b76","#a86d55") if young
                            else ("#6a816d","#82967f","#aab596","#be8872"))
    # A broad upper blade narrows to the petiole, with the midrib off centre.
    d.polygon([(x,y),(x-w//2,y-2),(x-w//2-1,y-h//2),(x-w//2+lean,y-h+2),
               (x-2+lean,y-h),(x+2+lean,y-h),(x+w//2+lean,y-h+2),
               (x+w//2,y-h//2),(x+2,y-1)], fill=face, outline=edge)
    d.line([(x-w//2+lean+1,y-h+3),(x-2+lean,y-h+1),(x+1+lean,y-h+1)],fill=light)
    d.line((x,y-2,x+lean,y-h+3),fill=vein)
    if w>10:
        d.line((x+lean//2,y-4,x-3+lean//2,y-7),fill=vein)
        d.line((x+lean//2,y-5,x+3+lean//2,y-7),fill=vein)

leaf(17,16,12,13,-1)
leaf(28,14,7,10,3,True)
leaf(10,19,10,9,-4)
leaf(34,19,13,12,3)
leaf(25,21,12,12,1)
leaf(12,22,8,8,-2,True)
leaf(17,23,12,10,-4)
leaf(38,24,11,8,3)
leaf(29,25,10,8,-2)
bush.ground_shadow([(3,22),(10,19),(32,18),(45,21),(50,24),(45,27),(17,28),(6,25)],
                   (11,22,30,26))
bush.save(__file__, "#506354", {"#745347": ["#a57058","#bc7c60","#d49b76","#a86d55"],
                               "#635342": ["#9b7a5e"]})
