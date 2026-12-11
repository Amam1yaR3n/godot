"""Draw the seven residential props at their native game scale, facing S/N/W/E."""
from math import cos, sin, pi
from pathlib import Path
from random import Random
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "beach"))
from draw_beach import Model, HEADINGS, render, chain, tube, bevel_box, STEEL, BRASS
from draw_traffic import turn, ink_silhouette

WOOD = ("#8c6549", "#b68e65", "#d5af80")
CREAM = ("#ab967d", "#d8c6a5", "#efdfc3")
AQUA = ("#587771", "#799e91", "#9eb8a4")
RED = ("#a25547", "#d07962", "#e99a79")
PINE = ("#3f5748", "#57745f", "#728972")
LID = ("#3d4c40", "#526655", "#647969")
RUBBER = ("#454941", "#55594e", "#676b60")
WEB = ("#a65f50", "#cb7964", "#e19278")
LEAF = ("#486953", "#648358", "#97ab67")
HOSE = ("#486652", "#638363", "#86a075")

INKS = {"#71543e": WOOD, "#766857": CREAM, "#465f58": AQUA,
        "#824d42": RED + WEB, "#374d40": PINE + LID, "#41433d": RUBBER,
        "#59635c": STEEL, "#826844": BRASS, "#3c5946": LEAF,
        "#3c5c49": HOSE}


def mailbox():
    m = Model()
    m.box(-2.5,-2.5,0,5,5,27,WOOD)
    m.box(-3,-10,23,6,23,3,WOOD)
    tube(m,(0,1,18),(0,9,24),1.4,WOOD)
    contour = [(-7,26),(7,26),(7,32)]
    contour += [(7*cos(i*pi/12),32+7*sin(i*pi/12)) for i in range(1,13)]
    def cap(y, inset=1):
        return [(x*inset,y,26+(z-26)*inset) for x,z in contour]
    m.part("#897962")
    m.solid(cap(-10),cap(12),CREAM)
    m.part("#516a5e")
    m.face(cap(12.25,.91),"#586e63")
    m.face(cap(12.55,.79),AQUA)
    m.part()
    for y in (-8.6,10.8):
        ring=cap(y)
        chain(m,ring[2:],.50,("#94846e","#b8a990","#d5c3a7"))
    m.box(-2,12.4,28,4,1.6,1.3,BRASS)
    m.box(6.9,-1,29,1.8,1.6,13,RED)
    m.box(7.1,-6,38,2,6,4,RED)
    m.box(2.25,-1.4,5,.35,1.3,12,"#ab8059")
    return m


def wheeled_bin(lid_angle=0.0):
    m = Model()
    def ring(w,d,z):
        b=1.6
        return [(x,y,z) for x,y in [(-w+b,-d),(w-b,-d),(w,-d+b),(w,d-b),
                (w-b,d),(-w+b,d),(-w,d-b),(-w,-d+b)]]
    m.solid(ring(8,6.8,2),ring(10.4,9,27),PINE)
    for x in (-9.8,7.1):
        m.cylinder((x,-6.2,3.7),3.7,3.7,2.8,"x",RUBBER)
    for x in (-6.4,6.4):
        tube(m,(x*.85,7.6,5),(x,9.1,24),.62,PINE)
        tube(m,(x,-8,26),(x,-11,32),1.2,LID)
    tube(m,(-6.4,-11,32),(6.4,-11,32),1.2,LID)
    if lid_angle:
        # Inner mouth, inset below the molded rim exposed by the swinging lid.
        m.face(ring(9.2,7.8,27.05),"#34463a")
        m.face(ring(8.4,7.0,27.10),"#293a32")
    lid_start = len(m.faces)
    m.part("#3b5041")
    bevel_box(m,0,0,26,23,20,3.4,1.2,LID)
    for y in (-3,2):
        bevel_box(m,0,y,29.4,13,1.6,.9,.35,LID)
    m.part()
    m.box(-3.5,9.2,27,7,1.8,1.5,PINE)
    if lid_angle:
        # The rear hinge is shared by the lid and its front lifting lip.
        c,s = cos(lid_angle),sin(lid_angle)
        for i in range(lid_start,len(m.faces)):
            points,color = m.faces[i]
            m.faces[i] = ([(x,-9+(y+9)*c-(z-27)*s,27+(y+9)*s+(z-27)*c)
                           for x,y,z in points],color)
    m.face([(-2,9.15,22),(2,9.15,22),(2,9.15,23),(-2,9.15,23)],"#a0ad91")
    return m


