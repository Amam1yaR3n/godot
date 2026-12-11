"""Original repair fixtures for Morrow. Native coordinates include the walking baseline."""

from registers import write_register
from pixel_furniture import canvas, glass_cases

INK="#463c3b"
JOIN="#715341"
OAK="#a17b56"
LIP="#c79d70"
NAVY="#515d72"
DENIM="#768399"
CREAM="#e6ceaa"
PAPER="#dac19b"
BRASS="#bb9861"
SHINE="#e3c58a"
CORAL="#b77a69"
GREEN="#658471"
STEEL="#b7bdb0"


def repair_tag(d,x,y):
    d.line((x+3,y-4,x+1,y),JOIN)
    d.polygon([(x,y),(x+4,y-1),(x+7,y+4),(x+2,y+6)],CREAM,JOIN)
    d.point((x+2,y+1),OAK)


def old_watch(d,x,y,i):
    metal=STEEL if i==1 else BRASS
    d.rounded_rectangle((x-3,y-9,x+3,y+8),2,JOIN,INK)
    d.line((x-2,y-7,x+1,y-7),OAK)
    if i==0:
        d.rectangle((x-5,y-5,x+5,y+5),metal,INK)
        d.rectangle((x-3,y-4,x+3,y+4),CREAM,JOIN)
    else:
        d.ellipse((x-6,y-6,x+6,y+6),metal,INK)
        d.ellipse((x-4,y-4,x+4,y+4),NAVY if i==1 else CREAM,JOIN)
    d.line([(x-2,y-2),(x,y),(x+2,y-2)],SHINE if i==1 else INK)
    if i==1:
        d.point((x-2,y+2),CREAM)
        d.point((x+2,y+1),CREAM)


def pull(d,x,y):
    d.rectangle((x-4,y,x+4,y+3),JOIN,INK)
    d.line((x-3,y+1,x+3,y+1),BRASS)


def customer_chair():
    im,d=canvas((47,58))
    for x,lean in ((6,2),(37,-2)):
        d.line([(x,44),(x+lean,48),(x-lean,53),(x,56)],INK,4)
        d.line([(x,45),(x+lean,49),(x-lean,53),(x,56)],OAK,2)
    d.rounded_rectangle((7,1,39,37),14,OAK,INK)
    d.rounded_rectangle((10,4,36,34),12,NAVY,INK)
    for x in (13,20,27):
        d.line([(x,12),(x+4,16),(x+7,12)],"#424c60")
        d.point((x+4,16),DENIM)
    d.rounded_rectangle((7,31,40,47),5,OAK,INK)
    d.rounded_rectangle((9,28,38,42),5,DENIM,INK)
    d.line((12,39,35,39),NAVY)
    for x in (2,36):
        d.rounded_rectangle((x,22,x+9,39),4,NAVY,INK)
        d.ellipse((x,31,x+8,39),OAK,JOIN)
        d.arc((x+2,33,x+6,37),30,320,JOIN)
    d.polygon([(16,18),(21,19),(28,18),(32,19),(31,25),(32,30),(27,31),(21,30),(16,31),(14,28),(15,24)],PAPER,JOIN)
    for x in (19,23):d.ellipse((x,22,x+5,27),outline=OAK)
    return im


def watch_pigeonholes(state):
    im,d=canvas((77,56))
    for x in (3,68):
        d.rectangle((x,46,x+6,55),JOIN,INK)
    d.polygon([(3,16),(5,12),(8,9),(20,9),(27,4),(33,2),(45,2),(52,5),
               (57,9),(69,9),(73,12),(75,18),(75,49),(2,49)],OAK,INK)
    d.line([(6,13),(10,11),(21,11),(29,6),(35,4),(43,4),(51,7),(56,11),(68,11)],LIP)
    d.ellipse((35,5,42,10),BRASS,JOIN)
    d.rectangle((5,38,72,49),OAK,INK)
    d.rounded_rectangle((7,40,70,47),2,JOIN,LIP)
    pull(d,39,42)
    for i,(x,t) in enumerate(((16,21),(38,15),(60,21))):
        d.rectangle((x-10,t-3,x+10,36),NAVY,INK)
        d.rounded_rectangle((x-7,t-1,x+7,33),3,DENIM,JOIN)
        for yy in range(t+2,32,4):d.point((x-5,yy),PAPER)
        if state==0 or (state==1 and i==2):old_watch(d,x,t+6,i)
        d.line((x-4,35,x+4,35),BRASS,2)
    d.line((4,37,73,37),LIP)
    return im


