"""Orla's original gold displays. Geometry and mounts follow their individual concepts."""
from math import pi, sin, cos, tau
from pixel_furniture import canvas, glass_cases, opening_atlases

INK="#513d37"
SEAM="#816047"
OAK="#ac7f56"
EDGE="#d4a777"
RED="#9a534f"
WINE="#753f48"
FOLD="#c38070"
MILK="#ead4ad"
SILK="#caae89"
BRASS="#ae803f"
GOLD="#deb565"
GLOW="#f6dc94"


def sun(d,x,y,r):
    for i in range(10):
        a=i*tau/10
        d.line((x+round(cos(a)*(r+1)),y+round(sin(a)*(r+1)),
                x+round(cos(a)*(r+3)),y+round(sin(a)*(r+3))),GOLD)
    d.ellipse((x-r,y-r,x+r,y+r),GOLD,BRASS)
    d.arc((x-r+1,y-r+1,x+r-1,y+r-1),185,280,GLOW)


def gold_ring(d,x,y,r,wide=False):
    d.ellipse((x-r,y-r+1,x+r,y+r),outline=BRASS,width=3 if wide else 2)
    d.arc((x-r,y-r,x+r-1,y+r-1),140,396,GOLD,2)
    d.line((x-r+2,y-r+1,x-r+3,y-r),GLOW)


def charm(d,x,y,shape):
    if shape=="drop":
        d.polygon([(x,y-5),(x+4,y),(x+3,y+3),(x,y+5),(x-3,y+3),(x-4,y)],GOLD,BRASS)
        d.line((x-2,y+1,x,y-3),GLOW)
    elif shape=="flower":
        for i in range(6):
            a=i*tau/6
            xx=x+round(3*cos(a));yy=y+round(3*sin(a))
            d.ellipse((xx-2,yy-2,xx+2,yy+2),GOLD,BRASS)
        d.point((x,y),GLOW)
    else:
        sun(d,x,y,3)


