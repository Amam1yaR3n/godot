"""Whorls of tapered leaves open between terminal sprays of tubular flowers."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(48,43))
d=ImageDraw.Draw(im)
for branch in [[(21,38),(20,32),(13,28),(9,20)],[(21,37),(25,29),(25,18),(21,11)],
               [(23,34),(34,25),(35,18),(38,9)],[(16,31),(14,22),(17,15)]]:
    d.line(branch,fill="#735e51",width=3)
    d.line(branch,fill="#94775e")
def whorl(x,y,lean):
    for dx,dy,wide in [(-7,-3,2),(3,-6,2),(7,0,2),(-3,5,2)]:
        dx*=lean
        mx,my=x+dx//2,y+dy//2
        nx,ny=(-1 if dy>0 else 1), (wide if dx>0 else -wide)
        d.polygon([(x,y),(mx+nx,my+ny),(x+dx,y+dy),(mx-nx,my-ny)],fill="#87965f",outline="#60744f")
        d.line([(mx,my),(x+dx-lean,y+dy)],fill="#a6ad7c")
for group in [(34,19,-1),(10,23,1),(16,28,-1),(24,18,1),(29,27,1),(38,11,-1)]:
    whorl(*group)
for x,y,side in [(8,21,-1),(21,13,-1),(37,11,1)]:
    for dx,dy in [(-2,-5),(1,-7),(4,-5),(6,-3)]:
        u,v=x+side*dx,y+dy
        d.line([(x,y),(u,v)],fill="#a76953",width=2)
        d.line([(u,v),(u+side,v-1)],fill="#db9867",width=2)
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
ImageDraw.Draw(sh).ellipse((13,35,43,41), fill=(59,68,47,46))
sh.save(HERE/"shadow.png")
