"""Three umbels rising from a fan of strap leaves."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (37, 38)


def umbel(pen, x, y, florets):
    for dx, dy in florets:
        cx, cy = x+dx, y+dy
        pen.line([(x,y+3),(cx,cy)], fill="#6b795a")
        pen.polygon([(cx-2,cy-1),(cx,cy-2),(cx+2,cy-1),(cx+2,cy+1),
                     (cx,cy+2),(cx-2,cy+1)], fill="#655c80")
        pen.line([(cx-1,cy),(cx-1,cy-1),(cx+1,cy-1)], fill="#b9a9c9")
        pen.point((cx+1,cy),fill="#9a88af")
        pen.point((cx,cy),fill="#e3cfac")


def leaves(d):
    for tip, ridge, bend, color in [
        ((3,27),(7,19),(12,20),"#85966c"),((7,33),(8,24),(14,23),"#72875f"),
        ((30,26),(27,20),(22,22),"#859667"),((32,32),(28,24),(22,24),"#93a27a"),
        ((9,35),(10,28),(15,25),"#909e75"),((25,35),(24,29),(20,26),"#819466")]:
        d.polygon([(17,33),bend,ridge,tip,(ridge[0],ridge[1]+4),(17,34)],
                  fill=color,outline="#53694f")


def draw():
    im = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(im)
    for stem in [[(16,32),(13,22),(8,13)],[(17,32),(18,20),(18,7)],
                 [(18,32),(24,23),(28,17)]]:
        d.line(stem, fill="#55664d", width=2)
    umbel(d,8,13,[(-3,0),(-1,-3),(2,-2),(3,1),(0,2)])
    umbel(d,18,6,[(-4,0),(-2,-3),(2,-3),(4,0),(1,2),(-2,2)])
    umbel(d,28,17,[(-3,-1),(0,-3),(3,-1),(1,2)])
    leaves(d)
    im.save(HERE/"sprite.png")
    shadow=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(shadow)
    d.ellipse((7,30,32,36),fill=(65,73,60,47))
    d.ellipse((13,31,24,35),fill=(62,65,50,64))
    shadow.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
