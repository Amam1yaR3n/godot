"""Magpie Silver, the second-hand dealer on Saltmeadow Road."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering, roof_shell
from shop_fittings import showcase, till, street_entry, glazed_leaf
from swing_door import swing_sheet

BRICK, MORTAR, CREAM = "#af8071","#997e6f","#e4cdad"
BLUE, DARK = "#70817e","#4a5658"
WALNUT, BRASS = "#90725e","#c5ad84"


def build():
    b=Building("Front")
    hall=(-97,-174,68,0)
    annex=(68,-145,97,-14)
    b.ground((-100,-178,100,15))
    b.shadow(hall,annex)
    b.layer("ParcelRoom",annex,solid=True)
    b.box(annex,0,51,BLUE,"#899390",DARK)
    g=Facade(b,annex)
    for x in range(3,27,5):
        g.line(x,2,x,49,"#748481")
    g.window(5,24,17,39,2,"#889e9b")
    b.roof(annex,53)
    b.layer("SilverShop",hall,solid=True)
    b.box(hall,0,83,CREAM,BRICK,DARK)
    f=Facade(b,hall)
    for i,h in enumerate(range(4,82,8)):
        f.line(1,h,164,h,MORTAR)
        for x in range(8+10*(i%2),164,20):
            f.line(x,h+1,x,h+7,MORTAR)
    street_entry(b,f,27,"res://buildings/magpie_silver/entrance/MagpieDoor.tscn",WALNUT,BRASS,BLUE)
    for l,r,items in ((46,102,("rings","rings","brooch")),(105,157,("chain","watch","bangles"))):
        showcase(f,l,r,8,53,items,glass="#66746e",trim=CREAM,velvet="#866774")
    till(f,92,29)
    f.rect(4,56,160,79,BRASS,DARK)
    f.rect(6,58,158,77,DARK)
    x,y=f.point(30,69)
    # Swept tail, cream wing and a silver ring in the magpie's bill.
    f.pen.polygon([(x-16,y+6),(x-5,y-1),(x,y-6),(x+6,y-6),(x+9,y-3),
                   (x+14,y-2),(x+8,y),(x+3,y+6),(x-4,y+6)],"#c0baa6")
    f.pen.polygon([(x-14,y+5),(x-3,y),(x+3,y-1),(x-1,y+4)],DARK)
    f.pen.point((x+5,y-4),CREAM)
    f.pen.ellipse((x+10,y-1,x+16,y+5),outline=CREAM)
    lettering(f,68,74,"MAGPIE",CREAM,2)
    roof_shell(b,(-99,-176,70,2),82,[(0,0),(.36,18),(.42,19),(1,0)],["#a3a69e","#b9b9a9","#929994"],along_x=True,seam_step=17)
    b.box((38,-135,50,-117),92,111,CREAM,BRICK,DARK)
    b.box((36,-137,52,-115),111,114,"#c3b7a1","#998e7f",DARK)
    for x in (39,46):b.box((x,-132,x+3,-125),114,119,"#ad9982",BRICK,DARK)
    b.save(HERE,"MagpieSilver","")
    swing_sheet((26,49),(2,10),lambda s:glazed_leaf(s,WALNUT,BRASS,"#91a39b")).save(HERE/"entrance/leaf.png")


if __name__=="__main__":
    build()
