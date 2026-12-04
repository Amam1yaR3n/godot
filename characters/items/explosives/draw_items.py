"""Native counter illustrations, palm sprites and the ground-anchored blast sheet."""
from math import cos, sin, pi
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
INK = "#393b36"
STEEL = "#53616a"
SILVER = "#a7b6b8"


def canvas(size):
    image = Image.new("RGBA", size)
    return image, ImageDraw.Draw(image)


def plate(draw, points, color, edge=INK):
    draw.polygon(points, fill=color, outline=edge)


def pin(draw, x, y):
    draw.ellipse((x-3,y-3,x+3,y+3), fill=STEEL, outline=INK)
    draw.line((x-1,y-2,x+1,y-2), fill="#d9dad0")
    draw.point((x+1,y+1), fill=SILVER)


def grenade_counter():
    im, d = canvas((142,144))
    shape = [(53,34),(78,34),(93,43),(105,58),(112,80),(110,98),
             (102,115),(86,128),(75,133),(52,133),(33,125),(19,111),
             (12,93),(12,76),(19,58),(32,43)]
    plate(d,shape,"#565940")
    # Three broad facets sit inside the lip of the olive casting.
    plate(d,[(18,77),(25,61),(39,48),(52,43),(46,62),(37,77),(36,105),(42,119),(27,112),(17,96)],"#777a51","#464936")
    plate(d,[(18,77),(26,60),(41,48),(50,45),(44,61),(36,78),(25,80)],"#99996b","#888b60")
    plate(d,[(39,77),(49,59),(55,49),(75,48),(88,76),(87,104),(77,120),(51,122),(39,106)],"#7a7b50","#484c37")
    plate(d,[(40,78),(53,54),(58,51),(73,51),(84,73),(81,79),(47,83)],"#939460","#85875b")
    d.line([(42,80),(54,58),(58,54)],fill="#b3b281",width=2)
    d.line([(20,76),(29,60),(39,52)],fill="#adae7e",width=2)
    plate(d,[(80,49),(91,49),(102,62),(108,79),(105,98),(95,110),(86,115),(91,103),(91,75)],"#636747","#484c37")
    d.line([(33,117),(49,126),(76,127),(94,116)],fill="#727551",width=2)
    # Cap flange, bevel, shallow recess and side clip.
    plate(d,[(35,39),(44,27),(70,23),(86,27),(97,35),(95,45),(80,53),(53,53),(36,47)],STEEL)
    plate(d,[(36,37),(49,27),(75,25),(91,30),(95,36),(80,44),(52,44)],SILVER)
    plate(d,[(36,38),(52,45),(80,45),(79,51),(53,51),(37,46)],"#839299",STEEL)
    plate(d,[(44,32),(54,23),(69,20),(81,22),(88,27),(86,33),(76,38),(53,38)],"#94a7ac",STEEL)
    d.line([(48,32),(56,26),(67,24)],fill="#c4d3d0",width=2)
    for x in (58,64,70):
        d.line((x,49,x+2,46),fill=STEEL,width=2)
    plate(d,[(87,33),(95,29),(104,32),(109,40),(108,56),(116,66),(115,88),(109,94),(102,92),(102,68),(97,60),(98,43),(88,43)],"#747e84")
    d.line([(103,44),(102,57),(111,67),(110,86)],fill=SILVER,width=2)
    pin(d,95,36)
    # Transparent center of the ring leaves the silhouette open.
    d.ellipse((97,8,126,40),outline=INK,width=6)
    d.ellipse((98,9,125,39),outline="#8d989e",width=3)
    d.arc((98,9,125,39),165,300,fill="#d8dcd7",width=2)
    d.line((99,33,95,37), fill=STEEL,width=3)
    im.save(OUT/"grenade_counter.png")


