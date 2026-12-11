"""Framed watch-movement diagram at the workshop's native resolution."""
from pathlib import Path
from PIL import Image, ImageDraw


def draw():
    im = Image.new("RGBA", (47, 31))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 46, 30), 2, fill="#9e785a", outline="#705744")
    d.line((2, 1, 44, 1), fill="#c3a078")
    d.rectangle((3, 3, 43, 27), fill="#dbc29b", outline="#947958")
    for x,y,r in ((13,15,7),(23,10,4),(22,21,3)):
        d.ellipse((x-r,y-r,x+r,y+r),outline="#94754f")
        d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline="#b29265")
        d.line((x-r+2,y,x+r-2,y), fill="#9b7c56")
        d.line((x,y-r+2,x,y+r-2),fill="#9b7c56")
        d.point((x,y),fill="#756047")
    for x,y,w in ((29,8,8),(28,11,11),(30,16,7),(28,19,11),(29,23,5)):
        d.line((x,y,x+w,y),fill="#ad906c")
    im.save(Path(__file__).with_name("movement_diagram.png"))


if __name__ == "__main__":
    draw()
