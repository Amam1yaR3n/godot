"""A woody climber trained around the cap of a brick garden wall."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(55,31))
d=ImageDraw.Draw(im)
def wood(path):
    d.line(path,fill="#765e52",width=3)
    d.line(path,fill="#a38769")
def leaves(x,y,side):
    d.polygon([(x,y),(x-side,y-2),(x+2*side,y-5),(x+5*side,y-5),(x+4*side,y-2)],fill="#8c9b68",outline="#606e50")
    d.polygon([(x,y),(x+3*side,y),(x+4*side,y+2),(x+3*side,y+4),(x+side,y+3)],fill="#789063",outline="#606e50")
def bracts(x,y,bright):
    rim="#995f72"
    d.polygon([(x,y),(x-4,y),(x-5,y-2),(x-3,y-4),(x-1,y-3)],fill="#c67f96",outline=rim)
    d.polygon([(x,y),(x+1,y-4),(x+4,y-5),(x+4,y-2),(x+2,y)],fill="#d795a4",outline=rim)
    d.polygon([(x,y),(x+3,y+1),(x+1,y+4),(x-1,y+3),(x-2,y+1)],fill="#b96f87",outline=rim)
    if bright: d.point((x,y),fill="#f2d7ad")
wood([(8,28),(7,23),(10,19),(9,15),(14,10),(21,12),(26,9),(31,10),(36,9),(43,13),(46,13),(49,19)])
d.line([(10,19),(6,15),(7,10),(4,8)],fill="#796454")
for x,y,sg in [(8,22,-1),(5,11,1),(13,9,-1),(18,9,1),(22,12,-1),(31,10,1),(40,12,-1),(48,16,1),(49,21,-1)]:
    leaves(x,y,sg)
for x,y,bright in [(6,9,False),(12,6,True),(17,8,False),(10,11,False),(20,9,True),(29,9,False),(43,14,True),(50,20,False)]:
    bracts(x,y,bright)
im.save(HERE/"sprite.png")

# A longer bare cane follows the right jamb, then crosses the lintel.
im=Image.new("RGBA",(43,53))
d=ImageDraw.Draw(im)
wood([(37,50),(35,43),(38,35),(36,30),(38,22),(35,17),(35,12),
      (29,10),(25,8),(19,10),(12,8),(6,10),(3,13)])
d.line([(38,36),(31,32),(30,28)],fill="#866b57")
for x,y,side in [(36,41,-1),(31,28,-1),(37,22,1),(35,16,-1),(31,10,1),
                  (25,9,-1),(20,10,1),(13,8,-1),(5,11,-1)]:
    leaves(x,y,side)
for x,y,bright in [(35,12,True),(30,9,False),(26,7,True),(21,9,False),(12,8,True),(5,12,False),(37,23,False)]:
    bracts(x,y,bright)
im.save(HERE/"lintel.png")
