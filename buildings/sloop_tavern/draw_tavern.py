"""The Sloop, with leaded amber windows and a carved transom board."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering, roof_shell
from swing_door import swing_sheet

BLUE, NAVY, LINEN = "#788799", "#535e70", "#edd5b1"
OAK, EDGE, BRASS = "#a18067", "#655f58", "#d9b47d"


def window(f,x):
    f.poly([(x,12),(x,43),(x+4,48),(x+12,51),(x+20,48),(x+24,43),(x+24,12)],LINEN,EDGE)
    f.poly([(x+3,15),(x+3,41),(x+7,45),(x+12,47),(x+18,45),(x+21,41),(x+21,15)],"#dab88a",EDGE)
    for y in (16,31):
        f.line(x+4,y,x+18,y+13,"#8b7c69")
        f.line(x+6,y+13,x+20,y,"#8b7c69")
    f.rect(x-1,10,x+25,14,LINEN,EDGE)


def leaf(s):
    s.panel(0,0,20,36,OAK,EDGE)
    for x in (6,13): s.line([(x,2),(x,33)],"#92725f")
    ring=[(6,5),(13,5),(16,9),(16,14),(13,18),(7,18),(4,14),(4,9),(6,5)]
    s.line(ring,BRASS,3)
    s.panel(7,8,13,15,"#98aaa7",EDGE)
    s.line([(8,13),(12,9)],"#cbd1b8")
    s.line([(16,22),(18,22),(18,25)],BRASS,2)
    s.line([(2,31),(18,31)],EDGE,2)


def build():
    b=Building("Front")
    body=(-62,-42,62,40)
    b.ground((-65,-48,65,53))
    b.shadow(body)
    b.layer("Taproom",body,solid=True)
    b.box(body,0,58,LINEN,BLUE)
    f=Facade(b,body)
    for h in range(6,59,7): f.line(1,h,123,h,"#647589")
    f.rect(0,0,124,5,"#afa198",EDGE)
    f.poly([(0,57),(52,96),(124,57)],LINEN,EDGE)
    for x in range(10,118,11):
        peak=57+39*(x/52 if x<=52 else (124-x)/72)
        f.line(x,58,x,peak-2,"#c7b79b")
    roof_shell(b,(-65,-46,65,42),58,[(0,0),(.42,41),(1,0)],["#958491","#7b7480"],seam_step=13)
    b.box((-44,-27,-31,-15),77,95,"#cbbb9f","#af9685")
    b.box((-46,-29,-29,-13),94,99,"#bd9f8c","#a48878")
    f.rect(15,0,43,48,LINEN,EDGE)
    f.rect(18,1,40,46,"#555953",EDGE)
    f.line(20,12,39,12,"#a18b6a",2)
    f.line(14,1,45,1,"#e1d1ba",2)
    window(f,56)
    window(f,88)
    f.rect(5,26,12,36,BRASS,EDGE)
    f.rect(7,28,10,33,"#f2db9e")
    f.poly([(4,36),(8,43),(13,36)],BRASS,EDGE)
    f.poly([(22,59),(26,62),(28,70),(41,70),(46,75),(83,75),(88,70),(100,70),(102,62),(106,59),(101,54),(28,54)],NAVY,EDGE)
    f.line(32,56,97,56,BRASS)
    lettering(f,53,69,"SLOOP","#f7dfbc",2)
    f.poly([(30,61),(37,59),(46,61),(42,58),(34,58)],BRASS)
    f.poly([(32,63),(39,72),(39,63)],"#eac68a",EDGE)
    f.poly([(41,69),(46,63),(41,63)],BRASS,EDGE)
    f.poly([(113,2),(111,10),(113,17),(121,17),(124,11),(122,2)],OAK,EDGE)
    f.line(112,6,123,6,NAVY)
    for dx,h in ((-5,20),(-2,24),(2,23),(5,21)):
        f.line(117,16,117+dx,h,"#708269",2)
    b.instance("SloopEntrance","res://buildings/sloop_tavern/entrance/SloopDoor.tscn",-33,42)
    b.save(HERE,"SloopTavern","")
    swing_sheet((27,50),(2,10),leaf).save(HERE/"entrance/sloop_leaf.png")


if __name__=="__main__":
    build()
