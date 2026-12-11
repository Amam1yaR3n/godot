"""Native serving recess and a separately mounted striped valance."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    window = Image.new("RGBA",(102,37))
    d = ImageDraw.Draw(window)
    steel, edge = "#a5ab9f", "#68766e"
    d.rounded_rectangle((2,0,99,34),2,fill=steel,outline=edge)
    d.line((4,1,97,1),"#d8d5c0")
    d.rectangle((5,3,96,29),fill="#888d7f",outline="#646f65")
    d.line((6,4,95,4),"#747d71")
    for x in (33,67):
        d.line((x,5,x,27), "#768073")
        d.line((x+1,6,x+1,26), "#99a08e")
    d.polygon([(4,28),(97,28),(101,32),(101,35),(99,36),
               (2,36),(0,35),(0,32)],"#b7bdac",edge)
    d.line((2,32,99,32),"#dedeca")
    d.line((2,34,99,34),"#99a497")
    window.save(HERE/"kitchen_pass.png")

    striped_valance(12).save(HERE/"striped_valance.png")


def striped_valance(bays):
    width = 8 * bays + 6
    awning = Image.new("RGBA",(width,10))
    d = ImageDraw.Draw(awning)
    d.rounded_rectangle((1,0,width-2,3),1,fill="#ae895f",outline="#7b6752")
    d.line((3,1,width-4,1),"#d5ae7e")
    for i in range(bays):
        left = 3 + 8*i
        base, fold, seam = (("#b96956","#cc8370","#955747"),
                            ("#ead5ac","#f3dfbb","#b4a089"))[i%2]
        d.polygon([(left+1,3),(left+7,3),(left+7,7),(left+6,9),
                   (left+2,9),(left,7)],base,seam)
        d.line((left+2,4,left+6,4),fold)
        d.line((left+2,7,left+6,7),base)
    for x in (0,width-4):
        d.rounded_rectangle((x,0,x+3,4),1,fill="#bc9871",outline="#84694e")
        d.point((x+1,1),"#dfbc87")
    return awning


if __name__ == "__main__":
    draw()
