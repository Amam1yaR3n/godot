"""Three flowering rosettes on the open forks of a frangipani."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

tree = Scenery((64, 63))
d = tree.pen
bark, tan, cream = "#63584c", "#aa9073", "#d1b692"
d.polygon([(23,55),(26,48),(26,43),(22,39),(17,38),(13,33),(9,32),(10,29),
           (15,31),(18,35),(24,35),(26,31),(25,25),(20,22),(19,19),
           (25,22),(24,16),(27,15),(28,22),(32,18),(35,14),(37,16),
           (34,21),(29,26),(30,31),(28,36),(31,38),(35,32),(40,29),
           (41,23),(44,23),(43,29),(49,25),(50,27),(44,32),(38,34),
           (32,42),(31,49),(34,54),(30,54),(28,56)], fill=tan, outline=bark)
d.line([(26,53),(28,49),(28,43),(26,39)], fill=cream, width=2)
d.line([(28,35),(28,32),(27,29)], fill=cream)

def rosette(x, y, length):
    for u, v in [(0,-12),(8,-8),(-8,-9),(12,-2),(-12,-2),(8,5),(-9,6),(2,9)]:
        dx, dy = round(u*length/12), round(v*length/12)
        mx, my = x+dx//2, y+dy//2
        nx, ny = round(-dy/3), round(dx/3)
        shoulder = (x+round(dx*.8)+nx//2, y+round(dy*.8)+ny//2)
        leaf = [(x,y),(mx+nx,my+ny),shoulder,(x+dx,y+dy),
                (mx-nx,my-ny),(x+dx//5,y+dy//5)]
        d.polygon(leaf, fill="#7c915a", outline="#536b4c")
        d.line([(mx,my),(x+round(dx*.8),y+round(dy*.8))], fill="#a7ae70")
    for u,v in [(1,-2),(-3,1)]:
        cx, cy = x+u,y+v
        for a,b in [(0,-2),(2,-1),(2,1),(-1,2),(-2,0)]:
            d.rectangle((cx+a,cy+b,cx+a+1,cy+b+1),fill="#f3e8c9")
        d.point((cx,cy),fill="#cf9a4c")

rosette(29,13,12)
rosette(46,25,10)
rosette(12,29,10)
tree.ground_shadow([(23,54),(26,52),(39,49),(52,49),(58,52),(54,55),
                    (41,58),(29,57)], (23,53,34,56))
tree.save(__file__, "#4b624a", {bark: [tan,cream]})
