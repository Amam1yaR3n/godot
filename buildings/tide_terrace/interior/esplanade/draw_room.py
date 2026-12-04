"""Seaward colonnade, native five-sided floor and tiled street entrance."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]/"art_tools"))
from urban_pixel import lettering

GREEN, DARK, STONE, CREAM = "#68887e","#526e65","#ac9c81","#ebd8b8"
EDGE = [(15,66),(383,66),(383,150),(306,230),(15,230)]


def draw():
    room = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(room)
    d.rectangle((11,12,388,78),fill=STONE,outline="#796f60")
    d.rectangle((16,18,383,65),fill="#acc7c0")
    d.rectangle((16,44,383,65),fill="#83aaa5")
    d.polygon([(17,41),(45,38),(53,36),(65,37),(74,40),(98,41),(112,44),(17,44)],fill="#93afa2")
    d.polygon([(172,44),(188,40),(202,41),(216,39),(225,40),(241,43),(246,44)],fill="#95b2a4")
    for x,y,w in [(28,55,10),(57,49,6),(103,56,15),(148,51,8),(192,60,12),(226,49,12),(324,60,18),(353,50,9)]:
        d.line((x,y,x+w,y),fill="#afc6b6")
    # Low breakwater out at sea. Its beacon stays small behind the dining rail.
    d.polygon([(230,59),(254,54),(271,49),(292,46),(314,43),(320,45),(302,49),(276,52),(256,57),(239,61)],fill="#8e9687")
    d.line([(232,58),(256,54),(275,49),(314,43)],fill="#c0bba1")
    for x,y in ((257,55),(267,52),(290,49),(301,47)):
        d.line((x,y,x+1,y-2),fill="#aaad98")
    d.polygon([(308,43),(310,32),(314,32),(316,43)],fill="#dfccb1",outline="#9b9586")
    d.rectangle((310,32,314,35),fill="#bc8370")
    d.rectangle((309,29,315,32),fill="#8f998d",outline="#808b82")
    d.point((312,30),fill="#e7cc94")
    d.polygon([(308,29),(312,26),(316,29)],fill="#b47e6b")
    d.rectangle((16,59,383,63),fill=CREAM,outline=STONE)
    for x in range(19,381,13):
        d.rectangle((x,63,x+3,70),fill="#c5b297",outline="#ae9e84")
    d.rectangle((16,69,383,77),fill="#d6c3a3",outline=STONE)
    for x in (17,118,242,378):
        d.rectangle((x-3,17,x+4,73),fill=GREEN,outline=DARK)
        d.line((x-1,20,x-1,69),fill="#98aa94")
        for y in (18,65):
            d.rectangle((x-5,y,x+6,y+5),fill="#acb39a",outline="#728c7e")
    d.rectangle((11,10,388,16),fill=GREEN,outline=DARK)
    d.line((13,12,386,12),fill="#b3bda1")

    planks = Image.new("RGBA",room.size)
    p = ImageDraw.Draw(planks)
    for row,y in enumerate(range(77,233,10)):
        for col,x in enumerate(range(-35+(row%3)*18,388,60)):
            p.rectangle((x,y,x+59,y+9),fill=("#c4a585","#c8a98a","#c3a484")[(row+col)%3])
            p.line((x,y,x+59,y),fill="#b59779")
            p.line((x,y+1,x,y+8),fill="#b99c7f")
    p.rectangle((32,77,93,230),fill="#94a79a",outline="#7f9689")
    p.rectangle((35,77,90,230),outline=CREAM,width=2)
    for row,y in enumerate(range(80,228,9)):
        for x in range(42+(row%2)*5,88,10):
            p.polygon([(x,y),(x+2,y+2),(x,y+4),(x-2,y+2)], fill="#cfccaf")
    mask=Image.new("1",room.size)
    ImageDraw.Draw(mask).polygon([(15,77),(383,77),*EDGE[2:]],fill=1)
    room.paste(planks,(0,0),mask)
    d.rectangle((11,76,16,239),fill=GREEN,outline=DARK)
    d.rectangle((383,16,388,154),fill=GREEN,outline=DARK)
    for lo,hi in ((11,35),(92,307)):
        d.rectangle((lo,226,hi,239),fill=GREEN,outline=DARK)
        d.rectangle((lo,225,hi,228),fill=CREAM,outline=STONE)
    d.polygon([(306,226),(383,148),(388,148),(388,159),(307,240),(306,239)],fill=GREEN,outline=DARK)
    d.line([(307,227),(385,149)],fill=CREAM,width=2)
    for x in (322,341,360,379):
        y=226-(x-306)
        d.line((x,y+3,x,y+10),fill="#9daf96")
    d.rectangle((36,229,91,240),fill="#c4b79c",outline=STONE)
    d.line((37,231,90,231),fill="#e9dbbf")
    d.rounded_rectangle((36,208,91,223),2,fill=GREEN,outline=DARK)
    lettering(SimpleNamespace(pen=d,point=lambda x,y:(x,y)),39,213,"TIDE TERRACE",CREAM)
    room.save(HERE/"room.png")


if __name__=="__main__":
    draw()
