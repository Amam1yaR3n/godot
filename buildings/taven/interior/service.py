"""Dedicated opening poses and staff furniture for the Shipway watchmaker."""
from math import cos, sin, pi, tau
from pixel_furniture import canvas, strip
from cabinets import EDGE, JOIN, SHADE, NUT, HONEY, POLISH, BRASS, GOLD, CREAM, FELT, WINE, BLUE, SILVER, drawer


def cashier(opening,empty=False):
    im,d=canvas((86,55))
    for x in (5,75):
        d.rounded_rectangle((x,35,x+6,54),2,NUT,EDGE)
        d.rectangle((x,48,x+6,52),BRASS,JOIN)
        d.line((x+1,49,x+4,49),GOLD)
    d.rounded_rectangle((3,23,82,48),4,NUT,EDGE)
    for l,r in ((9,20),(23,62),(65,76)):
        d.rectangle((l,31,r,45),SHADE,HONEY)
        d.rectangle((l+2,33,r-2,43),outline=JOIN)
    for x in (14,70):
        d.line((x-2,37,x+2,37),BRASS)
        d.line((x,35,x,39),BRASS)
    d.pieslice((31,35,55,51),180,360,BRASS,JOIN)
    for x,y in ((33,39),(36,37),(39,36),(43,35),(47,36),(50,38)):
        d.line((43,43,x,y),JOIN)
    d.rounded_rectangle((1,19,84,31),4,HONEY,EDGE)
    d.polygon([(2,23),(6,13),(79,13),(84,22),(80,27),(6,27)],NUT,EDGE)
    d.polygon([(6,22),(9,16),(76,16),(79,22),(76,24),(9,24)],FELT,BRASS)
    # Ledger with a stitched spine; the centre of the counter stays low.
    for pts in [[(8,22),(10,15),(17,14),(21,16),(19,23),(14,21)],
                [(20,23),(22,15),(30,14),(31,15),(29,22),(24,21)]]:
        d.polygon(pts,CREAM,JOIN)
    d.line((22,15,20,22),HONEY)
    for x,y in ((12,17),(13,19),(25,17),(24,19)):
        d.line((x,y,x+3,y),"#c8ad87")
    d.line((32,20,36,14),BRASS,2)
    # Mechanical till: arched brass crest, number wheels, stepped keyboard and drawer.
    d.rounded_rectangle((57,4,76,19),3,BRASS,JOIN)
    d.ellipse((62,1,71,9),BRASS,JOIN)
    d.arc((64,3,69,7),180,360,GOLD)
    d.rectangle((59,8,74,13),SHADE,JOIN)
    for x in (61,64,67,70):d.rectangle((x,9,x+1,11),CREAM)
    d.polygon([(58,14),(75,14),(78,20),(76,23),(53,23),(53,20)],BRASS,JOIN)
    for i in range(6):
        for j in range(2):
            x=57+i*3-j
            d.rectangle((x,15+j*3,x+1,16+j*3),CREAM if i!=4 else SHADE)
    d.line((77,14,79,11),BRASS,2)
    slide=round(7*opening)
    d.rectangle((54,22,76,25+slide),NUT,JOIN)
    if slide>1:
        d.rectangle((55,23,75,22+slide),EDGE,HONEY)
        if not empty:
            for x in (57,64,70):
                d.line((x,24,x+2,24),GOLD if x==70 else "#acba8a",2)
    d.rectangle((53,23+slide,76,26+slide),BRASS,JOIN)
    d.line((62,24+slide,68,24+slide),GOLD)
    return im


