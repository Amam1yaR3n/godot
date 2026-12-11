"""Shipway Street watchmaker. Each case is composed at its own native size and baseline."""
from math import cos, sin, tau
from pixel_furniture import canvas, glass, strip

EDGE="#433438"
JOIN="#614439"
SHADE="#694337"
NUT="#8e5c44"
HONEY="#b58259"
POLISH="#ce9e72"
BRASS="#bd9356"
GOLD="#e1bb73"
CREAM="#f0dab0"
FELT="#3e5a50"
MOSS="#687b62"
WINE="#774958"
PLEAT="#a66e77"
BLUE="#577886"
SILVER="#c3c5b2"


def plinth(d, box):
    x,y,r,b=box
    d.rectangle(box,NUT,EDGE)
    d.line((x+1,y+1,r-1,y+1),POLISH)
    d.line((x+1,b-1,r-1,b-1),SHADE)


def drawer(d,x,y,w,h):
    d.rectangle((x,y,x+w,y+h),SHADE,JOIN)
    d.line((x+1,y+1,x+w-1,y+1),HONEY)
    middle=x+w//2
    d.line((middle-2,y+h//2,middle+2,y+h//2),BRASS)
    d.point((middle-1,y+h//2),GOLD)


def watch(d,x,y,metal=BRASS,square=False,strap=SHADE,chrono=False):
    d.rounded_rectangle((x-3,y-9,x+3,y+9),2,strap,JOIN)
    d.line((x-1,y-8,x+1,y-8),metal)
    d.line((x-1,y+7,x+1,y+7),metal)
    if square:
        d.rectangle((x-5,y-5,x+5,y+5),metal,EDGE)
        d.rectangle((x-3,y-4,x+3,y+4),CREAM,JOIN)
    else:
        d.ellipse((x-6,y-6,x+6,y+6),metal,EDGE)
        d.ellipse((x-4,y-4,x+4,y+4),CREAM,JOIN)
    d.line([(x-2,y-2),(x,y),(x+2,y-3)],EDGE)
    if chrono:
        for dx,dy in [(-2,2),(2,1)]:
            d.point((x+dx,y+dy),BLUE)
    d.point((x+5,y),GOLD)


def gem(d,x,y,r,color):
    d.polygon([(x-r,y),(x-1,y-r),(x+2,y-r),(x+r,y),(x,y+r)],color,JOIN)
    d.line((x-r+2,y-1,x,y-r+1),CREAM)


def blossom(d,x,y,r,color):
    for i in range(5):
        xx=x+round(cos(i*tau/5)*r)
        yy=y+round(sin(i*tau/5)*r)
        d.ellipse((xx-2,yy-2,xx+2,yy+2),color,BRASS)
    d.ellipse((x-2,y-2,x+2,y+2),GOLD,JOIN)


def watch_cabinet(state):
    im,d=canvas((78,52))
    for x in (4,67):
        d.rectangle((x,45,x+6,51),SHADE,EDGE)
    d.rounded_rectangle((2,23,75,48),3,NUT,EDGE)
    d.rectangle((5,31,72,45),SHADE,JOIN)
    d.polygon([(2,26),(6,5),(70,5),(75,26),(74,32),(3,32)],BRASS,EDGE)
    d.polygon([(5,26),(9,8),(67,8),(72,26)],FELT,JOIN)
    for i,(x,y) in enumerate(((17,18),(38,16),(59,20))):
        d.rounded_rectangle((x-8,y-8,x+8,y+8),3,"#9b7460",JOIN)
        d.line((x-6,y+6,x+5,y+6),HONEY)
        if state==0 or (state==1 and i==2):
            watch(d,x,y,SILVER if i==0 else BRASS,i==0)
    for x in (14,59):
        d.rectangle((x,32,x+4,46),HONEY,JOIN)
        d.rectangle((x-1,34,x+5,38),BRASS,JOIN)
        d.point((x+1,35),CREAM)
    d.arc((28,33,49,43),0,180,EDGE,3)
    d.arc((29,33,48,42),5,175,HONEY)
    for x in (3,70):
        d.rectangle((x,26,x+4,32),BRASS,JOIN)
        d.point((x+1,27),CREAM)
    return im


def chain_stand(state):
    im,d=canvas((64,66))
    plinth(d,(1,60,62,65))
    d.rectangle((4,46,59,62),NUT,EDGE)
    for x in (6,24,42):
        for y in (47,54): drawer(d,x,y,15,6)
    d.rectangle((7,11,56,46),FELT,JOIN)
    d.rectangle((11,15,52,42),outline=MOSS)
    for x in (5,54):
        d.rectangle((x,10,x+4,45),NUT,EDGE)
        d.line((x+1,15,x+1,41),HONEY)
        plinth(d,(x-2,11,x+6,14))
        plinth(d,(x-2,42,x+6,46))
        d.ellipse((x,3,x+4,8),BRASS,JOIN)
    d.polygon([(3,10),(13,9),(21,5),(28,2),(32,1),(39,3),(48,8),(60,10),(60,12),(3,12)],NUT,EDGE)
    d.line([(7,10),(17,9),(27,4),(32,3),(39,5),(47,9),(56,10)],HONEY)
    d.arc((26,4,37,11),5,175,BRASS)
    d.line((11,15,52,15),BRASS)
    for i,(x,y,col) in enumerate(((18,29,CREAM),(32,36,BLUE),(46,30,BRASS))):
        d.point((x,16),GOLD)
        if state==0 or (state==1 and i==2):
            d.arc((x-4,12,x+4,23),0,180,BRASS)
            d.line((x,22,x,y-5),GOLD)
            d.ellipse((x-5,y-5,x+5,y+5),BRASS,EDGE)
            d.ellipse((x-3,y-3,x+3,y+3),col,JOIN)
            d.line([(x-2,y-1),(x,y),(x+1,y-2)],EDGE)
    return im


def cameo_cabinet(state):
    im,d=canvas((64,61))
    for x,side in ((7,1),(54,-1)):
        d.polygon([(x,47),(x+4*side,48),(x+2*side,56),(x+4*side,59),(x,60),(x-2*side,57)],BRASS,JOIN)
    lid=[(5,10),(11,3),(50,3),(58,11),(58,28),(52,32),(10,32),(5,27)]
    d.polygon(lid,BRASS,EDGE)
    d.polygon([(8,11),(13,6),(49,6),(55,12),(55,25),(50,29),(12,29),(8,25)],WINE,JOIN)
    for x in (13,20,42,49):
        d.line((31,17,x,8 if x%2 else 27),PLEAT)
    d.ellipse((25,6,39,26),BRASS,JOIN)
    d.ellipse((27,8,37,24),EDGE)
    if state==0:
        d.polygon([(33,10),(35,11),(34,14),(36,15),(34,16),(33,20),(36,22),(28,22),(30,18),(29,15),(30,12)],CREAM)
    d.polygon([(6,31),(56,31),(61,36),(59,50),(54,54),(9,54),(3,49),(2,37)],NUT,EDGE)
    d.polygon([(8,32),(53,32),(58,36),(55,43),(8,43),(5,37)],PLEAT,BRASS)
    d.line([(4,47),(12,50),(23,49),(32,52),(44,49),(54,50),(59,46)],BRASS)
    d.ellipse((29,47,34,52),GOLD,JOIN)
    if state==0: blossom(d,18,37,3,BLUE)
    if state<2: blossom(d,44,37,3,CREAM)
    d.polygon([(29,4),(31,0),(34,1),(36,4)],GOLD,JOIN)
    return im


def pearl_console(state):
    im,d=canvas((76,61))
    for x,direction in ((8,1),(66,-1)):
        d.polygon([(x-3,34),(x+4,34),(x+4*direction,41),(x+direction,49),(x+4*direction,56),
                   (x+direction,60),(x-4*direction,59),(x-2*direction,54),(x-4*direction,45)],NUT,EDGE)
    d.line((12,52,63,52),SHADE,3)
    d.ellipse((35,49,41,55),BRASS,JOIN)
    d.pieslice((2,14,73,43),0,180,NUT,EDGE)
    for x in (16,23,29,47,53,60):
        d.line((x,31,38+(x-38)*3//4,38),HONEY)
    d.polygon([(3,24),(8,7),(66,7),(72,24),(67,30),(55,34),(21,34),(8,30)],BRASS,EDGE)
    d.polygon([(7,24),(11,10),(63,10),(68,24),(54,30),(22,30)],FELT,JOIN)
    d.polygon([(29,20),(31,15),(33,12),(33,6),(36,3),(42,3),(45,6),(45,12),(49,16),(51,24),(46,27),(32,27)],WINE,JOIN)
    d.line((35,6,42,6),PLEAT)
    if state==0:
        for wide,y in ((7,12),(8,15)):
            for i in range(9):
                a=i*3.14159/8
                xx=39+round(cos(a)*wide); yy=y+round(sin(a)*6)
                d.rectangle((xx-1,yy-1,xx,yy),CREAM)
    for i,x in enumerate((18,59)):
        d.polygon([(x-7,26),(x-5,18),(x+4,18),(x+6,26)],WINE,JOIN)
        if state==0 or (state==1 and i==1):
            d.arc((x-3,18,x+3,24),2,177,GOLD,2)
            d.point((x,23),CREAM)
    d.line([(4,23),(9,3),(65,3),(71,23)],BRASS)
    d.line((11,4,62,4),SILVER)
    d.point((11,3),CREAM)
    d.line((17,31,26,33),POLISH)
    return im


def dress_watches(state):
    im,d=canvas((86,61))
    plinth(d,(1,55,84,60))
    d.rectangle((4,13,81,55),NUT,EDGE)
    for i,x in enumerate((17,42,67)):
        d.rounded_rectangle((x-12,16,x+12,45),10,BRASS,JOIN)
        d.rounded_rectangle((x-10,18,x+10,44),8,"#aa8972",EDGE)
        d.rounded_rectangle((x-7,26,x+7,42),3,"#c6ad8b",SHADE)
        d.line((x-8,43,x+8,43),GOLD)
        if state==0 or (state==1 and i==2):
            watch(d,x,32,SILVER if i==1 else BRASS,True,"#8c6b57")
        drawer(d,x-11,47,22,7)
    for x in (4,79):
        d.rectangle((x-1,12,x+2,46),NUT,JOIN)
        d.line((x,16,x,43),HONEY)
        d.ellipse((x-2,6,x+3,11),BRASS,JOIN)
    d.polygon([(2,13),(9,11),(41,1),(45,1),(76,11),(83,12),(83,16),(2,16)],NUT,EDGE)
    d.line([(4,13),(41,3),(44,3),(79,13)],POLISH)
    d.line((8,14,77,14),BRASS)
    d.ellipse((39,7,46,13),BRASS,JOIN)
    d.point((42,9),CREAM)
    return im


def chrono_desk(state):
    im,d=canvas((74,58))
    for x in (3,64):
        d.polygon([(x,31),(x+6,31),(x+5,55),(x+1,57),(x-1,56)],NUT,EDGE)
        d.line((x+1,38,x+1,53),HONEY)
        d.rectangle((x-1,53,x+5,57),BRASS,JOIN)
    d.rectangle((9,48,64,50),SHADE,JOIN)
    plinth(d,(3,31,70,44))
    for x in (7,28,49): drawer(d,x,36,17,6)
    d.polygon([(2,32),(9,8),(65,8),(71,32),(70,36),(2,36)],NUT,EDGE)
    d.polygon([(6,31),(12,12),(63,12),(67,31)],FELT,JOIN)
    for i,x in enumerate((19,36,54)):
        d.rounded_rectangle((x-7,16,x+7,31),2,SHADE,JOIN)
        if state==0 or (state==1 and i==2):
            watch(d,x,24,SILVER,False,EDGE,True)
            d.point((x-1,26),BLUE)
    d.rectangle((13,8,61,12),BRASS,JOIN)
    for x in range(15,61,4): d.line((x,9,x,10),SHADE)
    d.ellipse((30,1,43,13),BRASS,EDGE)
    d.ellipse((32,3,41,11),CREAM,JOIN)
    d.line((36,8,38,4),EDGE)
    d.ellipse((35,0,38,3),BRASS,JOIN)
    for x in (7,64):
        d.line((x,8,x+1,4),HONEY,3)
    return im


def enamel_vitrine(state):
    im,d=canvas((62,67))
    for x in (8,49):
        d.rectangle((x,59,x+4,65),NUT,JOIN)
    d.polygon([(5,43),(16,47),(46,47),(57,42),(56,59),(47,63),(16,63),(5,59)],NUT,EDGE)
    d.rectangle((17,49,45,59),SHADE,BRASS)
    d.polygon([(27,54),(31,51),(35,54),(31,56)],BRASS)
    outer=[(5,15),(15,19),(46,19),(56,15),(56,42),(46,48),(16,48),(5,42)]
    d.polygon(outer,"#9d9382",EDGE)
    d.polygon([(8,40),(18,34),(44,34),(54,40),(45,44),(17,44)],CREAM,JOIN)
    d.rectangle((18,29,44,38),"#cfb38a",JOIN)
    d.rectangle((22,24,39,31),CREAM,JOIN)
    if state==0:
        blossom(d,31,26,3,BLUE)
        gem(d,23,36,3,PLEAT)
    if state<2:
        for x in (35,40):
            d.arc((x-2,32,x+2,36),160,362,GOLD)
            d.ellipse((x-1,35,x+1,38),"#729885",JOIN)
    for x,y in ((5,15),(15,19),(46,19),(56,15)):
        d.line((x,y,x,42 if x in (5,56) else 47),BRASS,2)
    d.polygon([(4,14),(16,8),(23,5),(39,5),(47,8),(57,13),(57,16),(46,21),(15,21),(4,17)],FELT,EDGE)
    for start,end in [((23,6),(15,17)),((39,6),(47,17)),((6,15),(15,18)),((15,18),(47,18)),((47,18),(55,15))]:
        d.line((start,end),BRASS)
    d.ellipse((28,1,34,7),BRASS,JOIN)
    d.point((30,2),CREAM)
    return im


def ring_drawers(state):
    im,d=canvas((73,56))
    for x,k in ((7,1),(64,-1)):
        d.polygon([(x,46),(x+5*k,47),(x+2*k,53),(x-k,55),(x-3*k,54)],NUT,EDGE)
    d.polygon([(11,12),(17,10),(24,10),(31,4),(38,2),(45,4),(51,9),(59,10),(62,12),(62,21),(10,21)],NUT,EDGE)
    d.line([(14,12),(25,11),(32,6),(38,4),(44,6),(51,11),(59,12)],BRASS)
    d.line((33,8,41,8),HONEY)
    d.polygon([(6,36),(11,13),(61,13),(67,36),(67,48),(63,51),(8,51),(4,47)],NUT,EDGE)
    for l,r,y in [(11,60,14),(8,63,25),(4,67,36)]:
        d.polygon([(l+2,y),(r-2,y),(r,y+6),(l,y+6)],WINE,JOIN)
        plinth(d,(l-1,y+6,r+1,y+13))
    for l,r,y in ((13,58,22),(10,34,33),(37,61,33),(6,23,44),(26,47,44),(50,65,44)):
        if y>22:
            d.rectangle((l-1,y-2,r+1,y+4),SHADE,JOIN)
        d.arc(((l+r)//2-3,y,(l+r)//2+3,y+4),0,180,BRASS)
        d.line((l,y-1,r,y-1),HONEY)
    for i,(x,c) in enumerate(((20,PLEAT),(36,BLUE),(53,"#648976"))):
        if state==0 or (state==1 and i==2):
            d.ellipse((x-3,15,x+3,21),outline=GOLD,width=2)
            gem(d,x,15,3,c)
    for x in (8,62):
        d.ellipse((x,9,x+3,13),BRASS,JOIN)
    return im


def hunter_dome(state):
    im,d=canvas((49,67))
    d.polygon([(21,48),(27,48),(25,55),(28,58),(26,61),(22,62),(20,59),(22,55)],NUT,EDGE)
    for sign in (-1,1):
        d.line([(24,57),(24+sign*7,59),(24+sign*11,64),(24+sign*13,64)],EDGE,4)
        d.line([(24,57),(24+sign*7,59),(24+sign*11,64)],HONEY,2)
    d.ellipse((21,59,26,66),BRASS,JOIN)
    d.ellipse((3,35,45,49),NUT,EDGE)
    d.ellipse((4,32,44,45),BRASS,JOIN)
    d.ellipse((7,33,41,42),SHADE,JOIN)
    d.rounded_rectangle((11,32,37,39),4,WINE,JOIN)
    if state==0:
        d.ellipse((13,18,23,32),BRASS,JOIN)
        d.ellipse((15,20,21,30),BLUE,JOIN)
        d.line([(16,24),(18,22),(20,25),(17,27)],GOLD)
        d.ellipse((22,13,29,20),outline=BRASS,width=2)
        d.ellipse((20,19,36,35),BRASS,EDGE)
        d.ellipse((22,21,34,33),CREAM,JOIN)
        d.line([(23,25),(28,27),(31,23)],EDGE)
        d.arc((26,32,37,37),10,176,BRASS)
    return im


DOME = [(6,22),(8,15),(13,9),(20,5),(28,5),(35,9),(40,15),
        (42,22),(42,35),(37,38),(31,40),(18,40),(11,38),(6,35)]


def dome_cover():
    im,d = canvas((49,67))
    d.polygon(DOME, fill=(168,199,191,25))
    d.line([(12,21),(13,18),(17,14)], fill=(240,233,200,78))
    d.line([(10,25),(10,31)], fill=(215,228,210,48))
    d.line([(37,25),(38,28),(38,32)], fill=(182,205,197,48))
    d.arc((6,5,42,39),180,359,SILVER,2)
    for x in (6,41):d.line((x,22,x,36),SILVER)
    d.arc((6,31,42,40),0,180,SILVER)
    d.line((10,16,16,10),CREAM,2)
    d.ellipse((21,1,27,7),BRASS,JOIN)
    d.point((23,2),CREAM)
    return im


def dome_shards():
    im,d = canvas((49,67))
    for points in [[(7,37),(11,38),(9,40)],[(31,38),(36,36),(34,40)],
                   [(14,64),(19,62),(17,65)]]:
        d.polygon(points, "#a9bdb4", "#738a82")
        d.line(points[:2], "#d5ded1")
    return im


def tiara_casket(state):
    im,d=canvas((69,55))
    for x in (6,57):
        d.ellipse((x,47,x+6,54),BRASS,JOIN)
        d.line((x+1,52,x+5,52),GOLD)
    d.rounded_rectangle((2,26,66,51),8,NUT,EDGE)
    d.rounded_rectangle((5,32,63,48),5,SHADE,BRASS)
    d.polygon([(4,29),(8,22),(60,22),(65,28),(61,35),(8,35)],CREAM,JOIN)
    for x in (10,18,30,44,53):
        d.arc((x,26,x+9,34),190,340,"#bea180")
    d.polygon([(5,26),(1,16),(5,7),(13,5),(22,6),(32,2),(38,2),(47,6),(57,5),(63,7),(67,17),(62,26)],FELT,EDGE)
    seam=[(4,17),(9,14),(16,17),(23,14),(30,16),(34,13),(40,16),(47,14),(54,17),(61,14),(64,17)]
    d.polygon(seam+[(61,25),(8,25)],CREAM,JOIN)
    d.line(seam,GOLD)
    for x in (12,23,43,55):d.line((x,17,x+3,23),"#c5a787")
    d.line([(31,9),(34,6),(37,9),(34,11),(31,9)],BRASS)
    if state==0:
        d.arc((13,22,56,33),180,359,GOLD,3)
        for x,y in ((19,24),(26,22),(34,17),(42,22),(50,24)):
            d.polygon([(x-4,29),(x-3,y),(x,y-3),(x+3,y),(x+4,29)],GOLD,JOIN)
            d.ellipse((x-2,y-1,x+2,y+4),"#4e8d76",EDGE)
            d.point((x-1,y),CREAM)
        d.arc((15,25,53,35),192,348,BRASS,2)
    d.polygon([(29,34),(39,34),(38,40),(34,43),(30,40)],BRASS,JOIN)
    d.point((34,37),CREAM)
    return im


def travel_coffer(state):
    im,d=canvas((56,62))
    for line in [[(8,39),(13,41),(47,58),(46,61),(42,60),(9,44)],
                 [(46,39),(49,42),(13,61),(9,61),(10,57),(42,40)]]:
        d.polygon(line,NUT,EDGE)
        d.line(line[:2],HONEY)
    d.ellipse((25,47,30,52),BRASS,JOIN)
    d.rectangle((5,37,51,42),SHADE,EDGE)
    d.rounded_rectangle((7,2,48,24),4,NUT,EDGE)
    d.rounded_rectangle((9,4,46,21),3,WINE,JOIN)
    for x in (14,38):
        d.rectangle((x,3,x+3,16),HONEY,JOIN)
        d.rectangle((x-1,9,x+4,13),BRASS,JOIN)
    d.polygon([(8,23),(47,23),(50,35),(47,39),(8,39),(5,35)],NUT,EDGE)
    d.polygon([(10,24),(44,24),(46,33),(9,33)],WINE,JOIN)
    d.rounded_rectangle((17,24,37,33),3,PLEAT,JOIN)
    if state==0:
        d.ellipse((25,15,32,21),outline=SILVER,width=2)
        d.ellipse((19,19,37,34),SILVER,EDGE)
        d.ellipse((21,21,35,32),CREAM,JOIN)
        d.line([(23,23),(28,27),(32,22)],EDGE)
        for xx,yy in ((24,27),(31,28),(28,30)):
            d.arc((xx-1,yy-1,xx+1,yy+1),0,280,BLUE)
    for x in (7,45):
        d.rectangle((x,33,x+4,38),BRASS,JOIN)
    d.arc((20,33,35,39),0,180,GOLD,2)
    return im


def draw_cases(folder):
    designs=[
        (watch_cabinet,[(7,7),(69,7),(73,27),(4,27)]),
        (chain_stand,[(10,14),(53,14),(53,43),(10,43)]),
        (cameo_cabinet,[(8,32),(53,32),(58,37),(54,43),(7,43),(5,37)]),
        (pearl_console,[(9,8),(65,8),(69,24),(54,30),(23,31),(7,25)]),
        (dress_watches,[(7,17),(78,17),(78,44),(7,44)]),
        (chrono_desk,[(11,13),(62,13),(67,31),(7,31)]),
        (enamel_vitrine,[(7,18),(16,21),(45,21),(54,18),(54,40),(45,45),(17,45),(7,40)]),
        (ring_drawers,[(11,13),(60,13),(63,21),(9,21)]),
        (hunter_dome,DOME),(tiara_casket,None),(travel_coffer,None),
    ]
    for i,(paint,pane) in enumerate(designs):
        frames=[paint(state) for state in range(3)]
        strip(folder,f"case{i}",frames)
        if pane:
            if paint == hunter_dome:
                glass(folder, f"case{i}", frames[0].size, pane, dome_cover(), dome_shards())
            else:
                glass(folder, f"case{i}", frames[0].size, pane)