def sticky_counter():
    im,d = canvas((178,120))
    outline = [(12,43),(24,26),(35,20),(144,20),(157,28),(166,41),
               (166,79),(157,89),(144,95),(32,95),(17,86),(12,78)]
    plate(d,outline,"#414548")
    d.line([(15,73),(30,83),(147,83),(162,70)],fill="#737c7c",width=3)
    plate(d,[(13,46),(25,28),(36,22),(143,22),(155,29),(164,43),(164,68),(153,78),(144,82),(31,82),(15,72)],"#9c5e51")
    plate(d,[(14,46),(27,28),(38,22),(142,22),(154,29),(162,43),(148,58),(30,58)],"#b97865","#694a44")
    plate(d,[(25,44),(35,30),(43,27),(140,27),(150,32),(155,42),(146,51),(34,51)],"#a86556","#885347")
    d.line([(19,44),(29,30),(38,25),(140,25)],fill="#db9b81",width=2)
    d.line([(31,60),(148,60),(158,50)],fill="#c88c71",width=2)
    d.line([(32,78),(143,78)],fill="#865044",width=2)
    for x in (37,42,47,126,131,136):
        d.line((x,72,x+3,66),fill="#714c47",width=2)
    for x in (39,140):
        pin(d,x,45)
    # Folded webbing disappears behind the case at both ends.
    plate(d,[(71,21),(79,16),(102,16),(108,20),(105,27),(103,53),(106,59),(105,89),(100,96),(76,96),(70,89),(69,59)],"#aa8e6e","#504a43")
    plate(d,[(73,52),(76,25),(81,19),(101,19),(104,22),(99,52)],"#c3a47d","#8c765e")
    for y in range(28,50,4):
        d.line((77,y,79,y),fill="#d6ba93")
    plate(d,[(66,51),(72,48),(104,48),(110,52),(110,61),(106,65),(70,65),(66,61)],"#768185")
    d.line([(68,55),(72,51),(104,51),(108,54)],fill=SILVER,width=2)
    plate(d,[(74,54),(101,54),(102,60),(73,60)],"#b19a7a","#5d554b")
    plate(d,[(76,72),(80,69),(98,69),(101,72),(100,79),(77,79)],STEEL)
    d.rectangle((80,72,97,76),fill="#de9b46")
    d.line((81,72,92,72),fill="#ffe2a0",width=2)
    d.line((75,87,101,87),fill="#8d755b")
    im.save(OUT/"sticky_counter.png")


def palm(name, rows, palette):
    im,d = canvas((max(map(len, rows)),len(rows)))
    for y,row in enumerate(rows):
        for x,key in enumerate(row):
            if key != ".":
                d.point((x,y),fill=palette[key])
    im.save(OUT/(name+".png"))


def held_items():
    palette = dict(k=INK,s=STEEL,h=SILVER,b="#72774c",l="#a4a575",a="#535940",w="#cbd1c1")
    rows = [".........kkk..","........kh.hk.",".....kkkkk.sk.","....khhhsskk..","...ksshhsssk..","...kkssssksk..","..kllbllbaksk.",".kllbkllbaksk.",".klbbkbbbaksk.",".kbbbkbbbaask.",".kbbakbbbaakk.","..kaakbbbaak..","...kaabbaak...","....kkaakk....","......kk......"]
    palm("grenade",rows,palette)
    palm("grenade_primed",["."*14,"."*14,".....kkkk....."]+rows[3:],palette)
    palm("pull_ring", ["...kkk...", "..kwwhk..", ".kw...hk.", ".kh...sk.", "..ks.hk..", "...ksk...", "..sh.....", ".sk......"], palette)
    palm("sticky",[".....kkkkk........","...kkrttttkrrrrk..","..kllrtttrrllllrk.",".klrrrtttrrrrrrrk.","krrrrrssssrrrrrrrk","krrrrhtttshrrrrrrk","kaddddttttddddddak","kkadddswwsdddddak.","..kkkkswwskkkkkk..","....kksstskkk....."],dict(k=INK,r="#aa6756",l="#d59274",a="#595757",d="#875348",t="#c5a680",s=STEEL,h=SILVER,w="#ffca71"))


def sticky_warning():
    im,d = canvas((23,17))
    d.ellipse((0,2,22,14), fill=(236,48,37,37))
    d.ellipse((3,4,19,12), fill=(255,57,37,82))
    d.ellipse((6,5,16,11), fill=(255,65,44,150))
    d.rectangle((9,7,13,9), fill="#ff4534")
    d.rectangle((10,7,12,8), fill="#ffddd0")
    im.save(OUT/"sticky_warning.png")