def chain_mesh(m,left,right,bottom,top):
    # Intersect diamond wires with the rails before projecting them.
    for slope in (-1,1):
        for intercept in range(-50,74,8):
            ends=[]
            for x in (left,right):
                z=intercept+slope*x
                if bottom<=z<=top: ends.append((x,0,z))
            for z in (bottom,top):
                x=(z-intercept)/slope
                if left<=x<=right: ends.append((x,0,z))
            if len(ends)>=2 and ends[0]!=ends[1]:
                tube(m,ends[0],ends[1],.32,"#78877a",sides=4)


def fence_post(m,x):
    m.cylinder((x,0,0),1.4,1.4,20,"z",STEEL)
    m.cylinder((x,0,19.6),2,1.1,1.6,"z",STEEL)


def fence():
    m = Model()
    span = 48
    chain_mesh(m,0,span,2,17)
    tube(m,(0,0,17.8),(span,0,17.8),1,STEEL)
    for x in (0,span):
        fence_post(m,x)
    return m


def hedge():
    m = Model()
    rng = Random(105)
    # Stepped rings unify the clipped crown, leaving small irregular lobes at its rim.
    contour=[(-21,-8),(-16,-10),(-9,-9),(-2,-10),(5,-9),(12,-10),(19,-9),
             (22,-7),(23,-3),(22,1),(23,5),(20,8),(14,9),(8,8),(1,10),
             (-6,9),(-12,10),(-17,9),(-21,8),(-23,4),(-22,0),(-23,-4)]
    for x in (-15,0,15):
        m.box(x-1.4,-1.5,0,2.8,3,5,WOOD)
    rings=[[(x*.93,y*.92,3) for x,y in contour],
           [(x,y,11) for x,y in contour],
           [(x*.98,y*.98,16.5) for x,y in contour],
           [(x*.88,y*.83,20) for x,y in contour]]
    for i,material in enumerate(("#516e53","#708c57","#92a665")):
        m.solid(rings[i],rings[i+1],material)
    m.face(rings[-1],"#a7b772")
    for i,(x,y) in enumerate(contour):
        nx,ny=contour[(i+1)%len(contour)]
        for z in (7,13):
            u=rng.uniform(.18,.40)
            px,py=x+(nx-x)*u,y+(ny-y)*u
            dx,dy=(nx-x)*.36,(ny-y)*.36
            m.face([(px*1.015,py*1.015,z),(1.015*(px+dx),1.015*(py+dy),z+1.8),
                    (1.015*(px+dx*1.3),1.015*(py+dy*1.3),z+1),(1.015*px,1.015*py,z-1.1)],
                   "#84985f" if z>10 else "#6a8457")
    for i in range(37):
        x,y=rng.uniform(-20,20),rng.uniform(-7,7)
        z=20.1
        m.face([(x-1,y,z),(x,y-1.4,z),(x+2.3,y-1,z),(x+.8,y+1.5,z)],
               rng.choice(("#99ab66","#b8c17b","#8fa467")))
    # Small overhanging sprays break the transition between clipped sides and top.
    for i,(x,y) in enumerate(contour):
        if i%3==0: continue
        a,b=contour[(i+1)%len(contour)]
        m.face([(x,y,17),((x+a)/2*1.025,(y+b)/2*1.025,14),(a,b,18)],
               "#839a60" if i%2 else "#8fa566")
    return m


