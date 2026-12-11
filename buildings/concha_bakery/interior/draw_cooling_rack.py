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
    im.save(HERE/"cooling_rack.png")
    sheet=Image.new("RGBA",(38,8))
    d=ImageDraw.Draw(sheet)
    d.polygon([(4,0),(33,0),(37,6),(0,6)],fill="#c8bba5",outline=edge)
    d.polygon([(6,1),(31,1),(33,4),(3,4)],fill="#eadbc0")
    d.line((1,7,36,7),fill=edge)
    d.line((2,6,35,6),fill=light)
    sheet.save(HERE/"baking_sheet.png")
    bun=Image.new("RGBA",(12,9))
    d=ImageDraw.Draw(bun)
    d.polygon([(0,5),(2,2),(5,0),(8,1),(11,4),(11,6),(9,8),
               (3,8),(0,6)], fill="#d0a178", outline="#997356")
    d.arc((2,1,11,8),185,283,fill="#eed2a0")
    d.arc((0,3,9,10),191,291,fill="#e2bf92")
    d.line((6,3,10,5),fill="#b48560")
    bun.save(HERE/"rack_concha.png")
    im=Image.new("RGBA",(42,49))
    d=ImageDraw.Draw(im)
    for x, top in ((1,6),(38,33)):
        d.line((x+1,9,top+1,1),fill=edge,width=3)
        d.line((x+1,8,top+1,2),fill=light)
        d.rectangle((x,8,x+2,45),fill=steel,outline=edge)
        d.point((x+1,9),fill=light)
        d.ellipse((x-1,44,x+3,48),fill="#79796f",outline=edge)
    d.rectangle((3,42,38,44),fill=steel,outline=edge)
    im.save(HERE/"rack_posts.png")


if __name__=="__main__":
    draw()
