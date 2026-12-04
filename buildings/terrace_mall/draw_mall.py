"""Terrace Mall, painted directly in native pixels in the island projection."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building, Facade, corners, VIEWS, INK, TRIM, FRAME

import oriel

STONE, IVORY, LIP = "#dec8a9", "#f0dfbd", "#faf0d4"
SHADE, GROUT, TILE = "#ad9984", "#c7b49b", "#e3d4b9"
TEAL, PATINA, GLASS = "#527b74", "#79a197", "#6e9490"
BRASS, GOLD, CORAL = "#b09164", "#e4c58c", "#c98775"
LEAF, SAGE, BUD = "#627952", "#8da36b", "#d69b89"
BASE = (-246, -130, 246, 116)
SHOPS = (-209, -118, 209, 12)
PAVILION = (-141, -106, 141, -8)
DECK, UPPER, EAVES = 76, 145, 195


def outline(b, rect, z, color, edge=TRIM):
    b.face([(*point, z) for point in corners(rect)], color, edge)


def cornice(b, rect, h):
    l, t, r, s = rect
    b.box((l-2, t-2, r+2, s+2), h-6, h-3, STONE, SHADE)
    b.box((l-3, t-3, r+3, s+3), h-3, h, LIP, IVORY)


def terrace(b, rect, z):
    cornice(b, rect, z)
    l, t, r, s = rect
    outline(b, rect, z, TILE)
    for j, y in enumerate(range(t+11, s, 18)):
        b.line([(l+1, y, z), (r-1, y, z)], GROUT)
        for x in range(l+12+(j % 2)*14, r-1, 30):
            b.line([(x, max(t+1, y-17), z), (x, y, z)], GROUT)


def stonework(f, height, low=0):
    f.rect(1, low+1, f.width-1, low+6, SHADE)
    for i, h in enumerate(range(low+18, height-8, 19)):
        f.line(2, h, f.width-2, h, GROUT)
        for x in range(16+22*(i % 2), f.width-1, 53):
            f.line(x, h, x, min(h+18, height-7), GROUT)


def glass(f, x, w, bottom, top, count):
    f.rect(x, bottom, x+w, top, IVORY, TRIM)
    f.rect(x+2, bottom+2, x+w-2, top-2, GLASS, FRAME)
    for i in range(count):
        a = x+3+(w-5)*i//count
        end = x+2+(w-5)*(i+1)//count
        f.rect(a, bottom+3, end, top-3, [GLASS, "#759c95", "#688e88"][i % 3])
        f.poly([(a+1, bottom+7), (a+7, bottom+13), (a+7, bottom+16),
                (a+1, bottom+10)], "#94b1a4")
        if i:
            f.line(a, bottom+2, a, top-2, FRAME, 2)
    f.line(x+2, top-11, x+w-2, top-11, FRAME)


def valance(f, x, w, h, stripe=True):
    f.poly([(x-2,h-4),(x+2,h+9),(x+w-2,h+9),(x+w+2,h-4)], PATINA, FRAME)
    for i, start in enumerate(range(x+3,x+w-6,10)):
        if stripe and i % 2 == 0:
            f.poly([(start-1,h-3),(start+1,h+8),(start+8,h+8),(start+8,h-3)], IVORY)
    f.rect(x-2,h-7,x+w+2,h-4,TEAL,FRAME)
    if stripe:
        for a in range(x+2,x+w-6,20):
            f.rect(a,h-6,a+7,h-4,STONE)


def wares(f, x, h, shop_type, variant):
    if shop_type == 0:
        f.poly([(x-9,h+15),(x-4,h+19),(x+4,h+19),(x+9,h+15),
                (x+6,h+10),(x+4,h+12),(x+4,h+2),(x-4,h+2),
                (x-4,h+12),(x-6,h+10)], (IVORY, CORAL, "#92a89b")[variant], TRIM)
    elif shop_type == 1:
        f.rect(x-3,h+10,x+3,h+15,BRASS,INK)
        f.rect(x-1,h+10,x+1,h+13,GLASS)
        f.poly([(x-6,h+10),(x+6,h+10),(x+8,h+1),(x-8,h+1)],(GOLD, CORAL, STONE)[variant],TRIM)
    elif shop_type == 2:
        f.poly([(x-7,h+11),(x-3,h+10),(x,h+6),(x+6,h+5),(x+8,h+3),
                (x+8,h+1),(x-7,h+1)], (IVORY, PATINA, CORAL)[variant], INK)
        f.line(x-6,h+2,x+7,h+2,IVORY)
    else:
        f.poly([(x-3,h+15),(x+3,h+15),(x+2,h+12),(x+6,h+7),(x+4,h+1),
                (x-4,h+1),(x-6,h+7),(x-2,h+12)], (CORAL, IVORY, PATINA)[variant], TRIM)
    f.line(x-11,h,x+11,h,IVORY,2)


def shop(f, x, w, low, display, stripe=True):
    glass(f,x,w,low+7,low+51,3)
    is_entry = stripe and display in (1,2) and w > 70
    # Individual merchandise rests on a timber plinth, behind the mullions.
    for j in range(3):
        left = x+4+j*(w-6)//3
        right = x+1+(j+1)*(w-6)//3
        f.rect(left,low+10,right,low+37,["#b19a7c","#a49e83","#ac998c"][display%3])
        f.rect(left,low+10,right,low+14,BRASS)
        f.line(left,low+35,right,low+35,GOLD)
        wares(f,(left+right)//2,low+15,(display+int(not stripe))%4,j)
        f.line(right-2,low+25,right,low+28,"#bfc1a7")
    if is_entry:
        f.door(x+(w-23 if display==1 else 0),23,h=49)
    valance(f,x+1,w-2,low+54,stripe)
    if not stripe:
        # Embroidered shop motif on the solid upper awnings.
        k=x+w//2
        if display%2:
            f.rect(k-3,low+55,k+3,low+58,IVORY)
            f.line(k,low+54,k,low+60,BRASS)
        else:
            f.poly([(k-5,low+57),(k-2,low+61),(k+2,low+61),
                    (k+5,low+57),(k+2,low+56),(k+2,low+54),(k-2,low+54)],IVORY)


def lantern(f, x, h):
    f.rect(x-2,h+1,x+2,h+10,GOLD,INK)
    f.line(x-3,h+10,x+3,h+10,FRAME,2)
    f.line(x-1,h+12,x+1,h+12,FRAME)
    f.line(x,h+3,x,h+8,LIP)


def plants(b, rect, z):
    l,t,r,s = rect
    b.box(rect,z,z+8,IVORY,STONE)
    outline(b,(l+2,t+2,r-2,s-2),z+8,"#716b50")
    pen = b.pen
    clumps = [(x,y) for y in range(t+4,s-1,9) for x in range(l+5,r-2,8)]
    clumps.sort(key=lambda pos: b.project(*pos)[1])
    for j,(x,y) in enumerate(clumps):
        cx, cy = b.project(x+(j%3)-1,y,z+13+(j*7 % 5))
        pen.polygon([(cx-6,cy+3),(cx-6,cy),(cx-3,cy-4),(cx,cy-4),
                     (cx+2,cy-6),(cx+5,cy-4),(cx+7,cy),(cx+5,cy+4)],
                    LEAF, "#5a6b4e")
        pen.rectangle((cx-3,cy-3,cx,cy-1),SAGE)
        pen.line((cx-4,cy,cx-2,cy),SAGE)
        if j % 3 != 1:
            pen.rectangle((cx+1,cy-2,cx+3,cy),BUD if j%2 else GOLD)


def sail(f, cx, bottom):
    # Stone arch frame and a single sail identify the same tenant at both levels.
    path = [(-22,0),(-22,12),(-18,19),(-11,24),(0,26),
            (11,24),(18,19),(22,12),(22,0)]
    f.poly([(cx+x,bottom+h) for x,h in path],IVORY,TRIM)
    f.poly([(cx+round(.82*x),bottom+2+round(.80*h)) for x,h in path],TEAL,FRAME)
    f.poly([(cx-9,bottom+8),(cx-1,bottom+18),(cx-1,bottom+8)],IVORY)
    f.poly([(cx+1,bottom+10),(cx+1,bottom+19),(cx+7,bottom+10)],GOLD)
    f.line(cx-9,bottom+6,cx+8,bottom+6,IVORY)


def roof(b):
    l,t,r,s = PAVILION
    ridge = (-113,-81,113,-36)
    lower = corners((l-1,t-1,r+1,s+1))
    higher = corners(ridge)
    faces = list(range(4))
    faces.sort(key=lambda i: sum(b.project(*lower[j])[1] for j in (i,(i+1)%4)))
    for i in faces:
        j = (i+1)%4
        pts = [(*lower[i],EAVES),(*lower[j],EAVES),(*higher[j],215),(*higher[i],215)]
        b.face(pts, ["#78998e","#68897f","#6d9288","#89a89a"][i],FRAME)
        if i in (0,2):
            for x in range(-100,115,27):
                b.line([(x,lower[i][1],EAVES+1),(x,higher[i][1],214)],"#5e837a")
    outline(b,ridge,215,PATINA,FRAME)
    for x in (-57,46):
        b.box((x,-76,x+24,-51),215,219,IVORY,TRIM)
        outline(b,(x+3,-73,x+21,-54),219,GLASS,FRAME)
        b.line([(x+12,-72,219),(x+12,-55,219)],IVORY,2)


def parasol(b, x, y, z):
    cx, cy = b.project(x,y,z)
    pen = b.pen
    for dx in (-17,17):
        pen.rectangle((cx+dx-4,cy-9,cx+dx+4,cy-6),BRASS,INK)
        pen.line((cx+dx-3,cy-6,cx+dx-3,cy),INK,2)
        pen.line((cx+dx+3,cy-6,cx+dx+3,cy),INK,2)
        pen.rectangle((cx+dx-4,cy-16,cx+dx+4,cy-11),GOLD,TRIM)
    pen.line((cx,cy-16,cx,cy-2),FRAME,2)
    pen.ellipse((cx-13,cy-19,cx+13,cy-12),BRASS,INK)
    pen.line((cx-8,cy-17,cx+6,cy-17),GOLD)
    pen.line((cx,cy-16,cx,cy-43),TRIM,2)
    pen.polygon([(cx-25,cy-33),(cx-17,cy-38),(cx-2,cy-47),
                 (cx+2,cy-47),(cx+17,cy-38),(cx+25,cy-33),
                 (cx+13,cy-30),(cx-12,cy-30)],IVORY,INK)
    pen.polygon([(cx,cy-46),(cx+19,cy-36),(cx+24,cy-33),
                 (cx+13,cy-31)],STONE)
    pen.line((cx,cy-46,cx-12,cy-31),GROUT)
    pen.line((cx-19,cy-34,cx-7,cy-41),LIP)
    pen.rectangle((cx-1,cy-49,cx+1,cy-47),BRASS)



def rear_services(f):
    f.shutter(193,293,52)
    valance(f,192,102,58,False)
    for x in (15,119,445):
        f.door(x,24,h=48,glass=False)
        valance(f,x-1,26,52,False)
    for x,w in ((51,57),(310,64)):
        glass(f,x,w,27,53,4)
    for x in (381,408):
        f.rect(x,1,x+21,32,GROUT,INK)
        for h in range(7,25,4):
            f.line(x+3,h,x+18,h,TRIM)
    for x in (74,93,332):
        f.rect(x,1,x+17,14,GOLD,TRIM)
        f.line(x+7,2,x+7,13,BRASS)
    for x in (184,301):
        lantern(f,x,42)


def entry(f, x, low):
    arch=[(-31,0),(-31,45),(-27,54),(-19,60),(-9,63),(9,63),
          (19,60),(27,54),(31,45),(31,0)]
    f.poly([(x+dx,low+h) for dx,h in arch],IVORY,TRIM)
    f.poly([(x+round(dx*.83),low+round(h*.91)) for dx,h in arch],FRAME,INK)
    f.door(x-24,24,b=low+1,h=49)
    f.door(x,24,b=low+1,h=49)
    for dx in (-32,26):
        f.rect(x+dx,low+1,x+dx+6,low+8,STONE,TRIM)
        f.line(x+dx+1,low+10,x+dx+1,low+44,LIP)


def inscription(f):
    # Native 3 × 5 capitals cut into the pavilion's wide central brass panel.
    glyphs = {"P":(6,5,6,4,4), "A":(2,5,7,5,5), "L":(4,4,4,4,7),
              "M":(5,7,7,5,5), "T":(7,2,2,2,2), "E":(7,4,6,4,7),
              "R":(6,5,6,5,5), "C":(3,4,4,4,3)}
    cx,cy=f.point(141,UPPER+24)
    f.pen.rectangle((cx-34,cy-6,cx+34,cy+6),GOLD,TRIM)
    f.pen.rectangle((cx-32,cy-4,cx+32,cy+4),TEAL,FRAME)
    x=cx-23
    for ch in "PALMA TERRACE":
        for j,row in enumerate(glyphs.get(ch,())):
            for i in range(3):
                if row & (4>>i):
                    f.pen.point((x+i,cy-2+j),LIP)
        x+=4


def paint(b):
    b.ground((-250,-136,250,189))
    b.shadow(BASE)
    # Sort the front body at the far edge of the walkable deck. The arcade
    # rail and cafe furniture have their own foot points on the elevated floor.
    depth_rect = (-246,-130,246,-92) if b.view == "Front" else BASE
    b.layer("Mall", depth_rect)
    b.box(BASE,0,DECK,STONE,STONE)
    f = Facade(b,BASE)
    stonework(f,DECK)
    if b.view == "Front":
        for i,(x,w) in enumerate(((12,87),(109,86),(297,86),(393,87))):
            if i == 3:
                oriel.storefront(f,x)
                b.instance("OrielEntrance","res://buildings/terrace_mall/entrance/OrielDoor.tscn",x+74+BASE[0],117)
            else:
                shop(f,x,w,0,i)
        for x in (104,204,288,388):
            lantern(f,x,40)
    elif b.view == "Back":
        rear_services(f)
    else:
        for i,x in enumerate((10,70,130)):
            shop(f,x,51,0,i)
        f.door(207,h=47,glass=False)
        lantern(f,201,40)
    terrace(b,BASE,DECK)

    if b.view != "Front":
        for l,r in ((-243,-214),(214,243)):
            plants(b,(l,-36,r,89),DECK)
        if b.view == "Back":
            b.rail((-244,-127),(244,-127),DECK)
        else:
            parasol(b,155,53,DECK)
            b.rail((-244,15),(-244,114),DECK)
    b.box(SHOPS,DECK,UPPER,IVORY,STONE)
    f = Facade(b,SHOPS)
    stonework(f,UPPER,DECK)
    if b.view == "Front":
        for i,x in enumerate((10,103,235,329)):
            shop(f,x,77,DECK,i,False)
        entry(f,209,DECK)
        for x in (96,184,233,321):
            lantern(f,x,DECK+35)
    elif b.view == "Back":
        for x in (16,156,296):
            glass(f,x,104,DECK+15,UPPER-15,5)
    else:
        glass(f,9,65,DECK+13,UPPER-14,3)
        f.door(93,23,b=DECK,h=47)
        valance(f,9,65,UPPER-12,False)
    terrace(b,SHOPS,UPPER)
    if b.view == "Front":
        sail(f,209,UPPER-12)
    for l,r in ((-206,-150),(150,206)):
        plants(b,(l,-17,r,8),UPPER)

    b.box(PAVILION,UPPER,EAVES,IVORY,STONE)
    f = Facade(b,PAVILION)
    for x in range(8,f.width-40,57):
        glass(f,x,41,UPPER+9,EAVES-10,3)
    if b.view == "Front":
        inscription(f)
    cornice(b,PAVILION,EAVES)
    roof(b)
    for x in (-180,160):
        b.unit((x,-102,x+19,-85),UPPER)

    if b.view == "Front":
        for l,r in ((-243,-214),(214,243)):
            plants(b,(l,-36,r,89),DECK)
    else:
        b.solids.append(("MallWalls",BASE))

    stairs = (-38,115,38,184)
    if b.view == "Front":
        # Traversable screen-plane: the main doors meet the landing at y=-54.
        # The flanking solids close the vertical drop without filling the stair.
        b.solids.extend([
            ("UpperShops",(-246,-130,246,-90)),
            ("WestParapet",(-246,-90,-213,116)),
            ("EastParapet",(213,-90,246,116)),
            ("WestArcade",(-246,12,-38,116)),
            ("EastArcade",(38,12,246,116)),
            ("WestStringer",(-43,116,-37,184)),
            ("EastStringer",(37,116,43,184)),
        ])
        for side,x in (("West",-158),("East",158)):
            # A tabletop casts a short occlusion edge at its projected feet.
            y=55
            screen_y=y-DECK*4/3
            b.layer(side+"Cafe",(x-20,screen_y-2,x+20,screen_y))
            parasol(b,x,y,DECK)
            b.solids.append((side+"Table",(x-16,screen_y-7,x+16,screen_y+4)))
        b.layer("Balustrades",(-246,10,246,16))
    if b.view != "Back":
        if b.view == "Side":
            plants(b,(214,-36,243,89),DECK)
            b.rail((244,15),(244,114),DECK)
        for l,r in ((-244,-42),(42,244)):
            b.rail((l,115),(r,115),DECK,11)
            b.box((l,110,r,117),DECK+9,DECK+12,LIP,STONE)
            for x in (l,r-5):
                b.box((x,108,x+5,119),DECK,DECK+15,IVORY,STONE)
            for x in (l+18,r-46):
                plants(b,(x,102,x+29,115),DECK)
        if b.view == "Front":
            b.layer("Staircase",(-38,-100,38,-90))
        if b.view == "Front":
            l,top,r,bottom=stairs
            for i in range(17):
                y0=bottom-(bottom-top)*i/17
                y1=bottom-(bottom-top)*(i+1)/17
                h0,h1=DECK*i/17,DECK*(i+1)/17
                b.face([(l,y0,h0),(r,y0,h0),(r,y0,h1),(l,y0,h1)],SHADE)
                b.face([(l,y0,h1),(r,y0,h1),(r,y1,h1),(l,y1,h1)],IVORY)
                b.line([(l+2,y0,h1),(r-2,y0,h1)],LIP)
                b.line([(l+3,y1,h1),(l+8,y1,h1)],GROUT)
        else:
            # Visible east stringer closes the ends of the treads in profile.
            b.face([(38,115,0),(38,185,0),(38,115,DECK)],STONE,TRIM)
            for i in range(18):
                y = 184-69*i/18
                h = (i+1)*DECK/18
                outline(b,(-38,y-69/18,38,y),h,IVORY,TRIM)
        for x in ((-40,37) if b.view == "Front" else (37,)):
            for i in range(18):
                y=184-(i+0.5)*69/18
                b.box((x,y-2,x+4,y+2),i*DECK/18,(i+1)*DECK/18+5,IVORY,STONE)
            b.line([(x+2,184,9),(x+2,115,DECK+9)],BRASS,2)
            for y,h in ((183,0),(150,36),(116,DECK)):
                b.box((x-2,y-3,x+6,y+3),h,h+13,IVORY,STONE)
                b.box((x-3,y-4,x+7,y+4),h+11,h+14,LIP,IVORY)
        if b.view=="Side":
            b.solids.append(("Stairs",stairs))
    if b.view=="Front":
        # Central twin bollards leave pedestrian gaps and exclude cars.
        for x in (-11,11):
            r=(x-2,183,x+2,187)
            b.layer("EntryPost"+("West" if x<0 else "East"),r,solid=True)
            b.box(r,0,13,IVORY,FRAME)
            b.box(r,9,11,BRASS,GOLD)


if __name__ == "__main__":
    oriel.draw_leaf()
    for view in VIEWS:
        building = Building(view)
        paint(building)
        building.save(HERE,"TerraceMall","")