def garden_chair():
    m=Model()
    for x in (-9.8,9.8):
        chain(m,[(x,8.5,1),(x,-5,14),(x,-9.5,31.5)],1.15,STEEL)
        chain(m,[(x,-9,1),(x,6.7,13),(x,7.3,19),(x,-6.6,19)],1,STEEL)
        for y in (-9,8.5):
            m.cylinder((x,y,0),1.5,1.3,2,"z",RUBBER)
        bevel_box(m,x,0,19,3.3,14.5,1.8,.45,WEB)
        tube(m,(x,-5.6,12.5),(x,8,12.5),.95,STEEL)
    for y,z in [(-9.5,31.5),(-5.6,12.5),(8,12.5)]:
        tube(m,(-9.8,y,z),(9.8,y,z),1,STEEL)
    # Webbing is woven onto two separate planes; strips leave real air gaps.
    for back in (False,True):
        m.part("#866e5b" if back else "#88705c")
        def p(x,t,above=0):
            if back:return (x,-5.6-3.9*t+above,13+17.8*t)
            return (x,-5.6+13.6*t,12.8+above)
        for i,x in enumerate((-7.1,-2.4,2.4,7.1)):
            m.face([p(x-1.7,0),p(x+1.7,0),p(x+1.7,1),p(x-1.7,1)], "#cc7962" if i%2==0 else "#e2d1ac")
        for i,t in enumerate((.12,.43,.74)):
            m.face([p(-9,t,.22),p(9,t,.22),p(9,t+.15,.22),p(-9,t+.15,.22)],"#efdfbb" if i%2==0 else "#ad6857")
            for j,x in enumerate((-7.1,-2.4,2.4,7.1)):
                if (i+j)%2==0:
                    m.face([p(x-1.7,t,.44),p(x+1.7,t,.44),p(x+1.7,t+.15,.44),p(x-1.7,t+.15,.44)],"#d8866e" if j%2==0 else "#e7d6b5")
    return m


def hose_path():
    points=[]
    for i in range(109):
        t=i/108
        angle=pi/2+2*pi*2.75*t
        radius=4.4+9.6*t
        points.append((1.24*radius*cos(angle),radius*sin(angle),1.4+.5*sin(angle*1.4)**2))
    return points


def coiled_hose():
    m=Model()
    points=hose_path()
    chain(m,points,1.25,HOSE)
    x,y,z=points[-1]
    chain(m,[(x,y,z),(x+2,y+4,z),(x+6,y+5,z),(x+10,y+3,z)],1.3,HOSE)
    a=(x+8,y+4,z); b=(x+13,y+1.5,z)
    tube(m,a,b,1.9,BRASS)
    tube(m,(x+11.4,y+2.3,z),b,2.5,BRASS)
    return m


def hose_pixels(heading,size,anchor):
    # At map scale a tube is only three pixels across. Draw each strand as a
    # continuous stroke so that tessellation cannot turn the curves into speckles.
    art=Image.new("RGBA",size)
    d=ImageDraw.Draw(art)
    points=hose_path()
    x,y,z=points[-1]
    tail=[(x+2,y+4,z),(x+6,y+5,z),(x+10,y+3,z),(x+13,y+1.5,z)]
    def project(point):
        a,b,h=turn(point,heading)
        return (round(anchor[0]+a),round(anchor[1]+.6*b-.8*h))
    line=[project(p) for p in points+tail[:-1]]
    d.line(line,fill="#405f4b",width=3,joint="curve")
    d.line(line,fill="#809a6c",width=1)
    for start in (12,50,87):
        d.line(line[start:start+7],fill="#abc18b",width=1)
    end=[project(p) for p in tail[-2:]]
    d.line(end,fill="#766345",width=5)
    d.line(end,fill="#c29d62",width=3)
    d.point(end[0],fill="#ead099")
    ink_silhouette(art,"#405f4b",{"#766345":("#c29d62","#ead099")})
    return art