def blast_sheet(sticky=False):
    cell = 144
    sheet = Image.new("RGBA",(cell*12,cell))
    for frame in range(12):
        im,d = canvas((cell,cell))
        cx,base = 72,94
        t = frame/11
        # Each puff follows its own path while the flash opens and the smoke rises.
        for n,(dx,dy,rad) in enumerate([(-34,-7,13),(-20,-26,15),(0,-33,19),(22,-23,16),(35,-6,11),(13,0,12),(-12,1,13)]):
            spread = min(1,0.21+t*2.5)
            x = cx+round(dx*spread+sin(n)*t*5)
            y = base+round(dy*spread-t*(18+n%3*5))
            r = max(0,round(rad*sin(pi*min(1,(t+0.1)/1.1))*(1-max(0,t-0.55))))
            if r < 3:
                continue
            alpha = min(240,round(400*(1-t)))
            d.ellipse((x-r,y-r,x+r,y+r),fill=(98,76,74,alpha))
            d.ellipse((x-r+1,y-r,x+r-3,y+r//3),fill=(153,119,106,alpha))
            d.arc((x-r+2,y-r+1,x+r-4,y+r-3),190,273,fill=(184,148,128,alpha),width=2)
        if frame < 8:
            width = [9,21,34,41,39,31,23,13][frame]
            rise = [12,26,42,50,46,38,28,19][frame]
            x,y = cx,base-frame*2
            # Billowing fire lobes overlap at the base and separate as they cool.
            lobes = [(-.60,-.28,.39),(-.31,-.51,.45),(.06,-.71,.48),
                     (.46,-.50,.40),(.70,-.22,.34),(.22,-.16,.47),(-.25,-.10,.43)]
            bulbs = []
            for dx,dy,radius in lobes:
                px = x+round(dx*width*(.78 if sticky else 1))
                py = y+round(dy*rise*(1.23 if sticky else 1))
                bulbs.append((px,py,max(2,round(width*radius))))
            # Unite the outer silhouette before painting any interior overlap.
            for px,py,r in bulbs:
                d.ellipse((px-r,py-r,px+r,py+r),fill="#b45740")
            for px,py,r in bulbs:
                d.ellipse((px-r+1,py-r+1,px+r-1,py+round(.68*r)),fill="#ef8846")
            # A continuous hot core branches sideways, leaving open red scallops above.
            fire = [(-.78,-.28),(-.57,-.34),(-.38,-.20),(-.45,-.50),
                    (-.30,-.68),(-.27,-.45),(-.10,-.36),(.04,-.55),(.19,-.83),
                    (.25,-.62),(.18,-.37),(.32,-.29),(.57,-.45),(.51,-.28),
                    (.72,-.32),(.56,-.12),(.29,.04),(-.12,.11),(-.48,.03)]
            for mul,col,offset in [(1,"#ffbd5d",0),(.57,"#ffe9a6",2)]:
                d.polygon([(x+round(dx*width*mul),y+round(dy*rise*mul)+offset)
                           for dx,dy in fire],fill=col)
            for j in (0, 2, 4):
                px,py,r = bulbs[j]
                d.arc((px-r+2,py-r+1,px+r-2,py+r-2),210,280,fill="#ffc16a",width=2)
            if frame < 5:
                for dx,dy in ((-.92,-.54),(-.26,-1.18),(.83,-.85),(1.08,-.23)):
                    px = x+round(dx*width)
                    py = y+round(dy*rise)
                    d.polygon([(px,py),(px+round(dx*7),py-6),(px+4,py+3),(px,py+7)],fill="#ffb759")
        for n in range(11):
            angle = (n*2.399)+0.3
            x = cx+round(cos(angle)*(18+t*45))
            y = base-11+round(sin(angle)*(8+t*32)-22*sin(pi*t))
            if frame in range(1,9) and (n+frame)%5:
                d.line((x,y,x+round(cos(angle)*3),y-2),fill="#f8bb74",width=2 if frame<5 else 1)
        sheet.paste(im,(cell*frame,0))
    sheet.save(OUT/("sticky_blast.png" if sticky else "blast.png"))


if __name__ == "__main__":
    grenade_counter()
    sticky_counter()
    held_items()
    sticky_warning()
    blast_sheet()
    blast_sheet(sticky=True)
