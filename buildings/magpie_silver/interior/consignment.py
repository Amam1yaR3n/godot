"""Secondhand silver, worn jade paint, and repurposed furniture at Magpie."""
from math import cos, sin, pi
from registers import write_register
from pixel_furniture import canvas, glass_cases

EDGE="#473d39"
IRON="#50544d"
STEEL="#899186"
WOOD="#a27e5b"
LIP="#c2a17a"
SEAM="#755c49"
PLUM="#735666"
FADE="#a18088"
SILVER="#c0c0ad"
LIGHT="#e5ddbd"
BRASS="#b49a62"
GREEN="#758474"


def silver_ring(d,x,y,stone=None):
    d.ellipse((x-5,y-3,x+5,y+4),outline=EDGE,width=2)
    d.arc((x-4,y-3,x+4,y+3),150,430,SILVER,2)
    d.line((x-3,y-2,x-1,y-2),LIGHT)
    if stone:
        d.ellipse((x-2,y-5,x+2,y),stone,EDGE)
        d.point((x-1,y-4),LIGHT)


def ticket(d,x,y):
    d.polygon([(x,y),(x+3,y-2),(x+7,y),(x+6,y+4),(x,y+3)],"#d5be96",SEAM)
    d.line((x+2,y+1,x+5,y+2),WOOD)


def ring_haberdashery(state):
    im,d=canvas((79,58))
    # Salvaged treadle, flywheel and pierced iron side frames.
    for x,sgn in ((6,1),(72,-1)):
        d.line([(x,52),(x+3*sgn,47),(x+2*sgn,36),(x+5*sgn,31)],EDGE,4)
        d.arc((min(x,x+14*sgn),31,max(x,x+14*sgn),50),10,300,IRON,2)
        d.rectangle((x-3,53,x+3,56),IRON,EDGE)
        d.line((x,53,x+2*sgn,50),STEEL)
    d.line((10,49,70,49),IRON,2)
    d.ellipse((56,34,65,51),EDGE,SEAM)
    d.ellipse((58,36,63,48),outline=STEEL)
    d.line((61,35,61,50),IRON,2)
    d.polygon([(25,46),(51,46),(55,53),(21,53)],IRON,EDGE)
    for x in range(25,50,4): d.line((x,49,x+1,49),LIP)
    d.rectangle((3,24,75,34),WOOD,EDGE)
    d.rectangle((7,27,71,32),outline=SEAM)
    d.ellipse((35,27,44,32),BRASS,SEAM)
    d.polygon([(3,25),(7,3),(71,3),(76,24),(74,28),(3,28)],WOOD,EDGE)
    d.polygon([(7,23),(10,6),(68,6),(72,23)],PLUM,SEAM)
    for y in (12,18):d.line((11,y,40,y),FADE)
    d.line((44,7,44,23),LIP)
    for x in (52,65):d.line((x,11,x,20),STEEL,2)
    d.line((49,10,68,10),SILVER,2)
    if state==0:
        silver_ring(d,20,12,"#aa9ca5")
        for x in (56,62):
            d.line((x,11,x,15),SILVER)
            d.ellipse((x-2,15,x+2,19),SILVER,EDGE)
    if state<2:silver_ring(d,33,18,"#947389")
    for x,y,sgn in ((6,3,1),(71,3,-1),(3,23,1),(74,23,-1)):
        d.polygon([(x,y),(x+5*sgn,y),(x,y+4)],BRASS,SEAM)
    return im


def chain_curio(state):
    im,d=canvas((86,45))
    for x in (3,77):
        d.rectangle((x,25,x+5,43),WOOD,EDGE)
        d.line((x+1,42,x+4,42),LIP)
    d.rectangle((8,23,76,41),WOOD,EDGE)
    for y,h in ((25,7),(33,6)):
        d.rectangle((9,y,75,y+h),SEAM,EDGE)
        d.line((11,y+1,73,y+1),LIP)
        d.pieslice((38,y+2,47,y+7),180,360,BRASS,EDGE)
        d.rounded_rectangle((56,y+2,65,y+5),1,"#c7b48e",SEAM)
    d.polygon([(1,23),(6,2),(79,2),(85,23),(83,26),(2,26)],LIP,EDGE)
    d.polygon([(5,22),(9,5),(76,5),(81,22)],PLUM,SEAM)
    d.line((45,5,45,21),LIP)
    d.line((8,21,79,21),FADE)
    if state==0:
        for x,y in [(14,15),(18,12),(23,10),(28,9),(33,9),(37,11),(36,14),(31,16),(26,17),(21,18),(16,18)]:
            d.ellipse((x-2,y-1,x+2,y+1),outline=SILVER)
        d.ellipse((36,14,41,20),SILVER,EDGE)
        for side in (-1,1):
            x=58+4*side
            d.ellipse((x-3,10,x+3,13),SILVER,EDGE)
            d.line((58,14,58+6*side,17),SILVER,2)
        d.line((58,10,58,19),BRASS,2)
    if state<2:
        d.arc((68,10,73,16),140,400,SILVER)
        d.polygon([(70,14),(73,17),(72,20),(68,20),(67,17)],SILVER,EDGE)
        d.point((70,17),LIGHT)
    return im


