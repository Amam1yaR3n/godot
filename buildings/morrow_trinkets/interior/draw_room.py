"""Morrow's repair bay, tagged repair packets, changeable straps and repaired watches."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"jewelry"))
from room_scene import write_room
from room_parts import shell,INK,IVORY
from repair_shop import draw_furnishings

GREEN="#667d6c";CORAL="#bd8270";WOOD="#98765d";BRASS="#cfad77";BLUE="#636d81"


def build():
    size=(362,228);door=186
    im,p=shell(size,door,GREEN,"#b1987e","#998772",BRASS,True)
    for x in range(12,350,13):
        p.line((x,10,x,48),"#546e60");p.line((x+1,11,x+1,48),"#81927d")
    # Coral portieres tied back at the workshop arch.
    p.rounded_rectangle((14,10,104,56),9,"#716651",INK,2)
    for x,sign in [(17,1),(101,-1)]:
        p.polygon([(x,11),(x+sign*22,11),(x+sign*12,34),(x+sign*8,39),(x+sign*12,55),(x,55)],CORAL,INK)
        for dx in (3,8,13):p.line((x+dx*sign,13,x+3*sign,36),"#a2675d")
        p.line((x+2*sign,37,x+8*sign,39),BRASS,2)
    p.rounded_rectangle((121,4,201,22),4,BLUE,INK,2)
    for x in [148,157]:p.ellipse((x,7,x+13,19),outline=BRASS,width=2)
    # Framed repair diagrams share the wall with the shop's twin-ring sign.
    for x in (215,280):
        p.rectangle((x,12,x+46,42),WOOD,INK)
        p.rectangle((x+3,15,x+43,39),"#d6bc99","#a18368")
        p.ellipse((x+7,20,x+20,34),outline="#87745f")
        p.ellipse((x+11,24,x+16,30),outline="#87745f")
        for dx in (0,5,10):
            p.line((x+23,22+dx,x+37-dx//3,22+dx),"#a08b72")
    p.rectangle((163,144,209,209),BLUE,INK)
    p.rectangle((166,147,206,206),outline=BRASS)
    for x in (171,191):
        p.arc((x,182,x+12,190),0,360,BRASS)
    for y in (150,199):
        for x in (169,197):
            p.rectangle((x,y,x+5,y+5),outline="#a49878")
    im.save(HERE/'room.png')
    draw_furnishings(HERE)
    cases=[("二手腕表",["watch","chrono","watch"],65,(98,173)),("替换表带",["strap","strap","strap"],22,(184,130)),
           ("耳夹与手镯",["earring","bangle","ring"],38,(265,116)),("待取首饰",["parcel","watch","parcel"],95,(246,179))]
    write_room(HERE,"MorrowInterior",size,door,cases,(156,79),(328,179),170,360,
               clerk_depth=25,standing_props=[("customer_chair",34,180,13)])
if __name__=="__main__":build()