def chain_triptych(state):
    im,d=canvas((76,60))
    for x in (4,65):d.rectangle((x,52,x+6,59),OAK,INK)
    d.polygon([(4,12),(19,6),(20,3),(55,3),(56,6),(71,12),(71,46),(56,51),(19,51),(4,45)],BRASS,INK)
    for pts in [[(5,16),(17,11),(17,47),(5,43)],[(20,9),(55,9),(55,47),(20,47)],[(58,11),(69,16),(69,43),(58,47)]]:
        d.polygon(pts,WINE,SEAM)
    for x in (18,56):
        for y in (16,34):d.rectangle((x,y,x+2,y+4),GOLD,SEAM)
    for i,(l,r,top,bottom) in enumerate(((7,15,20,33),(26,46,13,37),(60,67,19,32))):
        d.point((l,top),GOLD);d.point((r,top),GOLD)
        if state==0 or (state==1 and i==2):
            d.line([(l,top),(l+1,bottom-6),((l+r)//2,bottom),(r-1,bottom-5),(r,top)],GOLD)
            if i==1:charm(d,36,bottom+3,"drop")
            else:d.point(((l+r)//2,bottom),GLOW)
    d.rounded_rectangle((1,45,74,56),3,RED,INK)
    d.line((4,48,71,48),EDGE)
    d.rectangle((6,49,69,54),outline=BRASS)
    sun(d,38,52,2)
    d.line([(4,45),(5,39),(70,39),(72,45)],SILK)
    return im


def bangle_axle(state):
    im,d=canvas((91,47))
    for x in (5,79):d.rectangle((x,40,x+6,46),GOLD,INK)
    d.rectangle((3,29,87,43),RED,INK)
    d.rectangle((6,32,84,40),outline=BRASS)
    d.arc((39,37,51,44),180,360,GOLD,2)
    for x,y in ((38,36),(43,34),(48,34),(53,36)):d.point((x,y),GLOW)
    d.polygon([(1,28),(6,18),(84,18),(90,28),(88,32),(2,32)],BRASS,INK)
    d.polygon([(4,28),(9,21),(81,21),(86,28)],SILK,SEAM)
    for x in (13,73):
        d.polygon([(x-5,28),(x-2,13),(x+2,13),(x+6,28)],RED,INK)
    d.rounded_rectangle((8,13,82,19),2,OAK,SEAM)
    d.line((11,14,79,14),EDGE)
    for i,(x,w) in enumerate(((24,10),(44,13),(64,10))):
        if state==0 or (state==1 and i==2):
            d.rounded_rectangle((x-w//2,8,x+w//2,24),3,GOLD,BRASS)
            d.arc((x-w//2,8,x+2,24),92,272,GLOW,2)
            # Left-facing annulus reveals the wooden axle inside each thick gold band.
            l=x-w//2
            d.ellipse((l-2,9,l+3,23),GOLD,BRASS)
            d.ellipse((l-1,13,l+2,19),OAK,SEAM)
            d.line((l-1,14,l+1,14),EDGE)
            if i==1:d.line([(x-1,11),(x+2,15),(x-1,19),(x+2,22)],BRASS)
            if i==2:
                for y in (11,16,21):d.point((x+1,y),SEAM)
    d.line([(3,28),(3,10),(9,4),(82,4),(87,10),(87,28)],BRASS)
    d.line((9,5,81,5),MILK)
    return im


def paired_rings(state):
    im,d=canvas((78,60))
    for x in (3,68):
        d.ellipse((x,52,x+6,59),GOLD,SEAM)
    d.rounded_rectangle((2,33,75,55),3,RED,INK)
    for i,x in enumerate((19,40)):
        d.rounded_rectangle((x,38,x+19,53),5,MILK,BRASS)
        d.line((x+1,52,x+17,52),EDGE)
        k=x+14 if i==0 else x+4
        d.ellipse((k-2,45,k+2,50),GOLD,BRASS)
        leaf_x=x+5 if i==0 else x+13
        d.line((leaf_x,49,leaf_x+2,44),BRASS)
        d.line((leaf_x,47,leaf_x-2,45),BRASS)
    for x in (10,66):sun(d,x,46,2)
    for pts in [[(3,33),(9,13),(24,10),(38,13),(39,36),(20,33)],
                [(39,36),(38,13),(54,10),(68,13),(75,33),(59,33)]]:
        d.polygon([(x,y+3) for x,y in pts],WINE,INK)
        d.polygon(pts,MILK,BRASS)
    d.line((38,14,39,34),OAK)
    for x in (24,56):
        d.rounded_rectangle((x-10,17,x+9,29),5,WINE,BRASS)
        d.line((x-8,27,x+7,27),FOLD)
    if state==0:
        gold_ring(d,24,23,4)
        d.ellipse((23,17,26,20),FOLD,SEAM)
        gold_ring(d,52,23,5,True)
    if state<2:gold_ring(d,58,24,4)
    d.line([(2,34),(3,9),(8,3),(69,3),(74,8),(75,33)],BRASS)
    d.line((9,4,68,4),MILK)
    return im


def earring_tree(state):
    im,d=canvas((63,64))
    for x in (8,50):d.rectangle((x,57,x+4,63),BRASS,SEAM)
    d.rounded_rectangle((4,41,59,60),7,"#ac7053",INK)
    for x in (8,18,28,38,48):
        d.rounded_rectangle((x,47,x+7,57),3,RED,SEAM)
    d.ellipse((2,35,60,49),BRASS,INK)
    d.ellipse((6,36,56,45),WINE,SEAM)
    d.ellipse((24,37,39,42),GOLD,BRASS)
    d.line([(32,38),(32,30),(29,26),(31,19),(32,12)],BRASS,3)
    for branch in [[(32,28),(24,22),(13,21)],[(31,20),(38,13),(42,13)],
                   [(32,31),(39,24),(49,22)]]:
        d.line(branch,BRASS,2)
        d.line(branch[:2],GOLD)
    for x,y in ((16,19),(24,18),(34,12),(40,11),(46,20)):
        d.polygon([(x-2,y),(x-3,y-3),(x,y-2),(x+1,y)],GOLD,BRASS)
    for i,(x,y) in enumerate(((15,22),(36,15),(47,23))):
        if state==0 or (state==1 and i==2):
            for dx in (-3,3):
                d.line((x+dx,y,x+dx,y+3),GOLD)
                if i==0:
                    d.ellipse((x+dx-2,y+3,x+dx+2,y+8),GOLD,BRASS)
                elif i==1:
                    d.ellipse((x+dx-2,y+3,x+dx+2,y+7),BRASS)
                    d.point((x+dx,y+5),GLOW)
                else:gold_ring(d,x+dx,y+6,3)
    d.line([(4,42),(4,9),(9,3),(53,3),(58,9),(58,42)],BRASS)
    d.line((9,4,52,4),MILK)
    return im


def keepsake_medals(state):
    im,d=canvas((73,55))
    d.polygon([(26,26),(47,26),(49,42),(61,44),(63,49),(62,54),(53,54),(50,51),
               (22,51),(19,54),(10,54),(10,49),(13,44),(23,43)],RED,INK)
    d.line([(12,49),(22,47),(50,47),(61,49)],GOLD)
    d.arc((31,39,41,45),180,360,GOLD)
    for xx in (30,35,41):d.point((xx,38),GLOW)
    d.polygon([(2,26),(8,3),(64,3),(70,25),(69,31),(3,31)],OAK,INK)
    d.polygon([(4,25),(10,5),(62,5),(68,25)],MILK,SEAM)
    for i,x in enumerate((18,36,54)):
        d.rounded_rectangle((x-7,8,x+7,21),2,WINE,SEAM)
        d.rectangle((x-4,22,x+4,24),SILK,SEAM)
        d.point((x,23),BRASS)
        if state==0 or (state==1 and i==2):
            d.ellipse((x-1,8,x+2,12),outline=GOLD)
            if i==0:
                for dx,dy in ((-2,-2),(2,-2),(-2,1),(2,1)):
                    d.ellipse((x+dx-2,15+dy-2,x+dx+2,15+dy+2),GOLD,BRASS)
                d.line((x,17,x+2,20),BRASS)
            else:charm(d,x,15,"flower" if i==1 else "sun")
    return im


def bridal_trousseau(state):
    im,d=canvas((79,57))
    for x,k in ((8,1),(69,-1)):
        d.polygon([(x-3,46),(x+4,46),(x+3*k,51),(x+6*k,53),(x+4*k,56),(x-k,56),(x-3*k,53)],RED,INK)
    d.rounded_rectangle((4,25,74,49),5,RED,INK)
    d.rounded_rectangle((7,36,71,46),3,WINE,GOLD)
    for x in (4,74):d.ellipse((x-3,30,x+3,38),outline=BRASS,width=2)
    d.rounded_rectangle((6,2,72,27),4,RED,INK)
    d.rounded_rectangle((9,5,69,24),3,WINE,BRASS)
    d.pieslice((33,18,44,28),180,360,GOLD)
    for a in range(200,350,24):
        rad=a*pi/180
        d.line((39+round(cos(rad)*7),23+round(sin(rad)*7),39+round(cos(rad)*10),23+round(sin(rad)*10)),GOLD,2)
    d.polygon([(8,26),(70,26),(73,33),(69,37),(8,37),(5,33)],MILK,SEAM)
    for x in (13,24,35,46,58,66):
        d.line([(x,27),(x-2,30),(x+1,33)],SILK)
    for x in (28,50):d.line((x,26,x,36),OAK)
    if state==0:
        d.ellipse((12,28,24,34),outline=BRASS,width=3)
        d.arc((12,27,24,33),125,350,GOLD,2)
        charm(d,39,31,"drop")
    if state<2:
        for x in (57,64):d.ellipse((x-3,29,x+3,34),outline=BRASS,width=2)
    d.rounded_rectangle((32,38,46,42),2,BRASS,SEAM)
    d.ellipse((36,37,42,44),GOLD,SEAM)
    d.point((39,40),SEAM)
    return im


def gold_counter(opening,empty=False):
    im,d=canvas((93,52))
    for x in (3,82):d.rectangle((x,42,x+6,51),OAK,INK)
    d.rectangle((3,25,89,48),OAK,INK)
    for x in (9,65):
        d.rectangle((x,29,x+18,44),SEAM,EDGE)
        for xx in (x+4,x+11):d.line((xx,31,xx,42),OAK)
    d.polygon([(1,24),(6,16),(86,16),(91,24),(89,28),(2,28)],OAK,INK)
    d.line((3,25,88,25),EDGE)
    d.polygon([(34,17),(62,17),(65,24),(65,43),(32,43),(32,25)],RED,SEAM)
    d.line((33,40,64,40),GOLD)
    for x in range(33,65,3):d.line((x,42,x,45),BRASS)
    d.pieslice((43,35,55,45),180,360,GOLD)
    for x,y in ((41,34),(45,31),(50,30),(55,32),(58,35)):d.line((x,y,x+1,y+2),GOLD)
    d.ellipse((13,22,27,26),OAK,INK)
    d.line((20,4,20,23),BRASS,3)
    d.line((20,5,20,22),GLOW)
    d.line((8,7,32,7),BRASS,2)
    d.ellipse((18,1,22,6),GOLD,SEAM)
    for x,y in ((9,7),(31,7)):
        d.line([(x-5,y+10),(x,y),(x+5,y+10)],SEAM)
        d.pieslice((x-6,y+7,x+6,y+15),0,180,GOLD,SEAM)
        d.line((x-5,y+11,x+5,y+11),GLOW)
    d.rounded_rectangle((70,9,84,18),2,RED,INK)
    d.arc((72,5,82,13),180,360,BRASS,2)
    d.rectangle((72,10,82,13),BRASS,SEAM)
    for x in (73,76,79):d.point((x,11),MILK)
    d.polygon([(69,15),(83,15),(86,20),(84,23),(66,23)],RED,INK)
    for x in (70,74,78,82):d.ellipse((x,17,x+2,19),GOLD,SEAM)
    d.line([(85,15),(88,14),(89,12)],SEAM,2)
    step=round(opening*7)
    d.rectangle((66,21,85,25+step),SEAM,INK)
    if step>1:
        d.rectangle((68,22,83,21+step),WINE,INK)
        if not empty:
            d.rectangle((69,23,76,26),"#acb28a",SEAM)
            d.point((80,24),GOLD)
    d.rectangle((65,23+step,86,26+step),RED,INK)
    d.line((72,24+step,79,24+step),GOLD)
    return im


def ribbon_table():
    im,d=canvas((87,55))
    for x in (3,77):
        d.rectangle((x,29,x+6,54),OAK,INK)
        d.line((x+2,32,x+2,49),EDGE)
        d.rectangle((x,50,x+6,53),BRASS,SEAM)
    d.rectangle((8,44,78,49),OAK,INK)
    for x,c in ((12,MILK),(34,RED),(54,MILK)):
        d.rounded_rectangle((x,39,x+19,45),3,c,SEAM)
        for dx in (3,9,15):d.line((x+dx,44,x+dx+3,40),FOLD)
    d.polygon([(1,26),(5,20),(80,20),(85,27),(84,31),(2,31)],OAK,INK)
    d.line((3,28,83,28),EDGE)
    d.rectangle((33,26,61,36),MILK,SEAM)
    for x in range(34,61,3):d.point((x,35),BRASS)
    sun(d,48,30,3)
    d.rectangle((6,17,23,26),MILK,SEAM)
    d.line((14,16,14,25),RED,2)
    for x in (9,15):d.ellipse((x,13,x+6,18),RED,SEAM)
    d.rounded_rectangle((26,17,39,24),3,RED,SEAM)
    for x in (26,37):d.ellipse((x-1,16,x+2,25),OAK,SEAM)
    d.line([(30,23),(26,27),(25,35),(23,38)],RED,2)
    d.ellipse((41,21,50,26),BRASS,SEAM)
    d.line((46,23,46,14),OAK,3)
    d.ellipse((43,12,48,17),OAK,SEAM)
    d.ellipse((57,23,71,27),BRASS,SEAM)
    d.line((64,16,64,23),BRASS,2)
    d.ellipse((56,1,72,20),GOLD,INK)
    d.ellipse((58,3,70,18),"#9db5b0",SEAM)
    d.line((60,14,67,6),"#e0ddbf",2)
    d.ellipse((72,18,82,28),MILK,SEAM)
    for x,y in ((74,14),(78,11),(81,14)):
        d.line((77,21,x,y),"#698065")
        d.ellipse((x-2,y-2,x+2,y+2),MILK,SEAM)
        d.point((x,y),GOLD)
    return im


def bridal_safe(opening,empty=False):
    im,d=canvas((68,41))
    for x in (4,57):d.rectangle((x,34,x+7,40),BRASS,SEAM)
    d.polygon([(2,8),(6,3),(62,3),(66,8),(66,37),(2,37)],RED,INK)
    d.line((7,5,61,5),FOLD)
    d.rectangle((5,11,63,34),WINE,BRASS)
    for y in (21,32):
        d.line((6,y,61,y),OAK,2)
        if not empty:
            for x in (12,36):
                d.rounded_rectangle((x,y-7,x+16,y-1),2,RED,SEAM)
                d.line((x+2,y-5,x+14,y-5),GOLD)
    for x,k in ((5,1),(62,-1)):
        span=round(28*cos(opening*.55*pi))*k
        tilt=round(4*sin(opening*.55*pi))
        end=x+span
        d.polygon([(x,10),(end,10+tilt),(end,34+tilt),(x,34)],RED,INK)
        if abs(span)<8:continue
        l,r=sorted((x,end))
        d.rectangle((l+2,12,r-2,31),outline=BRASS)
        d.arc((l+4,12,r-4,18),0,180,GOLD)
        d.line((l+7,27,r-6,27),BRASS)
        if k==1:sun(d,end-2,22,5)
        else:
            d.ellipse((end-2,20,end+4,26),GOLD,SEAM)
            d.line((end+1,24,end+1,28),BRASS)
    for x in (3,60):
        d.rectangle((x,8,x+4,11),BRASS,SEAM)
        d.rectangle((x,33,x+4,36),BRASS,SEAM)
    return im


def draw_furnishings(folder):
    glass_cases(folder,[
        (chain_triptych,[(6,39),(69,39),(71,45),(4,45)]),
        (bangle_axle,[(8,5),(82,5),(86,10),(86,28),(4,28),(4,10)]),
        (paired_rings,[(7,4),(69,4),(73,9),(73,32),(4,32),(4,9)]),
        (earring_tree,[(9,4),(53,4),(57,9),(57,41),(5,41),(5,9)]),
        (keepsake_medals,[(10,5),(62,5),(68,25),(4,25)]),
        (bridal_trousseau,[(9,25),(69,25),(72,33),(68,36),(9,36),(6,33)]),
    ])
    ribbon_table().save(folder/"sundries.png")
    opening_atlases(folder,"cashier",gold_counter)
    opening_atlases(folder,"safe",bridal_safe)
