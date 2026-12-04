"""Nacre Gallery: sculpted limestone, shell ridges, and articulated strands at game scale."""
from math import pi, cos, sin
from pixel_furniture import canvas, glass_cases, opening_atlases

INK="#655358"
SEAM="#a58c7d"
STONE="#d9c3ae"
CREST="#f1dfc8"
BLUSH="#e4c4b5"
DUSK="#bba595"
SEA="#81a097"
DEEP="#527c78"
PLUM="#764f66"
HEM="#a47683"
BRASS="#bb985d"
SHINE="#e9c98e"


def pearl(d,x,y,r=2,dark=False):
    shell="#c6bbb4" if dark else "#e6dbc8"
    d.ellipse((x-r,y-r,x+r,y+r),shell,"#a98e88")
    d.point((x-1 if r>1 else x,y-1),CREST)
    if r>=3:
        d.arc((x-r+1,y-r+1,x+r-1,y+r-1),170,268,"#fff0d6")
        d.point((x+1,y+2),DUSK)


def label(d,x,y,width=12):
    d.rectangle((x,y,x+width,y+4),BRASS,SEAM)
    d.line((x+2,y+2,x+width-2,y+2),CREST)


def stud_steps(state):
    im,d=canvas((78,51))
    for x in (8,64):d.rectangle((x,43,x+6,50),DUSK,INK)
    d.rounded_rectangle((2,23,75,47),8,STONE,INK)
    for x in (9,56):
        d.rounded_rectangle((x,37,x+12,44),2,SEA,SEAM)
        d.line((x+2,38,x+10,38),SHINE)
    d.rounded_rectangle((1,20,76,36),8,CREST,SEAM)
    d.rounded_rectangle((37,15,69,29),3,STONE,SEAM)
    d.rounded_rectangle((7,24,36,31),2,STONE,SEAM)
    for i,(x,y,rad) in enumerate(((23,25,12),(53,18,13))):
        d.pieslice((x-rad,y-rad,x+rad,y+rad),180,360,PLUM,INK)
        d.line((x-rad,y,x+rad,y),HEM)
        if state==0 or (state==1 and i==1):
            for dx in (-4,4):
                d.line((x+dx,y-6,x+dx,y-3),BRASS)
                pearl(d,x+dx,y-6,2,i==1)
    label(d,34,31,10)
    d.arc((28,37,49,45),5,173,SEAM)
    for x in (32,37,42):d.line((39,44,x,39),DUSK)
    return im


def strand_arch(state):
    im,d=canvas((59,74))
    d.rounded_rectangle((4,56,54,72),5,STONE,INK)
    d.rounded_rectangle((3,50,55,62),6,CREST,SEAM)
    d.rounded_rectangle((7,51,51,58),4,PLUM,HEM)
    for x in (8,48):
        d.rectangle((x,24,x+2,54),BRASS,INK)
        d.line((x+1,26,x+1,51),SHINE)
        d.ellipse((x-2,51,x+4,56),BRASS,SEAM)
    d.arc((8,2,50,47),180,360,BRASS,5)
    d.arc((10,4,48,46),181,359,SEA,2)
    d.arc((12,6,46,45),181,359,SHINE)
    d.pieslice((24,3,35,16),180,360,CREST,BRASS)
    for x in (26,29,32):d.line((30,10,x,5),DUSK)
    for x in (9,49):d.ellipse((x-2,23,x+2,27),BRASS,SEAM)
    if state==0:
        pts=[]
        for i in range(15):
            a=pi*i/14
            pts.append((29+round(20*cos(a)),27+round(20*sin(a))))
        d.line(pts,BRASS)
        for i,(x,y) in enumerate(pts):pearl(d,x,y,3 if i==7 else 2)
    d.arc((20,64,38,69),0,180,SEAM)
    d.line((29,68,29,64),SEAM)
    return im