def pledge_roll(state):
    im,d=canvas((67,66))
    for x,slant in ((7,-2),(54,2)):
        d.polygon([(x,48),(x+6,48),(x+5+slant,64),(x+slant,65)],WOOD,EDGE)
        d.line((x+2,52,x+1+slant,62),LIP)
    d.rectangle((12,58,54,60),SEAM,EDGE)
    d.rectangle((2,45,64,51),WOOD,EDGE)
    d.line((4,46,62,46),LIP)
    d.rounded_rectangle((5,2,61,28),5,GREEN,EDGE)
    d.rounded_rectangle((8,5,58,25),4,"#bea384",SEAM)
    for x in (12,49):
        d.rectangle((x,2,x+5,16),SEAM,EDGE)
        d.rectangle((x-1,9,x+6,14),BRASS,SEAM)
    for x in (20,32,43):
        d.arc((x-3,11,x+3,16),0,180,SEAM)
        ticket(d,x-4,17)
    d.polygon([(5,27),(60,27),(63,39),(60,46),(5,46),(3,40)],GREEN,EDGE)
    d.polygon([(8,28),(56,28),(59,38),(7,38)],PLUM,LIP)
    d.rounded_rectangle((10,30,54,37),3,"#9e8271",SEAM)
    for i,x in enumerate((18,32,46)):
        if state==2 or (state==1 and i<2):continue
        if i==1:
            d.ellipse((26,30,38,37),outline=EDGE,width=2)
            d.arc((27,30,37,36),0,355,SILVER,2)
        else:
            d.rectangle((x-2,27,x+2,38),SEAM,EDGE)
            d.ellipse((x-4,29,x+4,37),BRASS if i==0 else SILVER,EDGE)
            d.ellipse((x-2,31,x+2,35),LIGHT)
            d.line((x,33,x+1,31),EDGE)
    d.arc((22,39,44,46),0,180,SEAM,3)
    d.line((30,39,36,39),BRASS)
    for x in (4,57):
        d.rectangle((x,41,x+4,45),BRASS,SEAM)
    return im


def cashier_desk():
    im,d=canvas((87,60))
    for x in (2,78):
        d.rectangle((x,50,x+6,59),SEAM,EDGE)
    d.rectangle((3,30,82,55),GREEN,EDGE)
    for i,x in enumerate(range(7,80,8)):
        d.line((x,32,x,53),"#596f62")
        d.line((x+1,33,x+1,46),"#89927b")
        y=50-(i*7)%14
        d.line((x+4,y,x+3,y+3),WOOD)
    d.line((5,53,80,53),SEAM)
    d.polygon([(2,30),(6,21),(79,21),(85,30),(84,34),(2,34)],WOOD,EDGE)
    d.line((3,31,83,31),LIP)
    d.polygon([(5,23),(18,23),(16,31),(16,42),(3,42),(4,32)],"#bc9d9e",SEAM)
    for x,y in ((6,38),(9,40),(12,38),(15,40),(7,27),(10,29)):
        d.point((x,y),PLUM)
    d.rectangle((12,26,34,31),GREEN,EDGE)
    d.ellipse((13,11,33,30),BRASS,EDGE)
    d.ellipse((15,13,31,28),LIGHT,SEAM)
    for a in range(0,360,45):
        angle=a*pi/180
        d.point((23+round(7*cos(angle)),20+round(6*sin(angle))),SEAM)
    d.line((23,21,22,15),EDGE)
    d.point((23,21),SEAM)
    d.rectangle((21,7,25,12),BRASS,SEAM)
    d.pieslice((9,1,37,11),0,180,BRASS,EDGE)
    d.ellipse((9,1,37,6),WOOD,SEAM)
    d.arc((11,2,35,5),180,355,LIP)
    return im


def valuer_chest():
    im,d=canvas((66,58))
    for x in (5,55):d.rectangle((x,48,x+5,57),WOOD,EDGE)
    d.rectangle((3,25,62,53),WOOD,EDGE)
    for row in range(3):
        for col in range(2):
            x,y=6+col*27,26+row*8
            d.rectangle((x,y,x+24,y+7),"#ba915f",SEAM)
            d.line((x+1,y+1,x+22,y+1),LIP)
            d.rectangle((x+8,y+2,x+16,y+5),BRASS,SEAM)
            d.line((x+10,y+3,x+14,y+3),LIGHT)
            d.line((x+10,y+6,x+15,y+6),EDGE)
    d.polygon([(1,22),(6,17),(59,17),(64,21),(64,25),(1,25)],LIP,EDGE)
    return im


def draw_furnishings(folder):
    glass_cases(folder,[
        (ring_haberdashery,[(9,6),(69,6),(72,23),(6,23)]),
        (chain_curio,[(8,4),(77,4),(81,21),(5,21)]),
        (pledge_roll,[(9,5),(56,5),(59,10),(59,38),(7,38),(7,10)]),
    ])
    valuer_chest().save(folder/"sundries.png")
    write_register(folder, cashier_desk())
