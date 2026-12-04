"""Morrow's clapboard resale shop, repair lean-to and enamel wedding-ring sign."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering, roof_shell
from shop_fittings import showcase, till, street_entry, glazed_leaf
from swing_door import swing_sheet

SAGE, SEAM, TRIM = "#9ca58e","#7b897b","#e3ceb0"
INK, BERRY, AWNING = "#565b52","#815a55","#c08476"
BRASS="#c7aa78"


def build():
    b=Building("Front")
    body=(-54,-181,102,0)
    shed=(-102,-135,-54,-8)
    b.ground((-106,-185,106,15))
    b.shadow(body,shed)
    b.layer("RepairRoom",shed,solid=True)
    b.box(shed,0,50,SAGE,"#a4a38c",INK)
    f=Facade(b,shed)
    f.window(4,26,16,40,2,"#94a8a0")
    f.shutter(29,44,36)
    roof_shell(b,(-104,-138,-53,-6),49,[(0,0),(1,17)],["#a69b90"],seam_step=17)
    b.layer("ResaleHall",body,solid=True)
    b.box(body,0,86,SAGE,SAGE,INK)
    f=Facade(b,body)
    for h in range(6,85,7):
        f.line(0,h,155,h,SEAM)
    for left,right,items in ((4,48,("chain","rings")),(82,151,("watch","bangles","watch"))):
        showcase(f,left,right,7,49,items,glass="#788c87",trim=TRIM,velvet="#7c7e8c")
        f.rect(left,1,right,8,SEAM,INK)
        f.line(left+3,6,right-3,6,SAGE)
    till(f,140,26)
    street_entry(b,f,65,"res://buildings/morrow_trinkets/entrance/MorrowDoor.tscn",SEAM,BRASS,"#a0afa4")
    f.poly([(0,48),(4,62),(150,62),(156,48)],AWNING,BERRY)
    for x in range(3,148,13):
        f.poly([(x,48),(x+3,61),(x+9,61),(x+7,48)],"#d39884")
        f.poly([(x-2,48),(x+10,48),(x+8,44),(x+2,44)],AWNING,BERRY)
    f.rect(12,63,143,83,TRIM,"#7b7463")
    px,py=f.point(34,72)
    for shift in (0,8):
        f.pen.ellipse((px-8+shift,py-5,px+3+shift,py+5),outline=BERRY,width=2)
    f.pen.polygon([(px-6,py-6),(px-3,py-10),(px,py-6),(px-3,py-3)],"#93ada9",INK)
    lettering(f,60,79,"MORROW",BERRY,2)
    b.roof(body,87)
    b.box((-46,-170,17,-116),89,113,TRIM,"#af9e8a",INK)
    roof_shell(b,(-48,-172,19,-114),113,[(0,0),(.38,9),(1,0)],["#b4ab9c","#a99b91"],along_x=True,seam_step=8)
    b.unit((65,-153,87,-134),89)
    b.box((30,-95,78,-70),89,94,TRIM,SEAM)
    for x in range(33,76,14):
        b.box((x,-92,x+11,-74),94,96,"#91aaa7",SEAM,INK)
    b.save(HERE,"MorrowTrinkets","")
    swing_sheet((26,49),(2,10),lambda s:glazed_leaf(s,SEAM,BRASS,"#aab8af")).save(HERE/"entrance/leaf.png")


if __name__=="__main__":
    build()