def triple_bust(state):
    im,d=canvas((78,70))
    d.polygon([(8,54),(69,54),(74,60),(74,66),(69,69),(8,69),(3,65),(3,60)],STONE,INK)
    d.rectangle((8,54,69,61),SEA,SEAM)
    d.line((10,59,67,59),SHINE)
    d.polygon([(2,48),(9,40),(68,40),(75,48),(75,54),(69,57),(9,57),(2,53)],STONE,INK)
    d.line((8,48,70,48),CREST)
    for x in (14,28,42,56):
        d.arc((x,48,x+10,55),184,350,SEAM)
        d.arc((x+5,48,x+14,54),0,170,CREST)
    bust=[(12,23),(15,18),(25,13),(29,10),(29,5),(33,2),(45,2),(49,5),(49,10),(53,13),
          (63,18),(66,23),(64,32),(55,45),(49,49),(28,49),(23,45),(15,32)]
    d.polygon(bust,PLUM,INK)
    d.ellipse((29,2,49,10),HEM,INK)
    d.line([(27,46),(31,47),(48,47),(52,44)],HEM)
    if state==0:
        for k,(span,top,drop) in enumerate(((15,12,12),(18,14,18),(21,16,23))):
            pts=[]
            for i in range(11):
                a=i*pi/10
                pts.append((39+round(span*cos(a)),top+round(drop*sin(a))))
            d.line(pts,BRASS)
            for i,(x,y) in enumerate(pts):pearl(d,x,y,2 if 0<i<10 else 1,k==1)
    return im


def shell_brooch(state):
    im,d=canvas((92,79))
    d.rounded_rectangle((3,52,88,75),10,STONE,INK)
    d.arc((4,54,87,75),0,180,DUSK,2)
    d.ellipse((2,44,89,67),CREST,SEAM)
    d.ellipse((8,45,83,62),STONE,DUSK)
    # Seven scalloped lobes converge on the hinge. Each rib is visible above the cushion.
    outline=[(45,52),(15,38),(8,31),(6,26),(7,21),(11,17),(14,17),(15,11),(20,8),(24,8),
             (27,4),(32,2),(37,3),(40,1),(46,0),(51,1),(54,4),(59,3),(65,5),(68,9),
             (74,9),(78,13),(79,17),(83,19),(86,24),(85,30),(81,35),(73,40)]
    d.polygon(outline,BLUSH,INK)
    d.line([(x,y+2) for x,y in outline[1:-1]],CREST,2)
    d.line(outline+[outline[0]],"#a8877d")
    for x,y in ((12,20),(21,10),(32,5),(45,3),(58,6),(70,11),(80,19)):
        d.line((45,48,x,y),CREST,2)
        d.line((46,48,x+2,y+3),"#ceaa9c")
    for x,y in ((12,20),(21,10),(32,5),(45,3),(58,6),(70,11),(80,19)):
        d.line((x,y+3,x+1,y+6),CREST)
    d.ellipse((26,44,65,59),PLUM,INK)
    for x in (16,74):
        d.arc((x-5,40,x+5,52),105,410,BRASS,3)
        d.ellipse((x-6,50,x+6,55),BRASS,SEAM)
    if state==0:
        d.polygon([(45,53),(31,46),(30,42),(33,38),(36,38),(38,35),(43,35),(46,32),
                   (50,34),(54,34),(57,38),(60,39),(61,44),(58,47)],CREST,BRASS)
        for x,y in ((33,41),(39,37),(46,35),(53,37),(58,41)):
            d.line((46,51,x,y),BLUSH,2)
        pearl(d,46,52,4)
    label(d,38,60,17)
    return im


def sea_glass_pendant(state):
    im,d=canvas((62,71))
    for x in (8,47):d.ellipse((x,63,x+6,70),BRASS,SEAM)
    d.polygon([(2,49),(14,43),(45,43),(59,50),(58,59),(44,68),(17,68),(3,60)],STONE,INK)
    d.polygon([(4,50),(19,42),(44,43),(57,50),(42,59),(18,59)],CREST,SEAM)
    for pts in [[(6,54),(15,60),(15,64),(6,59)],[(45,60),(55,54),(55,59),(45,65)]]:
        d.polygon(pts,SEA,BRASS)
    d.polygon([(29,47),(31,23),(43,12),(47,10),(52,11),(52,32),(47,35),(47,45),(42,51)],CREST,SEAM)
    for y in (22,32):
        d.arc((40,y-3,50,y+4),40,325,DUSK)
    d.rectangle((11,45,39,54),PLUM,INK)
    d.polygon([(12,45),(12,3),(14,2),(37,22),(37,46)],DEEP,INK)
    d.line([(14,4),(35,23),(35,43)],SEA,2)
    d.line((14,38,31,19),SEA,2)
    d.line((16,42,33,25),"#a3bbad")
    for x,y in ((16,15),(34,20)):d.ellipse((x-1,y-1,x+1,y+1),BRASS,SEAM)
    if state==0:
        d.line([(16,16),(19,23),(26,32),(31,26),(34,20)],SHINE)
        d.polygon([(26,30),(31,37),(31,41),(27,44),(23,43),(21,40),(22,36)],BRASS,INK)
        d.polygon([(26,33),(29,38),(29,40),(26,42),(23,39)],"#70b7a9",DEEP)
        d.line((24,38,26,34),CREST)
    label(d,19,52,14)
    return im


