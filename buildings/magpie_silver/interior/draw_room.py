"""MAGPIE's brick salesroom, repairs drawer, mechanical scale and secondhand stock."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"jewelry"))
from draw_envelope import draw as draw_envelope
from consignment import draw_furnishings
from room_scene import write_room

INK="#59473e"
WOOD="#8f7058"
BRASS="#c6a771"
CREAM="#ece1bc"
SAGE="#798678"
PLUM="#795f73"


def floor_and_walls():
    im=Image.new("RGBA",(330,222));p=ImageDraw.Draw(im)
    p.rectangle((4,6,325,214),"#64574d",INK)
    p.rectangle((8,56,321,209),"#8d9784")
    for j,y in enumerate(range(61,209,9)):
        p.line((9,y,320,y),"#748171")
        for x in range(12+(j*23)%51,320,52):
            p.line((x,y-7,x,y-1),"#798575")
            if x<311:p.line((x+3,y-1,x+8,y-1),"#99a08a")
    p.rectangle((5,5,324,55),"#a7836c",INK)
    for j,y in enumerate(range(7,53,8)):
        for i,x in enumerate(range(-9+12*(j%2),325,24)):
            l,r=max(7,x),min(x+21,322)
            if l>=r:continue
            p.rectangle((l,y,r,y+5),["#b38770","#b98e74","#ad836e"][(i+j)%3])
            p.line((l,y,r,y),"#c0987c")
    p.rectangle((5,1,324,6),WOOD,INK);p.line((8,2,321,2),BRASS)
    p.rectangle((6,50,323,57),WOOD,INK)
    for x in [5,319]:
        p.rectangle((x,53,x+5,210),"#887460",INK)
        p.line((x+2,54,x+2,207),"#b09979")
    for l,r in [(6,39),(83,324)]:
        p.rectangle((l,207,r,217),WOOD,INK);p.line((l+1,208,r-1,208),BRASS)
        p.rectangle((l+3,211,r-3,214),"#7f705d")
    p.rectangle((40,205,82,218),"#ad987e",INK)
    p.rectangle((43,193,79,203),PLUM,"#665359")
    p.rectangle((46,195,76,201),outline="#aa9295")
    # Hand-painted bird and ring above the old weighing counter.
    p.rounded_rectangle((19,13,82,38),5,"#d7c49e",INK,2)
    p.polygon([(28,31),(44,23),(50,17),(56,17),(59,20),(65,21),(58,23),(54,29),(45,30)],"#4d5150")
    p.polygon([(36,28),(47,23),(52,22),(47,26)],CREAM)
    p.point((55,19),CREAM);p.ellipse((62,21,68,28),outline="#967448",width=2)
    # Worn paint follows the board grain near the entry and the side of the tills.
    for x,y,length in ((37,170,9),(45,169,5),(46,180,11),(75,167,7),(102,112,13),
                       (144,99,5),(199,139,7),(30,124,9),(232,180,14),(264,171,6)):
        p.line((x,y,x+length,y),"#ab9980")
        p.line((x+2,y+1,x+length-2,y+1),"#a39c83")
    for x,y in ((14,37),(103,9),(174,37),(264,17),(303,30)):
        p.line([(x,y),(x+2,y+1),(x+5,y+1)],"#9d7360")
    im.save(HERE/'room.png')


def build():
    floor_and_walls()
    draw_envelope()
    draw_furnishings(HERE)
    cases=[("银戒与耳环",["ring","earring","ring"],280,(118,124)),
           ("旧银链与胸针",["chain","brooch","pendant"],440,(233,123)),
           ("寄售腕表与银镯",["watch","bangle","watch"],680,(169,176))]
    write_room(HERE,"MagpieInterior",(330,222),60,cases,(52,86),220,clerk_depth=25,
               wall_props=[("Ticket1","repair_envelope",90,18),("Ticket2","repair_envelope",100,21),
                           ("Ticket3","repair_envelope",111,16)])
if __name__=="__main__":build()
