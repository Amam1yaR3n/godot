"""Three forked seed heads above a sparse, low basal tuft."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im = Image.new("RGBA", (34, 31))
d = ImageDraw.Draw(im)
rim, blade, light = "#637253", "#849261", "#a6ad7e"
for foot, elbow, fork, left, right in [
    ((14,25),(11,16),(10,6),(5,2),(15,1)),
    ((16,25),(17,18),(20,11),(17,8),(25,6)),
    ((19,25),(23,21),(27,17),(24,14),(31,15)),
]:
    d.line([foot, elbow, fork], fill=rim)
    d.line([left, fork, right], fill="#77655c")
    d.line([left, (left[0]+1,left[1])], fill="#9c8875")
    d.point((right[0]-1,right[1]), fill="#aa9782")

for tip, bend, root, col in [
    ((1,19),(5,16),(14,25),blade), ((6,14),(10,16),(15,25),light),
    ((23,15),(20,16),(16,24),blade), ((30,20),(25,18),(17,26),light),
    ((2,24),(7,21),(14,26),light), ((8,28),(10,24),(16,25),blade),
    ((24,28),(21,23),(16,25),blade),
]:
    x,y=bend
    d.polygon([tip,(x,y-1),root,(root[0]+1,root[1]+1),(x,y+1)], fill=rim)
    d.line([tip,bend,(root[0],root[1]-1)], fill=col)
im.save(HERE/"sprite.png")
shade=Image.new("RGBA",im.size)
s=ImageDraw.Draw(shade)
s.ellipse((9,25,24,28), fill=(64,69,51,44))
s.line([(19,27),(25,27),(32,25)], fill=(64,69,51,31))
shade.save(HERE/"shadow.png")