def silk_parcel(state):
    im,d=canvas((81,49))
    for x in (6,68):
        d.rectangle((x,31,x+5,46),BRASS,SEAM)
        d.ellipse((x-1,43,x+6,48),BRASS,SEAM)
    d.line((12,41,68,41),BRASS,2)
    d.line((12,39,68,39),SHINE)
    d.rounded_rectangle((1,25,79,39),5,HEM,SEAM)
    d.polygon([(4,26),(8,22),(13,24),(16,29),(65,29),(69,23),(73,22),(77,26),
               (76,32),(70,35),(10,35),(4,32)],"#c7a9bb",SEAM)
    for x in (6,73):d.arc((x-3,26,x+3,33),200,520,BRASS,2)
    if state==0:
        d.rounded_rectangle((44,9,68,29),3,STONE,INK)
        d.polygon([(41,9),(45,5),(67,5),(70,9),(68,13),(42,13)],CREST,SEAM)
        d.rectangle((54,9,58,28),PLUM,HEM)
        for x in (48,56):
            d.polygon([(55,8),(x,3),(x+1,1),(x+6,2),(58,8)],HEM,PLUM)
        d.ellipse((53,6,59,10),HEM,INK)
    d.rounded_rectangle((16,12,34,24),3,PLUM,INK)
    d.rounded_rectangle((18,15,32,22),2,STONE,SEAM)
    d.polygon([(15,24),(34,24),(36,29),(34,32),(15,32),(13,29)],PLUM,INK)
    d.rectangle((17,25,32,28),HEM,SEAM)
    if state<2:
        d.arc((21,21,29,29),180,355,SHINE,2)
        pearl(d,25,21,3)
    return im


