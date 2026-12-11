"""Burgundy presentation case, open lid and a horizontal bottle in its insert."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(32,22))
    d=ImageDraw.Draw(im)
    ink,red,velvet="#6a5050","#9f6b64","#805553"
    brass,glint="#c6a274","#e3c591"
    d.rounded_rectangle((0,0,31,11),2,fill=red,outline=ink)
    d.rectangle((2,2,29,9),fill=velvet,outline="#8f615b")
    d.line([(10,6),(13,6),(16,4),(21,5),(23,4),(21,6),(15,7),(13,6),(11,8)],fill=brass)
    d.rounded_rectangle((0,10,31,21),2,fill=red,outline=ink)
    d.rectangle((2,12,29,18),fill="#704f50",outline="#8b5b56")
    insert = Image.new("RGBA", im.size)
    glass = ImageDraw.Draw(insert)
    glass.polygon([(4,14),(10,14),(12,12),(26,12),(28,13),(28,16),(26,17),
               (12,17),(10,16),(4,16)],fill="#64816f",outline="#4f6459")
    glass.rectangle((16,12,22,17),fill="#e1cba4")
    glass.line((17,15,21,15),fill="#b38b68")
    glass.line((5,14,7,14),fill="#c89378")
    glass.line((11,14,13,13),fill="#9daf86")
    insert.crop((4,12,29,18)).save(HERE/"lying_coast_red.png")
    d.line((1,18,30,18),fill="#b37e70")
    for x in (3,25):
        d.rectangle((x,10,x+3,11),fill=brass,outline="#94775c")
    d.rectangle((14,18,17,20),fill=brass,outline="#987b60")
    d.point((15,18),fill=glint)
    for x,y in ((1,1),(29,1),(1,19),(29,19)):
        d.line((x,y,x+1,y),fill=brass)
    im.save(HERE/"gift_case.png")


if __name__=="__main__":
    draw()
