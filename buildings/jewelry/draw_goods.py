"""Inventory icons reuse the silhouettes actually present on the shop trays."""
from pathlib import Path
from PIL import Image,ImageDraw
from draw_fittings import sprite,GOLD,SILVER

HERE=Path(__file__).resolve().parent
KINDS=["ring","earring","bangle","chain","pearls","pendant","brooch","watch","pocket","chrono","strap","parcel","cash","box","tiara","triple","hunter"]
def build():
    atlas=Image.new("RGBA",(len(KINDS)*24,48))
    for row,metal in enumerate((SILVER,GOLD)):
        for i,kind in enumerate(KINDS):
            if kind not in ("box","cash","tiara","triple","hunter"):
                icon=sprite(kind,metal)
            else:
                icon=Image.new("RGBA",(24,24));p=ImageDraw.Draw(icon)
                if kind=="hunter":
                    icon.alpha_composite(sprite("pocket",metal))
                    p.ellipse((0,8,8,18),"#7e97ab",metal[0])
                    p.arc((1,10,7,17),180,330,metal[2])
                elif kind=="triple":
                    for j in range(3):
                        p.arc((3-j,4+j,20+j,14+3*j),0,180,"#756772",3)
                        p.arc((3-j,4+j,20+j,14+3*j),0,180,"#e7dcc7")
                        for x in (6,11,16):p.point((x,13+3*j),metal[2])
                elif kind=="cash":
                    for x,y in ((2,9),(4,7),(6,5)):
                        p.rectangle((x,y,x+14,y+9),"#9ba784","#525d51")
                        p.line((x+7,y+1,x+7,y+8),"#e3cf99",2)
                elif kind=="box":
                    p.rounded_rectangle((2,6,21,19),2,"#987761","#554a45");p.line((3,10,20,10),"#715b51")
                    p.rectangle((10,9,13,13),"#c9aa78","#735f48")
                else:
                    for x in (4,9,14):
                        p.polygon([(x-2,16),(x+2,5 if x==9 else 8),(x+6,16)],"#bdbba5","#a3835d")
                        p.rectangle((x+1,11,x+3,14),"#82b4a2")
                    p.arc((2,12,21,20),0,180,"#d7b778",2)
            atlas.alpha_composite(icon,(24*i,24*row))
    atlas.save(HERE/'goods.png')
if __name__=="__main__":build()