def pearl_register(opening,empty=False):
    im,d=canvas((88,45))
    d.rounded_rectangle((2,17,85,43),10,BRASS,INK)
    d.rounded_rectangle((3,17,84,39),8,SEA,SEAM)
    for x in range(7,82,4):
        y=23+max(0,(10-x)//2,(x-76)//2)
        d.line((x,y,x,35),DEEP)
        d.point((x+1,y+2),"#adc0ad")
    d.rounded_rectangle((1,11,86,24),7,STONE,INK)
    d.rounded_rectangle((2,9,85,20),6,CREST,SEAM)
    d.line((7,22,79,22),BRASS)
    d.ellipse((10,12,25,18),SEA,SEAM)
    d.ellipse((15,13,19,16),BRASS,SEAM)
    for x,y in ((35,32),(39,30),(44,29),(48,30),(52,32)):
        d.line((44,37,x,y),CREST,2)
    pearl(d,44,37,2)
    d.rounded_rectangle((62,4,77,16),2,STONE,INK)
    d.rectangle((64,6,70,10),DEEP,SEAM)
    d.rectangle((72,2,76,7),CREST,SEAM)
    d.polygon([(61,11),(75,11),(78,15),(76,18),(58,18)],CREST,SEAM)
    for x in (62,65,68):d.line((x,13,x+1,14),DEEP)
    ext=round(opening*6)
    d.rectangle((58,16,77,19+ext),STONE,SEAM)
    if ext>1:
        d.rectangle((59,17,75,16+ext),PLUM,INK)
        if not empty:
            d.rectangle((60,18,66,20),"#a6b79b",SEAM)
            d.point((70,19),SHINE)
    d.rectangle((58,18+ext,77,21+ext),CREST,SEAM)
    d.line((66,19+ext,70,19+ext),BRASS)
    return im


def silk_wrapping():
    im,d=canvas((82,56))
    for x in (3,73):d.rectangle((x,47,x+5,55),STONE,SEAM)
    d.rectangle((3,29,78,52),STONE,INK)
    for x in (8,42):
        d.rounded_rectangle((x,34,x+28,48),3,CREST,SEAM)
        d.rounded_rectangle((x+2,36,x+26,46),2,outline=DUSK)
    for x in (33,45):d.ellipse((x-1,39,x+2,42),BRASS,SEAM)
    d.rounded_rectangle((1,23,80,33),4,CREST,INK)
    d.line((4,30,77,30),DUSK)
    for x,y,w in ((6,18,17),(10,10,12)):
        d.rounded_rectangle((x,y,x+w,y+10),2,CREST,SEAM)
        d.line((x+w//2,y,x+w//2,y+10),HEM,2)
    for x in (10,16):d.ellipse((x,10,x+5,14),HEM,PLUM)
    d.ellipse((33,22,53,27),BRASS,SEAM)
    d.line((43,18,43,23),BRASS,3)
    d.ellipse((29,1,58,23),BRASS,INK)
    d.ellipse((32,3,55,20),"#9dbab5",SEAM)
    for x,y in ((35,15),(41,16)):d.line((x,y,x+9,y-9),CREST,2)
    for x in (29,56):d.ellipse((x-1,10,x+2,14),BRASS,SEAM)
    d.rounded_rectangle((63,19,75,26),2,PLUM,SEAM)
    d.ellipse((62,17,76,21),HEM,SEAM)
    d.ellipse((67,18,71,20),PLUM)
    d.polygon([(66,24),(62,30),(62,39),(57,37),(54,40),(56,29),(61,24)],HEM,PLUM)
    d.line([(30,26),(39,25),(46,27)],SEAM)
    for x in (29,33):d.ellipse((x,25,x+4,28),outline=INK)
    return im


def nacre_vault(opening,empty=False):
    im,d=canvas((47,72))
    for x in (10,36):d.rectangle((x,63,x+5,71),STONE,SEAM)
    d.rounded_rectangle((8,4,43,67),3,STONE,INK)
    d.rounded_rectangle((7,1,44,13),3,CREST,SEAM)
    for x in (8,38):
        d.rectangle((x,11,x+5,15),BRASS,SEAM)
    d.rectangle((12,17,40,62),DEEP,INK)
    for y in (34,52):
        d.line((13,y,39,y),DUSK,2)
        if not empty:
            d.rounded_rectangle((17,y-8,34,y-1),3,PLUM,INK)
            d.arc((20,y-7,30,y-2),180,360,HEM)
            d.line((24,y-4,27,y-4),BRASS)
    span=round(27*cos(opening*.62*pi))
    lift=round(4*sin(opening*.62*pi))
    def xy(u,y):return (13+round(span*u),y-round(lift*u))
    d.polygon([xy(0,17),xy(1,17),xy(1,62),xy(0,62)],SEA,INK)
    if abs(span)>8:
        cx,cy=xy(.48,34)
        for x,y in ((-7,-4),(-5,-8),(-2,-9),(1,-10),(5,-8),(7,-4)):
            d.line((cx,cy,cx+x,cy+y),DEEP,2)
            d.line((cx,cy-1,cx+x,cy+y-1),"#b5c6b6")
        pearl(d,cx,cy,2)
        x,y=xy(.24,40)
        d.ellipse((x-2,y-2,x+3,y+2),BRASS,SEAM)
        d.line((x,y,x+6,y),SHINE,2)
        d.point((x,y+5),INK)
        for i in range(3):
            points=[xy(t,51+i*3+dy) for t,dy in ((.10,0),(.28,1),(.46,-1),(.64,1),(.88,-1))]
            d.line(points,DEEP if i==1 else "#b4c5b4")
    for y in (24,51):d.rectangle((11,y,13,y+4),BRASS,SEAM)
    return im


def draw_furnishings(folder):
    glass_cases(folder,[(paint,None) for paint in
        (stud_steps,strand_arch,triple_bust,shell_brooch,sea_glass_pendant,silk_parcel)])
    silk_wrapping().save(folder/"sundries.png")
    opening_atlases(folder,"cashier",pearl_register)
    opening_atlases(folder,"safe",nacre_vault)