def service_bench():
    im,d=canvas((104,74))
    for x in (6,28,71,94):
        d.rectangle((x,56,x+4,73),NUT,EDGE)
        d.line((x,70,x+4,70),BRASS)
    d.rectangle((10,57,93,61),SHADE,JOIN)
    d.rectangle((6,49,30,70),NUT,EDGE)
    d.rectangle((9,52,26,67),SHADE,HONEY)
    d.line((15,58,21,58),BRASS)
    d.line((18,56,18,60),BRASS)
    d.rectangle((68,49,97,70),NUT,EDGE)
    for y in (51,57,63): drawer(d,70,y,24,5)
    d.rectangle((11,4,85,37),NUT,EDGE)
    d.rectangle((13,7,83,32),SHADE,JOIN)
    for row in range(3):
        for col in range(4):
            drawer(d,15+col*13,15+row*6,12,5)
    for x,y,c in ((19,8,WINE),(25,7,BRASS),(38,8,BLUE),(55,7,GOLD)):
        d.rectangle((x,y,x+3,13),c,JOIN)
    d.rectangle((8,3,87,7),NUT,JOIN)
    d.line((10,4,85,4),POLISH)
    d.polygon([(6,32),(95,32),(102,46),(100,51),(3,51),(1,46)],HONEY,EDGE)
    d.line((4,47,99,47),POLISH)
    d.polygon([(32,34),(69,34),(74,45),(28,45)],FELT,JOIN)
    d.ellipse((41,34,60,43),BRASS,JOIN)
    d.ellipse((44,35,57,41),SILVER,JOIN)
    for x,y,r in ((48,37,3),(54,38,2),(46,40,1)):
        d.ellipse((x-r,y-r,x+r,y+r),GOLD,JOIN)
        d.point((x,y),EDGE)
    # The press bridge, its open throat, and the vice are separate silhouettes.
    d.rectangle((6,39,22,44),SILVER,JOIN)
    d.rectangle((9,25,12,40),BLUE,EDGE)
    d.line([(9,25),(10,22),(19,22),(20,24),(20,32)],EDGE,3)
    d.line((10,23,18,23),SILVER)
    d.rectangle((16,34,23,39),BLUE,JOIN)
    d.line((17,35,22,35),CREAM)
    d.line((62,37,69,43),SILVER)
    d.line((64,37,69,43),SILVER)
    for x in (25,28): d.line((27,34,x,24),BRASS,2)
    d.rectangle((24,30,30,36),NUT,JOIN)
    d.ellipse((80,37,96,43),BRASS,JOIN)
    arm=[(88,38),(87,21),(85,17),(80,13),(75,12),(70,14)]
    d.line(arm,JOIN,4)
    d.line(arm,GOLD,2)
    d.pieslice((62,13,79,30),180,360,FELT,EDGE)
    d.line((63,21,78,21),CREAM)
    return im


def safe(opening,empty=False):
    im,d=canvas((53,79))
    d.rounded_rectangle((15,7,50,76),3,"#52604f",EDGE)
    d.rounded_rectangle((14,2,51,15),5,"#70806a",EDGE)
    d.line((17,4,48,4),"#9a9e80")
    d.rectangle((14,12,51,16),FELT,JOIN)
    d.rounded_rectangle((24,12,41,16),2,BRASS,JOIN)
    d.point((32,14),CREAM)
    d.rectangle((18,18,47,71),EDGE,BRASS)
    for y in (34,51,66):
        d.rectangle((20,y,46,y+2),NUT,JOIN)
        if not empty:
            d.rounded_rectangle((23,y-8,41,y-1),2,NUT,JOIN)
            d.line((24,y-6,39,y-6),HONEY)
            d.rectangle((30,y-5,33,y-3),BRASS)
    d.rectangle((14,72,51,78),FELT,EDGE)
    for x in (16,46):d.rectangle((x,75,x+3,77),BRASS,JOIN)
    hinge=19
    span=round(28*cos(opening*.83*pi))
    rise=round(5*sin(opening*.83*pi))
    def door_xy(u,v): return (hinge+round(u*span),v-round(u*rise))
    d.polygon([door_xy(0,18),door_xy(1,18),door_xy(1,70),door_xy(0,70)],"#556857",EDGE)
    for u in (.08,.91): d.line((door_xy(u,20),door_xy(u,68)),BRASS)
    for v in (21,66):d.line((door_xy(.1,v),door_xy(.9,v)),BRASS)
    if abs(span)>7:
        x,y=door_xy(.49,36)
        rx=max(2,round(abs(span)*.24))
        d.ellipse((x-rx,y-7,x+rx,y+7),BRASS,JOIN)
        d.ellipse((x-rx+1,y-5,x+rx-1,y+5),SHADE,JOIN)
        for i in range(3):
            a=i*tau/3-.7
            d.line((x,y,x+round((rx-1)*cos(a)),y+round(5*sin(a))),GOLD,2)
        d.ellipse((x-1,y-1,x+1,y+1),BRASS)
        x,y=door_xy(.78,49)
        d.line((x,y,x,y+7),BRASS,2)
        d.ellipse((x-2,y-2,x+2,y+2),GOLD,JOIN)
        a=door_xy(.18,57);b=door_xy(.83,64)
        d.rectangle((min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])),SHADE,BRASS)
    for y in (23,58):d.rectangle((17,y,20,y+6),BRASS,JOIN)
    return im


def draw_service(folder):
    service_bench().save(folder/"workbench.png")
    for key,paint in (("cashier",cashier),("safe",safe)):
        strip(folder,key,[paint(0),paint(1),paint(1,True)])
        strip(folder,key+"_opening",[paint(i/6) for i in range(7)])
