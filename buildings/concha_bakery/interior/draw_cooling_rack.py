"""Three removable bakery sheets on a steel rack with open sides."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(42,49))
    d=ImageDraw.Draw(im)
    edge,steel,light="#7c7770","#a79f90","#d0c4ad"
    for x in (6,33):
        d.rectangle((x,1,x+2,41),fill=steel,outline=edge)
        d.ellipse((x-1,40,x+3,44),fill="#89857b",outline=edge)
    d.rectangle((6,1,35,3),fill=steel,outline=edge)
    for level,y in enumerate((9,21,33)):
        d.polygon([(6,y),(35,y),(39,y+6),(2,y+6)],fill="#cec0a8",outline=edge)
        d.polygon([(8,y+1),(33,y+1),(35,y+4),(5,y+4)],fill="#edddbf")
        if level:
            for j,cx in enumerate((11,21,30)):
                yy=y+3-(j%2)
                d.pieslice((cx-4,yy-5,cx+4,yy+5),180,360,fill="#d5a578",outline="#a18267")
                d.line((cx-2,yy-2,cx,yy-3),fill="#ebc591")
        d.line((3,y+7,38,y+7),fill=edge)
        d.line((4,y+6,37,y+6),fill=light)
    for x, top in ((1,6),(38,33)):
        d.line((x+1,9,top+1,1),fill=edge,width=3)
        d.line((x+1,8,top+1,2),fill=light)
        d.rectangle((x,8,x+2,45),fill=steel,outline=edge)
        d.point((x+1,9),fill=light)
        d.ellipse((x-1,44,x+3,48),fill="#79796f",outline=edge)
    d.rectangle((3,42,38,44),fill=steel,outline=edge)
    im.save(HERE/"cooling_rack.png")


if __name__=="__main__":
    draw()
