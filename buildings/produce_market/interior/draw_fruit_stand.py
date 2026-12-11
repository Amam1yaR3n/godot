"""Native sloped rack, its retaining rails and individual market fruit."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, WOOD, LIGHT = "#826447", "#b99162", "#dec18d"


def racks():
    im = Image.new("RGBA", (44, 57))
    d = ImageDraw.Draw(im)
    for x in (2,36):
        d.rectangle((x,30,x+5,56),fill="#ae8058",outline=EDGE)
        d.line((x+1,43,x+1,53),fill="#cca476")
    d.polygon([(4,2),(39,2),(43,40),(43,48),(0,48),(0,40)],
              fill=WOOD,outline=EDGE)
    d.polygon([(6,4),(37,4),(40,37),(3,37)], fill="#aa8159", outline="#886748")
    for y in (13,25,37):
        d.line((4,y,39,y),fill="#936f4f")
    d.line((5,2,38,2),fill=LIGHT)
    im.save(HERE/"tilted_stand.png")

    front=Image.new("RGBA",im.size)
    d=ImageDraw.Draw(front)
    for y in (14,26,38):
        l=4-y//14
        d.rectangle((l+1,y,42-l,y+2),fill=WOOD,outline="#97734f")
        d.line((l+2,y,41-l,y),fill=LIGHT)
    d.line((22,3,22,39),fill="#91714e",width=2)
    d.line((21,4,21,38),fill="#d4b280")
    d.rectangle((0,40,43,47),fill=WOOD,outline=EDGE)
    d.line((2,41,41,41),fill=LIGHT)
    for x in (3,39):
        d.point((x,44),fill=EDGE)
    front.save(HERE/"stand_rails.png")

    tray = Image.new("RGBA",(43,16))
    d=ImageDraw.Draw(tray)
    d.rectangle((0,4,42,15),fill=WOOD,outline=EDGE)
    d.rectangle((2,5,40,10),fill="#96714f")
    tray.save(HERE/"citrus_tray.png")
    face=Image.new("RGBA",tray.size)
    d=ImageDraw.Draw(face)
    d.rectangle((0,10,42,15),fill=WOOD,outline=EDGE)
    d.line((1,11,41,11),fill=LIGHT)
    for x in (3,39):
        d.point((x,13),fill=EDGE)
    face.save(HERE/"citrus_tray_lip.png")


def fruit():
    atlas = Image.new("RGBA",(80,16))
    for i,kind in enumerate(("orange","mango","melon","wedge","banana")):
        im=Image.new("RGBA",(16,16))
        d=ImageDraw.Draw(im)
        if kind=="orange":
            d.rounded_rectangle((2,4,12,13),4,fill="#dfa054",outline="#a57242")
            d.line((4,7,6,5),fill="#f3c87b")
            d.line((7,4,8,3),fill="#788656",width=2)
            d.point((10,11),fill="#cc8a49")
        elif kind=="mango":
            d.polygon([(2,5),(5,3),(8,3),(13,7),(14,10),(12,13),
                       (8,14),(4,12),(2,9)],fill="#dea057",outline="#9d7249")
            d.polygon([(12,7),(13,10),(11,12),(8,13),(6,12),(9,11)],fill="#cf8562")
            d.line((4,7,7,5),fill="#efc478")
            d.line((3,4,2,2),fill="#8c7d4b")
        elif kind=="melon":
            d.ellipse((0,3,14,13),fill="#a6ad73",outline="#67794f")
            d.line([(2,6),(5,5),(9,6),(12,5)],fill="#73874f")
            d.line([(1,9),(4,8),(9,9),(13,8)],fill="#7c8a53")
            d.line((13,6,15,4),fill="#7e8052")
        elif kind=="wedge":
            d.polygon([(1,10),(8,2),(14,10),(13,12),(9,14),(4,13)],
                      fill="#91a06b",outline="#657d56")
            d.polygon([(2,10),(8,3),(13,10),(10,12),(6,12)],fill="#edb18a")
            d.polygon([(3,9),(8,3),(12,9),(9,11),(6,11)],fill="#d98b70")
            for x,y in ((6,8),(9,8),(8,6)):
                d.point((x,y),fill="#865e4f")
        else:
            d.polygon([(1,7),(2,6),(4,9),(7,10),(11,8),(13,4),
                       (15,4),(14,9),(11,12),(7,14),(3,12)],fill="#dec16e",outline="#947d49")
            d.line([(3,9),(5,11),(8,11),(11,9)],fill="#f0d58a")
        atlas.paste(im,(i*16,0))
    atlas.save(HERE/"stand_fruit.png")


if __name__ == "__main__":
    racks()
    fruit()
