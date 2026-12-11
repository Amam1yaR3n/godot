"""The store's three-bay arched walnut cabinet with glass shelves and independently placed stock."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def shelf_bottles():
    wine = Image.new("RGBA", (7, 15))
    d = ImageDraw.Draw(wine)
    d.polygon([(2, 0), (4, 0), (4, 4), (6, 7), (6, 13),
               (5, 14), (1, 14), (0, 13), (0, 7), (2, 4)],
              fill="#75836a", outline="#495b4e")
    d.rectangle((2, 0, 4, 2), fill="#8c5554")
    d.point((2, 0), fill="#c79884")
    d.line((1, 7, 2, 5), fill="#aeb698")
    d.rectangle((1, 8, 5, 11), fill="#ddc69d")
    d.line((2, 10, 4, 9), fill="#ad8964")
    wine.save(HERE/"shelf_red.png")

    rum = Image.new("RGBA", (9, 12))
    d = ImageDraw.Draw(rum)
    d.polygon([(3, 1), (5, 1), (5, 3), (7, 4), (8, 5), (8, 10),
               (7, 11), (1, 11), (0, 10), (0, 5), (1, 4), (3, 3)],
              fill="#bd935f", outline="#7c634d")
    d.line((3, 0, 5, 0), fill="#a78360")
    d.line((1, 5, 3, 4), fill="#e5c69b")
    d.polygon([(4, 5), (7, 7), (4, 9), (2, 7)], fill="#e5d1a8")
    d.point((4, 7), fill="#976e55")
    d.line((2, 10, 6, 10), fill="#d1ae80")
    rum.save(HERE/"shelf_rum.png")


def draw():
    im=Image.new("RGBA",(135,58))
    d=ImageDraw.Draw(im)
    edge,wood,rim="#66514c","#986e56","#bc976e"
    d.rectangle((1,4,133,56),fill=wood,outline=edge)
    d.polygon([(0,4),(3,0),(131,0),(134,4),(134,7),(0,7)],fill="#ae8364",outline=edge)
    d.line((3,2,131,2),fill=rim)
    for i,l in enumerate((5,48,91)):
        r=l+37
        d.rounded_rectangle((l,8,r,37),8,fill="#70594c",outline=edge)
        d.rectangle((l,18,r,40),fill="#70594c",outline=edge)
        d.line((l+1,17,l+1,39),fill="#856c53")
        for base in (23,39):
            d.rectangle((l,base+1,r,base+3),fill=rim,outline="#87694e")
        d.rectangle((l,44,r,55),fill="#936b54",outline=edge)
        d.rectangle((l+2,46,r-2,53),outline="#ad8464")
        d.line([(l+14,47),(l+14,49),(l+20,49),(l+20,47)],fill=edge)
        d.line((l+15,48,l+19,48),fill="#d4b580")
    for x in (1,44,87,130):
        d.rectangle((x,8,x+3,56),fill="#9f745a",outline=edge)
        d.rectangle((x-1,39,x+4,42),fill=rim,outline=edge)
    d.line((2,56,132,56),fill=edge)
    im.save(HERE/"bottle_hutch.png")


if __name__=="__main__":
    draw()
    shelf_bottles()
