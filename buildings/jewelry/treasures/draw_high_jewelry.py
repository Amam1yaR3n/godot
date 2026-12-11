"""Individual integer-pixel masters for the named high jewelry collection."""
import math

from draw_treasures import Master, DEST, IRON, STEEL, SILVER, PEARL, BRONZE, GOLD, AMBER, LIGHT, CLEAR


def pearl(a,x,y,r):
    a.oval((x-r,y-r,x+r,y+r),"#cbbeb4","#766d76")
    a.oval((x-r+1,y-r+1,x+r-1,y+r-2),"#e4dbca")
    a.d.point((x-1,y-1),"#fff8db")


def cabochon(a, box, colors):
    x,y,u,v=box
    edge,shade,base,light=colors
    a.oval(box,shade,edge)
    a.oval((x+2,y+1,u-2,v-3),base)
    a.arc((x+3,y+2,u-3,v-3),199,282,light,2)
    a.d.point((x+(u-x)//3,y+3),PEARL)


def cushion(a,x,y,w,h,tones):
    """A clipped-corner cushion, crown facets converging on a broad table."""
    edge,dark,mid,pale=tones
    k=max(2,min(h,w)//5)
    a.poly([(x+k,y),(x+w-k,y),(x+w,y+k),(x+w,y+h-k),(x+w-k,y+h),
            (x+k,y+h),(x,y+h-k),(x,y+k)],mid,edge)
    a.poly([(x+1,y+k),(x+k,y+1),(x+2*k,y+k),(x+k,y+2*k)],pale)
    a.poly([(x+w-k,y+1),(x+w-1,y+k),(x+w-k,y+h-k),(x+w-2*k,y+h-2*k)],dark)
    a.poly([(x+k,y+h-1),(x+2*k,y+h-k),(x+w-2*k,y+h-k),(x+w-k,y+h-1)],dark)
    a.line([(x+k+1,y+1),(x+w-k-1,y+1)],pale)


def teardrop(a,x,y,rx,ry,tones):
    edge,dark,mid,pale=tones
    a.poly([(x,y-ry),(x+rx-2,y-1),(x+rx,y+ry//3),(x+rx-1,y+ry-3),
            (x+2,y+ry),(x-2,y+ry),(x-rx+1,y+ry-3),(x-rx,y+ry//3),(x-rx+2,y-1)],mid,edge)
    a.poly([(x,y-ry+3),(x+rx-2,y+2),(x+2,y+ry-2),(x+3,y+2)],dark)
    a.poly([(x-1,y-ry+5),(x-2,y+2),(x-rx+2,y+4)],pale)
    a.line([(x-rx+2,y+5),(x-2,y+ry-2)],pale)


DIAMOND=(IRON,STEEL,SILVER,PEARL)
SAPPHIRE=("#22344d","#273e68","#385f9a","#83accd")
EMERALD=("#193e36","#226348","#429b6c","#a3d7a6")
PIGEON=("#592e3a","#862737","#c44048","#f5a18e")
PINK=("#714257","#ae5277","#df809e","#ffd2db")


def windsor_panther():
    a=Master(79,70)
    cabochon(a,(6,38,65,65),SAPPHIRE)
    a.arc((5,38,66,68),7,172,IRON,4)
    a.arc((6,39,65,67),10,169,SILVER,2)
    for x,y in [(12,58),(16,62),(21,64),(27,65),(43,65),(50,64),(57,61)]:
        a.rose_cut(x,y,2)
    a.rose_cut(35,65,4)
    body=[(11,11),(16,7),(21,6),(23,3),(26,4),(28,8),(31,18),(35,22),(44,22),
          (54,20),(61,22),(66,27),(68,34),(65,40),(60,41),(53,38),(48,33),
          (42,32),(33,35),(24,35),(17,39),(15,43),(10,43),(11,38),(17,32),
          (23,29),(19,24),(21,15),(16,16),(12,15),(9,14)]
    a.poly(body,"#d8d9d5",IRON)
    a.line([(22,31),(17,35),(12,42)],STEEL,2)
    a.line([(31,29),(26,33),(20,36),(17,41),(13,42)],IRON,4)
    a.line([(31,28),(26,32),(20,35),(16,40)],PEARL,2)
    a.line([(63,28),(70,34),(73,42),(72,49),(67,55),(60,57)],IRON,5)
    a.line([(63,28),(69,34),(71,42),(70,48),(66,53),(60,55)],SILVER,3)
    a.line([(58,29),(55,34),(57,37),(63,39),(58,39),(52,37)],STEEL)
    a.line([(11,12),(16,9),(20,9)],PEARL,2)
    a.d.point((16,10),"#384d40")
    for x,y in [(20,7),(24,10),(21,14),(25,17),(24,22),(28,26),(24,29),(32,24),
                (37,26),(41,23),(44,29),(49,24),(54,22),(60,25),(61,32),(56,28),
                (66,31),(69,37),(70,44),(66,51),(53,34),(20,34),(14,38)]:
        a.oval((x-1,y-1,x+1,y+1),"#42516a")
        a.d.point((x-1,y-2),PEARL)
    return a


def bird_on_a_rock():
    a=Master(81,76)
    cushion(a,11,39,54,34,("#795225","#c78d2d","#f3c447","#ffeb89"))
    a.poly([(22,48),(31,43),(54,43),(59,48),(52,51),(28,52)],"#fff094")
    a.poly([(20,53),(28,54),(25,61),(18,67)],"#e6a52c")
    a.poly([(29,61),(50,61),(57,67),(24,67)],"#fadd65")
    for x,y in [(14,41),(62,41),(14,70),(62,70)]:a.oval((x-2,y-2,x+2,y+2),AMBER,BRONZE)
    a.poly([(5,21),(12,16),(13,10),(17,7),(21,8),(25,11),(27,17),(35,22),
            (46,23),(57,20),(70,9),(78,3),(76,12),(68,22),(57,31),(43,35),
            (27,37),(18,34),(13,28),(11,23)],SILVER,IRON)
    a.poly([(4,20),(11,16),(14,19),(11,22)],AMBER,BRONZE)
    a.poly([(17,9),(14,3),(18,5),(18,1),(21,5),(24,2),(23,8)],AMBER,BRONZE)
    a.oval((13,15,17,19),"#a43b43",IRON)
    a.line([(24,21),(34,27),(44,28),(52,25),(64,16)],STEEL,2)
    for x,y in [(17,12),(20,15),(19,20),(22,24),(17,24),(20,28),(25,31),
                (28,27),(31,30),(35,31),(40,30),(46,26),(56,23),(64,17),(70,12)]:
        a.rose_cut(x,y,2)
    a.line([(24,35),(21,39),(14,41),(12,44)],BRONZE,3)
    a.line([(24,35),(21,38),(15,40),(13,43)],AMBER)
    a.line([(30,35),(27,39),(22,42),(20,44)],GOLD,2)
    return a


def la_peregrina():
    a=Master(101,80)
    for sign in (-1,1):
        for coords,r in [([(42,2),(39,7),(34,11),(29,15),(23,18),(17,20),(11,22)],3),
                         ([(43,10),(42,17),(39,23),(34,28),(28,32),(21,35),(14,37)],4)]:
            pts=[(50+sign*x,y+3) for x,y in coords]
            a.line(pts,STEEL,2)
            for x,y in pts:pearl(a,x,y,r)
    for dx,dy in [(0,-7),(8,-2),(5,6),(-5,6),(-8,-2)]:
        x,y=50+dx,35+dy
        a.oval((x-5,y-6,x+5,y+5),SILVER,IRON)
        a.arc((x-4,y-5,x+4,y+4),180,290,PEARL,2)
        cabochon(a,(x-3,y-4,x+3,y+3),PIGEON)
    a.rose_cut(50,35,4)
    a.link(47,46,6,7);a.rose_cut(50,54,3)
    a.poly([(50,54),(54,58),(57,63),(59,68),(58,72),(55,76),(51,78),
            (46,77),(42,73),(41,69),(43,64),(46,59)],"#c1adb0","#776b73")
    a.oval((44,62,56,75),"#e1d4bf")
    a.oval((45,62,53,71),"#eee8d7")
    a.line([(46,66),(48,62),(50,60)],"#fff9e5",2)
    return a


def hutton_jadeite():
    a=Master(109,58)
    # Leave the lower-right interval for the jewelled clasp.
    arc=[math.radians(68+i*(312/26)) for i in range(27)]
    centers=[(54+round(48*math.cos(t)),27+round(20*math.sin(t))) for t in arc]
    a.line(centers,"#345b42",2)
    for theta,(x,y) in zip(arc,centers):
        r=4+round(1.3*(1+math.sin(theta)))
        a.oval((x-r,y-r,x+r,y+r),"#3e9b69","#24553d")
        a.oval((x-r+2,y-r+1,x+r-1,y+r-2),"#258352")
        a.arc((x-r+1,y-r+1,x+r-2,y+r-2),185,279,"#7fcf9b",2)
        a.line([(x-2,y-2),(x,y-3)],"#cbebbe")
    a.poly([(68,44),(87,34),(94,37),(94,43),(76,52),(69,51)],SILVER,IRON)
    a.poly([(74,42),(84,37),(88,40),(87,45),(78,49),(74,47)],"#b23c4a","#632e40")
    a.line([(76,43),(83,39)],"#f69794",2)
    a.line([(69,46),(73,44),(75,49)],PEARL,2)
    a.line([(87,37),(91,35),(93,40)],PEARL,2)
    return a


def taylor_emeralds():
    a=Master(111,85)
    for sign in (-1,1):
        centers=[(55+sign*dx,y) for dx,y in [(51,3),(48,9),(45,15),(41,21),(36,27),(30,32),(23,36),(14,39)]]
        a.line(centers+[(55,43)],STEEL,3)
        for i,(x,y) in enumerate(centers):
            r=2 if i<3 else 3
            a.box((x-r-1,y-r-1,x+r+1,y+r+2),SILVER,IRON)
            a.box((x-r,y-r,x+r,y+r+1),EMERALD[2],EMERALD[0])
            a.d.point((x-1,y-1),EMERALD[3])
            if i>=4:
                a.rose_cut(x-sign*4,y+3,2)
                a.d.point((x+sign*r,y+r+1),PEARL)
    cushion(a,50,37,10,12,EMERALD)
    a.link(52,49,6,8)
    a.poly([(46,57),(63,57),(68,62),(68,74),(62,81),(47,81),(41,75),(41,63)],SILVER,IRON)
    for x,y in [(46,60),(51,58),(57,58),(63,60),(66,65),(66,71),(63,77),(57,79),(51,79),(46,77),(43,71),(43,65)]:
        a.rose_cut(x,y,2)
    cushion(a,46,61,17,15,EMERALD)
    a.line([(49,72),(54,66),(59,65)],"#66ae88")
    return a


def sunrise_ruby():
    a=Master(66,49)
    a.oval((3,20,62,46),SILVER,IRON)
    a.oval((8,24,57,40),CLEAR,IRON)
    a.arc((5,21,60,44),8,165,PEARL,2)
    for x,y in [(12,35),(18,39),(43,40),(51,36)]:a.d.point((x,y),STEEL)
    for flip in (False,True):
        def side(pts): return [(65-x if flip else x,y) for x,y in pts]
        a.poly(side([(6,13),(15,10),(23,14),(22,25),(15,30),(8,25)]),SILVER,IRON)
        a.poly(side([(8,15),(15,12),(19,15),(14,20)]),PEARL)
        a.poly(side([(15,21),(20,16),(20,24),(16,27)]),"#8795b0")
        a.line(side([(8,16),(11,23),(15,27)]),"#d0d4e5")
    cushion(a,18,3,30,28,PIGEON)
    a.poly([(22,12),(29,6),(37,7),(40,11),(35,17),(26,18)],"#ac1934")
    a.poly([(24,22),(34,20),(39,24),(35,28),(27,28)],"#a41f32")
    a.line([(22,13),(25,9),(28,8)],"#f9a391",2)
    for x,y in [(19,6),(45,6),(19,27),(44,28)]:
        a.oval((x-2,y-2,x+2,y+2),STEEL,IRON);a.d.point((x-1,y-1),PEARL)
    return a


def pink_star():
    a=Master(67,55)
    a.oval((21,26,64,52),SILVER,IRON);a.oval((24,29,60,47),CLEAR,IRON)
    a.arc((22,28,63,51),24,151,PEARL)
    a.line([(55,16),(57,26),(63,36)],IRON,3);a.line([(55,16),(57,25),(62,35)],SILVER)
    # Inclined oval table and an offset pavilion fan.
    rim=[(4,24),(8,17),(16,12),(27,7),(41,3),(51,3),(57,6),(59,12),(56,21),
         (48,28),(37,34),(25,38),(14,39),(7,36),(3,31)]
    a.poly(rim,PINK[2],PINK[0])
    hub=(31,21)
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        mid=(round((p[0]+q[0])/2),round((p[1]+q[1])/2))
        cut=(round(.55*mid[0]+.45*hub[0]),round(.55*mid[1]+.45*hub[1]))
        a.poly([p,cut,hub],("#d34a83","#f3b0c4","#bf4b80","#ef87ad")[i%4])
        a.poly([q,cut,p],("#f9c7d7","#bc4277","#e96ca0")[i%3])
    a.line(rim+[rim[0]],PINK[0])
    a.line([(10,20),(16,14),(21,12)],"#ffe2ee",2)
    for x,y in [(12,16),(50,4),(49,27),(14,38)]:
        a.oval((x-2,y-2,x+2,y+2),SILVER,IRON);a.d.point((x-1,y-1),PEARL)
    return a


def apollo_artemis():
    a=Master(88,62)
    for x,tones in [(22,("#20547a","#2574a4","#43a4d1","#b4ebef")),(66,PINK)]:
        a.rose_cut(x,6,5)
        a.line([(x,11),(x,28)],STEEL,2)
        for y in (15,22):a.rose_cut(x,y,2)
        a.link(x-2,25,5,5)
        teardrop(a,x,42,12,16,DIAMOND)
        teardrop(a,x,42,9,13,tones)
        a.poly([(x,32),(x+2,40),(x-3,45),(x-5,42)],tones[3])
        a.poly([(x-3,47),(x,43),(x+4,47),(x+1,52)],tones[2])
        for dx,dy in [(-4,-8),(4,-8),(-8,0),(8,0),(-10,6),(10,6),(-6,12),(6,12),(0,15)]:
            a.d.point((x+dx,42+dy),PEARL)
    pair=Master(130,72)
    pair.image.alpha_composite(a.image.crop((0,0,44,62)),(0,10))
    pair.image.alpha_composite(a.image.crop((44,0,88,62)),(86,0))
    return pair


def serpenti_watch():
    a=Master(75,67)
    for cx,cy in [(52,33),(39,34),(26,35)]:
        coil=Master(75,67)
        # Tilt the coil towards the viewer, using its centreline for segmented scales.
        pts=[]
        for j in range(60):
            t=2*math.pi*j/60
            pts.append((round(cx+14*math.cos(t)+7*math.sin(t)),round(cy-26*math.sin(t))))
        coil.line(pts+[pts[0]],BRONZE,9)
        coil.line(pts+[pts[0]],GOLD,7)
        for j in range(0,60,3):
            part=[pts[(j+k)%60] for k in range(3)]
            coil.line(part,AMBER if pts[j][0]<cx+6 else "#ae7845",6)
            coil.line(part[:2],LIGHT if pts[j][0]<cx else "#d9a461",2)
        a.image.alpha_composite(coil.image)
    a.oval((12,25,29,46),AMBER,BRONZE)
    a.oval((15,27,26,43),"#f2dcac",BRONZE)
    a.line([(18,31),(20,35),(24,30)],IRON)
    for x,y in [(20,29),(17,35),(24,35),(20,41)]: a.d.point((x,y),GOLD)
    a.poly([(2,32),(5,24),(12,17),(22,15),(28,17),(30,21),(25,26),(19,28),
            (12,34),(6,36)],SILVER,IRON)
    for x,y in [(8,27),(12,22),(16,19),(21,18),(26,20),(20,23),(15,25),(11,29)]:
        a.rose_cut(x,y,2)
    a.oval((4,29,8,33),EMERALD[2],EMERALD[0])
    a.oval((14,27,18,31),EMERALD[2],EMERALD[0])
    return a


def cullinan_brooch():
    a=Master(41,66)
    cushion(a,6,1,28,22,DIAMOND)
    a.poly([(10,7),(16,3),(23,4),(19,9),(14,11)],"#e9e7ec")
    a.poly([(12,16),(16,12),(24,12),(29,15),(22,19)],"#f9f3e9")
    a.poly([(23,6),(29,4),(31,8),(28,12)],"#8592a9")
    a.link(18,23,5,6)
    teardrop(a,20,45,16,18,DIAMOND)
    rays=[(20,28),(25,39),(32,46),(34,52),(31,58),(24,61),(16,62),
          (9,58),(6,52),(8,46),(15,36)]
    for j,(p,q) in enumerate(zip(rays,rays[1:]+rays[:1])):
        mid=((p[0]+q[0])//2,(p[1]+q[1])//2)
        a.poly([p,(19,51),mid],("#9daec4","#f6f2ee","#8896ac","#dae2e8")[j%4])
    a.line([(10,45),(15,38),(16,35)],PEARL,2)
    for x,y in [(7,4),(32,4),(8,20),(32,20),(7,57),(33,57)]:
        a.oval((x-1,y-1,x+2,y+2),SILVER,IRON);a.d.point((x,y-1),PEARL)
    return a


def zip_necklace():
    a=Master(97,77)
    for sign in (-1,1):
        pts=[(48+sign*dx,y) for dx,y in [(45,3),(42,8),(32,14),(20,20),(11,25),(5,31),(2,36)]]
        a.line(pts,BRONZE,7);a.line(pts,AMBER,5)
        for i in range(15):
            dx=round(44-2.8*i)
            y=round(5+1.73*i+max(0,i-10)*.85)
            x=48+sign*dx
            a.line([(x,y-2),(x-sign*2,y+1)],BRONZE,2)
            a.d.point((x-sign,y-2),LIGHT)
            if i%2==0:a.rose_cut(x+sign*2,y+2,2)
    a.poly([(42,29),(48,26),(54,29),(53,37),(50,40),(46,40),(43,37)],AMBER,BRONZE)
    for y in (30,34,37):a.rose_cut(48,y,2)
    a.link(44,39,8,7,True)
    a.oval((41,44,55,49),AMBER,BRONZE)
    for dx,length in [(-12,16),(-8,21),(-4,24),(0,28),(4,24),(8,21),(12,16)]:
        tip=(48+dx,46+length)
        a.line([(48+dx//3,48),tip],BRONZE,2)
        for j in range(2,length-1,3):
            x=48+round(dx*(.35+.65*j/length))
            a.line([(x,47+j),(x,48+j)],LIGHT)
        a.oval((tip[0]-1,tip[1]-1,tip[0]+2,tip[1]+2),AMBER,BRONZE)
    return a


def dragonfly_hairpin():
    a=Master(118,59)
    a.poly([(2,55),(72,23),(77,21),(76,25),(7,55)],SILVER,IRON)
    a.line([(6,54),(70,25)],PEARL)
    wings=[[(75,22),(68,13),(53,5),(44,4),(41,7),(45,12),(60,20),(71,23)],
           [(75,24),(64,21),(52,22),(44,27),(43,31),(50,32),(64,28)],
           [(79,21),(91,13),(106,8),(114,9),(115,12),(109,18),(95,22),(80,25)],
           [(79,25),(92,23),(104,26),(108,31),(104,34),(91,32)]]
    for pts,(x,y) in zip(wings,[(53,10),(53,27),(104,15),(97,28)]):
        a.line(pts+[pts[0]],BRONZE,3);a.line(pts+[pts[0]],AMBER)
        start=pts[0];a.line([start,(x,y)],GOLD,2)
        for dx in (-5,4):
            a.arc((x+dx-3,y-3,x+dx+3,y+2),0,325,GOLD)
        a.oval((x-3,y-2,x+3,y+2),PIGEON[2],BRONZE);a.d.point((x-1,y-1),PIGEON[3])
    for x in (70,87):
        a.line([(77,19),(x,7)],BRONZE,2);pearl(a,x,6,3)
    a.poly([(75,23),(81,25),(76,33),(72,40),(62,47),(68,39)],"#318e98",BRONZE)
    a.line([(77,28),(74,31),(71,38),(65,44)],"#79c3bc")
    for x,y in [(75,31),(72,36),(69,40)]:a.line([(x-1,y),(x+1,y+1)],AMBER)
    cabochon(a,(72,17,82,28),PIGEON)
    return a


def andes_crown():
    a=Master(85,80)
    a.oval((5,54,79,75),GOLD,BRONZE);a.oval((9,56,75,70),CLEAR,BRONZE)
    a.arc((9,55,75,72),182,353,LIGHT,2)
    for sign in (-1,1):
        def flank(pts):return [(42+sign*x,y) for x,y in pts]
        for pts in [[(35,66),(39,53),(39,40),(35,32),(26,25),(15,21),(2,18)],
                    [(27,65),(30,55),(29,43),(24,33),(16,25),(2,18)],
                    [(8,63),(13,55),(17,52),(13,46),(5,43),(1,38),(5,32),(13,30),(13,26),(8,25),(2,31)]]:
            a.line(flank(pts),BRONZE,4);a.line(flank(pts),AMBER,2)
        for x,y in [(34,42),(29,30),(18,26),(12,49),(28,59),(19,56),(8,38)]:
            X=42+sign*x
            a.arc((X-4,y-4,X+4,y+3),10,322,GOLD,2)
            a.d.point((X-2,y-2),LIGHT)
        for x,y in [(34,42),(21,28),(36,56)]:
            X=42+sign*x
            for dx,dy in [(0,-2),(-2,1),(2,1)]:
                a.oval((X+dx-1,y+dy-1,X+dx+1,y+dy+1),EMERALD[2],EMERALD[0])
    a.poly([(5,64),(17,62),(42,64),(65,62),(79,63),(78,73),(65,76),(41,78),(18,76),(5,72)],AMBER,BRONZE)
    a.line([(7,71),(17,74),(42,76),(67,74),(77,71)],LIGHT)
    for x,y,w,h in [(6,65,6,7),(18,66,9,7),(35,66,15,9),(58,66,9,7),(73,64,6,7)]:
        cushion(a,x,y,w,h,EMERALD)
    a.poly([(42,42),(46,46),(49,49),(47,54),(42,62),(37,54),(35,50),(39,46)],AMBER,BRONZE)
    a.rose_cut(42,51,4,EMERALD)
    a.oval((37,11,47,20),AMBER,BRONZE);a.d.point((40,13),LIGHT)
    a.line([(42,1),(42,12)],BRONZE,4);a.line([(37,5),(47,5)],BRONZE,4)
    a.line([(42,1),(42,11)],LIGHT,2);a.line([(37,5),(47,5)],AMBER,2)
    return a


def marie_louise():
    a=Master(113,50)
    a.arc((3,33,110,47),3,177,IRON,5)
    a.arc((4,33,109,45),2,177,SILVER,3)
    for x,y,rx,ry in [(6,35,3,4),(15,28,4,6),(27,24,5,7),(40,19,6,8),
                        (56,12,7,10),(72,19,6,8),(85,24,5,7),(97,28,4,6),(106,35,3,4)]:
        a.oval((x-rx-2,y-ry-2,x+rx+2,y+ry+2),STEEL,IRON)
        cabochon(a,(x-rx,y-ry,x+rx,y+ry),("#356470","#488b9a","#76c6c9","#b2e4db"))
        for deg in range(0,360,45):
            t=math.radians(deg)
            a.d.point((x+round((rx+2)*math.cos(t)),y+round((ry+2)*math.sin(t))),PEARL)
    for sign in (-1,1):
        for dx,y in [(8,34),(20,34),(34,38),(44,39)]:
            x=56+sign*dx
            a.arc((x-7,y-5,x+7,y+5),154,455,IRON,3)
            a.arc((x-7,y-5,x+7,y+5),154,455,SILVER)
            a.line([(x-sign*6,y+2),(x+sign*3,y+7)],PEARL,2)
        for dx in (1,12,24,35,46):
            a.rose_cut(56+sign*dx,44-round(dx/14),2)
    a.poly([(56,24),(60,30),(60,34),(57,37),(56,42),(53,37),(51,33),(52,29)],SILVER,IRON)
    a.rose_cut(56,33,3)
    return a


def toussaint():
    a=Master(119,87)
    for sign in (-1,1):
        for tier,(start,depth,n) in enumerate([(4,24,10),(13,34,12),(20,47,13)]):
            pts=[]
            for j in range(n):
                t=j/(n-1)
                dx=round(52*(1-t)+5*t)
                sag=13*t*(1-t)*4 if tier else 6*t*(1-t)*4
                pts.append((59+sign*dx,round(start*(1-t)+depth*t+sag)))
            a.line(pts,STEEL,2)
            for j,(x,y) in enumerate(pts):
                a.rose_cut(x,y,3 if j%3==0 or tier==0 else 2)
        for x,y in [(53,5),(51,15),(47,22)]:
            X=59+sign*x
            a.poly([(X-3,y-3),(X+1,y-4),(X+4,y+3),(X,y+5)],SILVER,IRON)
            a.line([(X-1,y-2),(X+1,y+2)],PEARL)
    for y,w,h in [(24,9,6),(32,8,8),(42,11,6)]:
        cushion(a,59-w//2,y,w,h,DIAMOND)
    for x in (53,65):
        for y in (50,55,60,64):a.rose_cut(x,y,2)
    cushion(a,53,48,13,18,DIAMOND)
    a.line([(56,51),(63,51),(63,61)],PEARL)
    a.line([(56,53),(56,62),(62,62)],STEEL)
    a.rose_cut(59,68,3)
    teardrop(a,59,76,6,8,DIAMOND)
    return a


def evenstar():
    a=Master(48,69)
    a.poly([(24,1),(27,3),(26,7),(24,11),(21,5),(21,3)],SILVER,IRON)
    a.d.point((23,3),PEARL)
    a.link(22,9,5,5)
    for sign in (-1,1):
        def leaf(points):return [(24+sign*dx,y) for dx,y in points]
        for pts in [[(0,13),(5,16),(8,22),(16,22),(20,18),(18,28),(15,34),(9,39),(6,46),(1,52)],
                    [(20,18),(17,22),(16,28),(13,32),(6,35),(2,40),(0,46)],
                    [(1,40),(5,45),(6,50),(5,55),(2,61),(0,66)]]:
            a.line(leaf(pts),IRON,3)
            a.line(leaf(pts),SILVER)
        a.line(leaf([(18,22),(16,29),(12,33)]),PEARL)
    for dx,dy in [(0,-10),(-9,-5),(9,-5),(-8,5),(8,5),(0,11)]:
        cx,cy=24,28
        end=(cx+dx,cy+dy)
        mx,my=cx+dx*.58,cy+dy*.58
        length=math.hypot(dx,dy)
        nx,ny=round(-dy/length*2.7),round(dx/length*2.7)
        left=(round(mx)+nx,round(my)+ny);right=(round(mx)-nx,round(my)-ny)
        a.poly([(cx,cy),left,end,right],SILVER,IRON)
        a.line([left,end],PEARL)
        a.line([(cx,cy),right],STEEL)
    a.rose_cut(24,28,2)
    return a


if __name__ == "__main__":
    for draw in (windsor_panther, bird_on_a_rock, la_peregrina, hutton_jadeite,
                 taylor_emeralds, sunrise_ruby, pink_star, apollo_artemis,
                 serpenti_watch, cullinan_brooch, zip_necklace, dragonfly_hairpin,
                 andes_crown, marie_louise, toussaint, evenstar):
        draw().image.save(DEST / (draw.__name__ + ".png"))