def strap_roller(state):
    im,d=canvas((81,51))
    for x in (4,70):d.rectangle((x,41,x+5,50),JOIN,INK)
    d.rectangle((3,34,77,46),OAK,INK)
    for x in (6,30,54):
        d.rectangle((x,36,x+21,43),JOIN,OAK)
        d.line((x+8,39,x+13,39),BRASS,2)
    d.polygon([(1,33),(5,28),(74,28),(79,33),(79,36),(1,36)],OAK,INK)
    d.line((3,34,77,34),LIP)
    for x in (7,45):
        d.rounded_rectangle((x,5,x+4,31),2,OAK,INK)
        d.line((x+1,10,x+1,28),LIP)
    d.line((4,9,51,9),JOIN,4)
    d.line((4,8,51,8),BRASS,2)
    for x in (3,50):d.ellipse((x-2,6,x+2,10),BRASS,JOIN)
    for i,(x,b,c) in enumerate(((16,34,NAVY),(26,30,OAK),(36,26,CORAL))):
        if state==0 or (state==1 and i==2):
            d.polygon([(x-2,5),(x+3,5),(x+4,8),(x+3,b-2),(x,b),(x-3,b-3),(x-3,8)],c,INK)
            d.rectangle((x-3,14,x+3,18),BRASS,JOIN)
            d.line((x,14,x,16),SHINE)
            for y in range(21,b-2,4):d.point((x,y),INK)
    d.rounded_rectangle((54,18,76,30),3,PAPER,JOIN)
    for x in (57,73):
        for y in range(20,29,3):d.point((x,y),CORAL)
    d.rectangle((53,30,77,32),JOIN,INK)
    return im


def clip_cabinet(state):
    im,d=canvas((75,56))
    for x,side in ((7,1),(67,-1)):
        d.line([(x,34),(x+3*side,42),(x+side,51),(x+3*side,54)],INK,4)
        d.line([(x,35),(x+3*side,42),(x+side,51),(x+3*side,54)],OAK,2)
    d.polygon([(3,29),(71,29),(71,36),(66,42),(57,45),(46,44),(37,39),(29,44),(18,45),(9,41),(3,36)],NAVY,INK)
    d.line([(5,37),(12,41),(21,43),(28,42),(37,37),(47,42),(57,43),(65,40),(69,37)],BRASS)
    for x in (12,37,63):d.line((x,38,x,42),BRASS,2)
    d.polygon([(2,24),(5,17),(68,17),(73,24),(70,31),(5,31)],OAK,INK)
    d.polygon([(6,24),(10,19),(64,19),(69,24),(66,28),(9,28)],NAVY,BRASS)
    d.rounded_rectangle((11,13,24,26),2,PAPER,JOIN)
    if state==0:
        for x in (15,20):
            d.ellipse((x-1,15,x+1,17),BRASS,JOIN)
            d.ellipse((x-2,19,x+2,22),SHINE,JOIN)
    d.rounded_rectangle((30,17,47,24),3,CREAM,JOIN)
    if state==0:
        d.ellipse((36,16,41,25),BRASS,JOIN)
        d.line((37,17,37,23),SHINE)
    d.rounded_rectangle((53,13,63,24),2,CORAL,JOIN)
    d.rectangle((54,15,62,19),PAPER,JOIN)
    if state<2:d.ellipse((56,20,60,24),outline=SHINE,width=2)
    # Lifted glass shell, held off the display by two brass corner shoes.
    d.line([(3,24),(4,10),(8,5),(66,5),(70,9),(72,23)],BRASS,2)
    d.line((9,6,64,6),STEEL)
    return im


