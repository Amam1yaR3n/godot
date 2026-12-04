"""Small fixtures at their actual shelf scale. Draw them onto the shop's own canvas."""
from PIL import Image,ImageDraw

INK="#63524a";BRASS="#c6a371";CREAM="#e6d7b9"


def workshop(folder,watchmaker):
    w,h=80,58;im=Image.new("RGBA",(w,h));p=ImageDraw.Draw(im)
    wood="#80614f" if watchmaker else "#92735b"
    p.rectangle((3,30,76,53),wood,INK);p.rectangle((6,48,10,57),wood,INK);p.rectangle((69,48,73,57),wood,INK)
    p.rectangle((2,23,77,36),"#b29874",INK)
    p.rectangle((8,25,53,33),"#728979","#566d63")
    for x in (8,33,58):
        p.rectangle((x,38,x+17,47),"#a88a68",INK);p.line((x+5,41,x+12,41),BRASS,2)
    p.line([(9,27),(9,17),(20,6),(30,8)],INK,3);p.line([(9,26),(10,17),(20,7),(29,9)],BRASS)
    if watchmaker:
        p.pieslice((23,6,43,21),180,360,"#6e8776",INK);p.line((24,13,41,13),CREAM)
    else:
        p.ellipse((24,6,43,16),"#9eb5a6",INK);p.ellipse((27,8,40,13),"#c2d0bb","#7d9283")
    p.line([(19,31),(27,23),(23,30)],"#d4d2ba");p.line((24,31,32,25),INK)
    p.ellipse((32,23,43,33),BRASS,INK);p.ellipse((34,25,41,31),"#ada79a","#796d64")
    p.line((37,26,37,29),CREAM)
    for x,y in [(48,25),(56,27)]:
        p.ellipse((x-3,y-1,x+3,y+3),"#acb7ab","#696d62")
        p.point((x,y),BRASS)
    p.rectangle((63,16,73,30),wood,INK)
    for x in (65,68,71):
        p.line((x,22,x+1,10),INK);p.line((x,17,x+1,12),BRASS)
    im.save(folder/"workbench.png")


def sundries(folder,name):
    """Countertop displays that stay after the saleable stock has been picked."""
    im=Image.new("RGBA",(58,35));p=ImageDraw.Draw(im)
    if name=="MagpieInterior":
        # Rolled silver cloth and handwritten hang tags grouped beside a divided drawer.
        p.rectangle((2,13,53,32),"#ac8e6e",INK);p.rectangle((5,15,50,26),"#c4aa85",INK)
        for x in (16,27,39):p.line((x,16,x,25),"#9e8060")
        for x in (8,18,32):
            p.polygon([(x,17),(x+6,16),(x+7,21),(x+1,22)],CREAM,INK)
            p.point((x+2,18),INK)
        p.polygon([(31,22),(45,20),(55,28),(48,32),(35,28)],"#a19099","#7e717b")
        p.line((36,25,49,28),"#c3aeb8")
    elif name=="OrlaInterior":
        # Separate wrapping station with a ribbon spindle, wax seal and sun-stamped gift boxes.
        p.rectangle((2,17,55,32),"#9d755a",INK);p.line((4,19,52,19),BRASS)
        for x,y in [(4,11),(16,7)]:
            p.rectangle((x,y,x+13,y+12),"#e5cfaa",INK)
            p.line((x+6,y+1,x+6,y+11),"#a9655d",2);p.line((x+1,y+5,x+12,y+5),"#a9655d")
        p.ellipse((32,12,44,21),"#aa786b",INK);p.ellipse((32,11,44,16),"#c89679",INK)
        p.line([(38,20),(42,24),(47,24)],"#a56560",2)
        p.rectangle((46,16,53,22),BRASS,INK);p.ellipse((48,9,52,17),"#8a6550",INK)
    elif name=="NacreInterior":
        p.rounded_rectangle((3,18,54,32),3,"#d9c6b0",INK)
        for x in (6,24):
            p.rectangle((x,12,x+14,24),"#e3d5c1",INK);p.line((x+8,13,x+8,23),"#a67582",2)
            p.polygon([(x+8,14),(x+3,9),(x+5,8),(x+9,12),(x+12,8),(x+14,10)],"#b78690",INK)
        p.line((43,24,48,10),"#708d78",2)
        for x,y in [(44,11),(50,9),(47,6)]:
            p.ellipse((x-3,y-2,x+3,y+3),CREAM,"#a69888")
        p.ellipse((40,18,51,27),"#83a497",INK)
    im.save(folder/"sundries.png")


def shop_supplies(folder,name,wall):
    # One hand terminal and a coin dish on the cashier's right-hand return.
    cash=Image.open(folder/"cashier.png").convert("RGBA")
    p=ImageDraw.Draw(cash)
    for frame in range(3):
        x=frame*80
        p.polygon([(x+29,32),(x+31,24),(x+40,24),(x+39,33)],"#81948a",INK)
        p.rectangle((x+32,26,x+37,28),"#b7c9b3",INK)
        for dx in (32,35,38):p.point((x+dx,30),CREAM)
        p.ellipse((x+69,24,x+77,29),"#a49a82","#766e62")
        p.point((x+72,26),BRASS);p.point((x+75,27),CREAM)
    cash.save(folder/"cashier.png")

    # Back-wall packaging goods and tools sit outside the walking surface.
    p=ImageDraw.Draw(wall)
    if name=="MagpieInterior":
        p.line((132,19,161,19),"#9c8069",2)
        for x in (136,155):p.arc((x,18,x+4,26),0,180,INK)
        p.polygon([(136,25),(140,25),(142,31),(146,33),(144,47),(129,47),(131,33),(135,31)],"#859183",INK)
        p.rectangle((134,37,141,42),outline="#677a6e")
        p.line((135,26,138,29),"#b3ba9e")
    elif name=="MorrowInterior":
        for x in (109,116):
            p.ellipse((x-3,43,x+4,50),"#a38268",INK);p.arc((x-2,44,x+3,49),10,300,CREAM)
        p.rounded_rectangle((278,46,302,55),2,"#8e9e97",INK)
        p.line((280,49,300,49),"#b5bcb0")
        p.rounded_rectangle((200,43,218,53),4,"#9c8c7b",INK)
        for x in range(203,215,3):p.line((x,46,x+1,48),CREAM)
    elif name=="OrlaInterior":
        for x in (73,79):
            p.ellipse((x-3,35,x+3,41),CREAM,INK)
            p.rectangle((x-3,38,x+3,48),"#d4bc98",INK)
            p.arc((x-2,34,x+2,39),0,350,"#a48365")
        p.polygon([(223,40),(233,40),(236,49),(220,49)],"#ae7871",INK)
        p.line((222,42,234,42),BRASS);p.arc((225,35,232,43),180,360,BRASS)
    elif name=="NacreInterior":
        # Folded ivory pouches and narrow ribbon reels at the gift counter.
        for x,y in ((77,44),(85,47)):
            p.polygon([(x,y),(x+8,y),(x+10,y+7),(x-2,y+7)],"#dfc4c2",INK)
            p.line((x,y+2,x+8,y+2),"#a47986")
        p.ellipse((257,42,270,48),BRASS,INK);p.rectangle((258,45,269,51),"#ab8391",INK)
        p.line((263,51,274,54),"#ab8391",2)
    else:
        p.rounded_rectangle((145,37,167,51),2,"#8c715b",INK)
        for x in (150,162):p.line((x,38,x,50),BRASS,2)
        p.arc((151,32,161,42),180,360,INK,2)
        p.rectangle((154,42,158,46),BRASS,INK)