def driveway(heading, size, anchor):
    art=Image.new("RGBA",size)
    d=ImageDraw.Draw(art)
    def project(points):
        result=[]
        for x,y in points:
            a,b,_=turn((x,y,0),heading)
            result.append((round(anchor[0]+a),round(anchor[1]+.6*b)))
        return result
    def poly(points,color): d.polygon(project(points),fill=color)
    def line(points,color): d.line(project(points),fill=color,width=1)
    poly([(-33,-144),(33,-144),(33,-34),(45,-5),(45,0),(-45,0),(-45,-5),(-33,-34)],"#d6c8b1")
    poly([(-33,-34),(-33,-4),(-44,-4)],"#c3b7a3")
    poly([(33,-34),(44,-4),(33,-4)],"#cbbfaa")
    for x,y in [(-25,-128),(18,-109),(-10,-76),(27,-49),(-20,-20)]:
        line([(x,y),(x+1,y)],"#cbbda8")
    for x in (-33,33):
        line([(x,-144),(x,-4)],"#b4a893")
    for y in (-94,-34,-4):
        line([(-33,y),(33,y)],"#b4a994")
        line([(-32,y-1.8),(32,y-1.8)],"#e4d9c4")
    for sign in (-1,1):
        line([(33*sign,-34),(45*sign,-5),(45*sign,0)],"#b4a893")
    line([(-45,0),(45,0)],"#afa494")
    return art


# Canvas, ground anchor and collision polygon are intentionally independent.
SPECS = {
    "mailbox": (mailbox,(40,52),(19,42),"#685b4e"),
    "bin": (wheeled_bin,(38,46),(19,35),"#394d40"),
    "fence": (fence,(110,94),(54,51),"#647269"),
    "hedge": (hedge,(60,53),(30,35),"#435f47"),
    "chair": (garden_chair,(38,48),(19,37),"#58645e"),
    "hose": (coiled_hose,(72,56),(35,28),"#415f4d"),
    "apron": (None,(296,184),(148,92),None),
}


def bin_shadow(size, anchor, heading):
    """The cast follows the rounded lid; the darkest contact is at the wheels."""
    shadow = Image.new("RGBA",size)
    pen = ImageDraw.Draw(shadow)
    def ground(x,y,z):
        wx,wy,_ = turn((x,y,z),heading)
        return (round(anchor[0]+wx+z*.13), round(anchor[1]+wy*.6+z*.065))
    corners = [(-8,-10),(8,-10),(11,-7),(11,6),(8,10),(-8,10),(-11,6),(-11,-7)]
    pen.polygon([ground(x,y,29) for x,y in corners], fill=(71,65,64,43))
    foot = [(-7,-6),(7,-6),(8,-4),(8,4),(6,6),(-6,6),(-8,4),(-8,-4)]
    pen.polygon([ground(x,y,0) for x,y in foot], fill=(61,59,55,58))
    for x in (-8,8):
        cx,cy=ground(x,-6,0)
        pen.ellipse((cx-2,cy-1,cx+2,cy+1), fill=(56,54,50,70))
    return shadow


def draw_bin_hinge():
    w,h = 68,60
    sheet = Image.new("RGBA",(4*w,9*h))
    # Match the established closed frame exactly at the moment of impact.
    with Image.open(ROOT/"bin.png") as closed:
        for col in range(4):
            frame = closed.crop((38*col,0,38*col+38,46))
            sheet.paste(frame,(col*w+15,14))
    for step in range(1,9):
        model = wheeled_bin(step*pi/12)
        for col,heading in enumerate(HEADINGS):
            art,_,_ = render(model,heading,(w,h),(34,49),ink="#394d40",materials=INKS)
            sheet.paste(art,(col*w,step*h))
    sheet.save(ROOT/"bin_hinge.png")


if __name__=="__main__":
    for name,(make,size,anchor,ink) in SPECS.items():
        w,h=size
        sheet=Image.new("RGBA",(w*4,h))
        shadows=Image.new("RGBA",sheet.size)
        model=make() if make else None
        for i,heading in enumerate(HEADINGS):
            if model:
                art,shadow,_=render(model,heading,size,anchor,ink=ink,materials=INKS)
                if name=="bin":
                    shadow=bin_shadow(size,anchor,heading)
                shadows.paste(shadow,(i*w,0))
                if name=="hose":
                    art=hose_pixels(heading,size,anchor)
            else:
                art=driveway(heading,size,anchor)
            sheet.paste(art,(i*w,0))
        sheet.save(ROOT/(name+".png"))
        if shadows.getbbox():
            shadows.save(ROOT/(name+"_shadow.png"))
    draw_bin_hinge()