def claim_cubby(state):
    im,d=canvas((83,62))
    for x in (3,23,73): d.rectangle((x,51,x+5,60),OAK,INK)
    d.rectangle((2,6,26,57),OAK,INK)
    d.rectangle((4,4,25,12),NAVY,LIP)
    d.line([(8,8),(11,10),(15,7),(18,10),(22,8)],BRASS)
    for y in (15,25,35):
        d.rectangle((5,y,23,y+8),JOIN,INK)
        d.polygon([(7,y+5),(19,y+2),(21,y+5),(8,y+7)],PAPER,JOIN)
        d.line((12,y+8,17,y+8),BRASS)
    d.rectangle((28,40,77,56),JOIN,INK)
    for x in (31,46,61):d.rectangle((x,43,x+11,52),INK,OAK)
    d.rounded_rectangle((27,22,77,34),4,NAVY,JOIN)
    d.arc((35,17,66,35),175,364,OAK,3)
    d.line((41,24,60,24),BRASS)
    d.polygon([(26,36),(29,27),(74,27),(80,37),(78,42),(26,42)],OAK,INK)
    d.polygon([(29,36),(32,29),(72,29),(77,37),(30,38)],NAVY,JOIN)
    for i,x in enumerate((36,51,65)):
        if state==2 or (state==1 and i<2):continue
        if i==1:
            old_watch(d,x,33,2)
        else:
            d.rounded_rectangle((x-6,29,x+6,38),2,PAPER,JOIN)
            d.line((x-6,32,x+6,35),OAK)
            d.line((x,29,x+1,38),OAK)
            if i==2:d.ellipse((x-1,31,x+3,35),CORAL,JOIN)
            else:repair_tag(d,x,33)
    return im


def cashier_desk():
    im,d=canvas((86,57))
    for x in (3,76):
        d.rectangle((x,29,x+6,55),OAK,INK)
        d.line((x+2,33,x+2,51),LIP)
    d.rectangle((7,30,76,53),OAK,INK)
    for x in (13,45):
        d.rectangle((x,34,x+26,50),NAVY,JOIN)
        d.rectangle((x+2,36,x+24,48),outline=BRASS)
        for dx in (8,13):d.ellipse((x+dx,39,x+dx+6,44),outline=BRASS)
    d.polygon([(1,25),(6,16),(79,16),(84,24),(82,30),(2,30)],OAK,INK)
    d.line((3,26,82,26),LIP)
    pull(d,43,29)
    d.rounded_rectangle((7,6,21,22),2,JOIN,INK)
    for x,y,c in ((10,3,DENIM),(14,7,PAPER),(8,10,CREAM)):
        d.rectangle((x,y,x+7,y+10),c,JOIN)
        d.line((x+2,y+3,x+5,y+3),OAK)
    d.rectangle((6,18,22,23),OAK,INK)
    d.ellipse((25,20,34,24),CORAL,JOIN)
    d.ellipse((27,14,32,22),CORAL,JOIN)
    return im


def lens_bench():
    im,d=canvas((88,57))
    d.rectangle((3,30,48,54),OAK,INK)
    for x in (3,37,79):
        d.rectangle((x,31,x+5,56),OAK,INK)
    for i,(x,w) in enumerate(((6,24),(32,14))):
        for y in (33,40,47):
            d.rectangle((x,y,x+w,y+6),JOIN,OAK)
            d.line((x+w//2-2,y+3,x+w//2+2,y+3),BRASS,2)
    d.polygon([(1,28),(4,20),(80,20),(86,29),(85,32),(1,32)],OAK,INK)
    d.line((3,30,84,30),LIP)
    return im


def draw_furnishings(folder):
    glass_cases(folder,[
        (watch_pigeonholes,[(7,14),(69,14),(72,36),(4,36)]),
        (strap_roller,[(11,8),(44,8),(44,30),(11,30)]),
        (clip_cabinet,[(7,6),(65,6),(70,23),(65,27),(8,27),(4,23)]),
        (claim_cubby,None),
    ])
    lens_bench().save(folder/"workbench.png")
    customer_chair().save(folder/"customer_chair.png")
    write_register(folder, cashier_desk())
