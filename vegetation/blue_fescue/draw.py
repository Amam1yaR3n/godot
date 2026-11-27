"""Three depths of silver-blue needles around a dark basal tuft."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
im = Image.new("RGBA", (38, 26))
d = ImageDraw.Draw(im)
d.ellipse((6, 15, 28, 23), fill="#627f75")
for tips, fill in [
    ([(2,10),(5,5),(9,7),(11,2),(16,5),(18,1),(22,5),(25,3),(29,8),(34,9)], "#83a29a"),
    ([(1,16),(5,11),(10,10),(13,6),(17,8),(21,6),(26,9),(29,12),(34,14)], "#9eb7aa"),
    ([(4,20),(9,16),(12,13),(16,15),(21,12),(25,15),(31,18)], "#829f90")]:
    for tx, ty in tips:
        root = 7 + tx//2
        bend = ((tx+root)//2, (ty+21)//2-2)
        d.polygon([(root-1, 21), bend, (tx, ty), (bend[0]+2,bend[1]+1),
                   (root+2,22)], fill=fill, outline="#617e72")
        if ty < 12:
            d.line([(tx,ty),bend],fill="#b4c8b7")
im.save(HERE/"sprite.png")
shade = Image.new("RGBA", im.size)
ImageDraw.Draw(shade).ellipse((5, 19, 35, 25), fill=(63, 73, 61, 47))
shade.save(HERE/"shadow.png")
