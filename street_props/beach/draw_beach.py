"""Draw native map pixels for the 07 beach access, using the town's projection."""
import sys
from math import cos, hypot, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "traffic"))
from draw_traffic import BRASS, HEADINGS, STEEL, Model, cross, ink_silhouette, panel, render, turn

WOOD = ("#9c7c66", "#b99a7d", "#d6b998")
BLEACHED = ("#ad9883", "#d1bda2", "#e2d0b4")
END_GRAIN = ("#a7896d", "#cfad89", "#e6c49d")
SEAFOAM = ("#609086", "#8cb5a3", "#aeccaf")
CANVAS = ("#c3ab90", "#ead8b5", "#f5e6c9")
CORAL = ("#af645b", "#d87e6e", "#e99881")
CORD = ("#978267", "#cab593", "#dfcca9")
OCHRE = ("#bd934e", "#deb464", "#ebc980")


BEACH_INKS = {
    "#715747": WOOD + BLEACHED + END_GRAIN,
    "#796347": CORD + OCHRE + BRASS,
    "#4e675d": SEAFOAM,
    "#8b5048": CORAL,
    "#796a58": CANVAS,
    "#59625e": STEEL,
}
# Bare feet, timber, canvas and cast concrete meet the sand at different edges.
BASE_INK = {"entry": "#68594d", "rope": "#756046", "umbrella": "#655346",
            "lounger": "#56605b", "rinse": "#746656", "flag": "#755c48"}


def unit(v):
    length = hypot(*v)
    return tuple(k / length for k in v)


def tube(m, a, b, radius, material, end_radius=None, sides=8):
    axis = unit(tuple(v-u for u,v in zip(a,b)))
    side = unit(cross(axis,(0,1,0) if abs(axis[2])>.8 else (0,0,1)))
    up = cross(axis,side)
    def ring(center,r):
        return [tuple(center[j]+r*(side[j]*cos(i*2*pi/sides)+up[j]*sin(i*2*pi/sides))
                      for j in range(3)) for i in range(sides)]
    m.solid(ring(a,radius),ring(b,radius if end_radius is None else end_radius),material)


def chain(m,points,radius,material):
    for a,b in zip(points,points[1:]):
        tube(m,a,b,radius,material)


def bevel_box(m,x,y,bottom,w,d,height,bevel,material):
    # The bevel leaves a highlight where the upper end grain meets the sides.
    def ring(z,inset):
        return [(x+sx*(w/2-inset),y+sy*(d/2-inset),z)
                for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    m.solid(ring(bottom,0),ring(bottom+height-bevel,0),material)
    m.solid(ring(bottom+height-bevel,0),ring(bottom+height,bevel),material)


def marker():
    m=Model()
    bevel_box(m,0,0,0,15,10,43,2.5,BLEACHED)
    for h,x,l in [(4,-4,8),(13,2,5),(29,-5,4)]:
        panel(m,[(x,h),(x+.8,h+1),(x+1,h+l)],5.1,"#baa38a")
    m.box(-7.6,-5.1,19,15.2,10.2,3,SEAFOAM)
    bevel_box(m,0,5.8,23.5,15,2.4,12,1,("#547a70","#72998b","#a8bfa6"))
    for x in [-6.3,6.3]:
        m.letters.append(((x,7.15,29.5),(0,1,0),"#d2c8a8"))
    for start,bits in [(-4,("111","101","101","101","111")),
                       (1,("111","001","010","010","010"))]:
        for row,line in enumerate(bits):
            for col,on in enumerate(line):
                if on=="1":
                    m.letters.append(((start+col,7.3,32-row*1.25),(0,1,0),"#fff0cf"))
    return m


def fence(spans):
    m=Model()
    for i in range(spans+1):
        x=i*32
        m.cylinder((x,0,0),3.5,3.5,20.4,"z",WOOD)
        m.cylinder((x,0,20.4),3.5,3.1,1,"z",END_GRAIN)
        m.cylinder((x-.35,.15,21.41),1.6,1.6,.12,"z","#b99a7a")
    for i in range(spans):
        start=i*32
        points=[(start+j*4,0,15.7-4.6*sin(pi*j/8)) for j in range(9)]
        chain(m,points,1.35,CORD)
        for j in (2,5):
            x,y,z=points[j]
            tube(m,(x-.7,.8,z+.75),(x+.5,1,z-.25),.42,"#ad9474")
    m.cylinder((0,0,14),3.9,3.9,2.4,"z",CORD)
    tube(m,(-2,2.8,16),(-.3,3.7,12),1.5,CORD)
    tube(m,(-.4,3.7,12),(-1.6,3.7,9.2),.85,CORD)
    return m


def draw_oats():
    """Build folded leaf blades and nodding oat heads as native pixel clusters."""
    w,h=58,60
    ox,oy=27,39
    plants=Image.new("RGBA",(4*w,h))
    shadows=Image.new("RGBA",plants.size)
    leaves=[(-2,-2,-17,-4,11,4),(-4,0,-12,-8,16,9),(2,-2,6,-13,17,9),
            (4,-2,15,-8,13,6),(4,0,19,2,12,4),(1,2,12,11,11,4),
            (1,3,1,14,9,2),(-3,2,-13,8,10,3),(-4,1,-18,2,9,2),
            (0,2,-5,7,14,6),(3,2,8,6,15,8)]
    stems=[((-3,0,0),(-6,2,21),(-9,2,25),(-18,4,22)),
           ((1,-1,0),(2,-3,19),(4,-4,27),(11,-6,33)),
           ((4,1,0),(7,2,15),(10,2,21),(16,4,24))]
    for col,heading in enumerate(HEADINGS):
        im=Image.new("RGBA",(w,h))
        sh=Image.new("RGBA",(w,h))
        pen,shadow=ImageDraw.Draw(im),ImageDraw.Draw(sh)
        def project(p,ground=False):
            x,y,z=turn(p,heading)
            return (round(ox+x+(.098*z if ground else 0)),
                    round(oy+.6*y+(.054*z if ground else -.8*z)))
        for stem in stems:
            pts=[project(p) for p in stem]
            pen.line(pts,fill="#948b62")
            shadow.line([project(p,True) for p in stem],fill=(67,61,73,69))
            a,b=pts[-2:]
            for i in range(4):
                t=(i+.18)/4
                x,y=round(a[0]+(b[0]-a[0])*t),round(a[1]+(b[1]-a[1])*t)
                dx=2 if b[0]>=a[0] else -2
                pen.polygon([(x-dx,y+1),(x,y-2),(x+dx,y-3),(x+dx,y-1),(x,y+1)],
                            fill="#cfac6d")
                pen.point((x,y-1),fill="#ebd194")
                pen.point((x,y+1),fill="#a59163")
        # Draw distant leaves first, retaining one dark edge on the near fold.
        for index in sorted(range(len(leaves)),key=lambda i:turn((*leaves[i][2:4],0),heading)[1]):
            bx,by,ex,ey,rise,tip=leaves[index]
            world=[(bx,by,0),(bx+(ex-bx)*.24,by+(ey-by)*.24,rise*.67),
                   (bx+(ex-bx)*.52,by+(ey-by)*.52,rise),
                   (bx+(ex-bx)*.79,by+(ey-by)*.79,rise-.9),(ex,ey,tip)]
            path=[project(p) for p in world]
            left,right=[],[]
            for i,(x,y) in enumerate(path):
                first=path[max(0,i-1)]
                last=path[min(len(path)-1,i+1)]
                dx,dy=last[0]-first[0],last[1]-first[1]
                length=max(1,hypot(dx,dy))
                width=(.9,2.35,1.9,1.25,0)[i]
                nx,ny=-dy/length*width,dx/length*width
                left.append((round(x+nx),round(y+ny)))
                right.append((round(x-nx),round(y-ny)))
            ink,base,light=[("#68765d","#88976e","#a6b482"),("#5e7666","#829782","#a0b393"),
                            ("#72815e","#94a276","#b3bd88")][index%3]
            pen.polygon(left+right[::-1],fill=base)
            pen.polygon(left+path[::-1],fill=light)
            pen.line(right[1:],fill=ink)
            shadow.line([project(p,True) for p in world],fill=(67,61,73,69),width=2)
        ink_silhouette(im, "#536b54", {"#826b46": ("#948b62", "#cfac6d", "#ebd194", "#a59163")})
        plants.paste(im,(col*w,0))
        shadows.paste(sh,(col*w,0))
    plants.save(ROOT/"grass.png")
    shadows.save(ROOT/"grass_shadow.png")


def draw_parasols():
    """Paint each gores' light and hem at 1x; both palettes share one silhouette."""
    w,h=86,100
    anchor=(39,70)
    pole=Model()
    pole.cylinder((0,0,0),1.6,1.3,57,"z",WOOD)
    shadow=sheet("umbrella",[pole],(w,h),anchor)
    canopies=Image.new("RGBA",(w*4,h*2))
    for column,heading in enumerate(HEADINGS):
        def project(p,ground=False):
            x,y,z=turn(p,heading)
            return (round(anchor[0]+x+(.098*z if ground else 0)),
                    round(anchor[1]+.6*y+(.054*z if ground else -.8*z)))
        def vertex(radius,angle,z):
            return (radius*cos(angle)+1.6*z/68,radius*sin(angle),z)
        apex=project((1.6,0,70))
        def depth(sector):
            return turn(vertex(30,pi/2+sector*pi/4,56),heading)[1]
        for row,colored in enumerate([CORAL,SEAFOAM]):
            im=Image.new("RGBA",(w,h))
            pen=ImageDraw.Draw(im)
            for i in sorted(range(8),key=depth):
                center=pi/2+i*pi/4
                angles=[center+k*pi/8 for k in (-1,-.5,0,.5,1)]
                shoulder=[project(vertex(18,a,64)) for a in angles]
                outer3=[vertex(r,a,56) for r,a in zip((30,31.8,32.5,31.8,30),angles)]
                outer=[project(p) for p in outer3]
                hem=[project(vertex(r,a,z)) for r,a,z in
                     zip((30,31.8,32.5,31.8,30),angles,(55,52.2,51.5,52.2,55))]
                mat=colored if i%2==0 else CANVAS
                nx,ny,_=turn((cos(center),sin(center),0),heading)
                lit=(-nx*.7-ny*.45)>.08
                pen.polygon(hem+outer[::-1],fill=mat[0])
                pen.polygon(shoulder+outer[::-1],fill=mat[2 if lit else 1])
                pen.polygon([apex]+shoulder,fill=mat[2 if lit or ny<0 else 1])
                if row==0:
                    footprint=[project((1.6,0,70),True)]+[project(p,True) for p in outer3]
                    ImageDraw.Draw(shadow).polygon([(x+column*w,y) for x,y in footprint],
                                                    fill=(67,61,73,69))
                if i==0:
                    patch=[project(vertex(r,a,z)) for r,a,z in
                           [(24,1.35,60.5),(24,1.54,60.5),(28,1.54,58),(28,1.35,58)]]
                    pen.polygon(patch, fill="#a9c7b0" if row else "#ecab91")
            x,y=apex
            pen.ellipse((x-2,y-2,x+2,y+1),fill="#b39466",outline="#a18561")
            pen.line((x-1,y-1,x,y-1),fill="#e8c990")
            ink_silhouette(im, "#736047", BEACH_INKS)
            canopies.paste(im,(column*w,row*h))
    canopies.save(ROOT/"umbrella_canopy.png")
    shadow.save(ROOT/"umbrella_shadow.png")


def lounger():
    m=Model()
    frame=("#777c77","#a3aaa2","#d6d5c6")
    for side in [-1,1]:
        x=side*10.8
        # Side rail and adjustable backrest meet at the upper reclining hinge.
        chain(m,[(x,-17,32),(x,-5.4,12.4),(x,17,13)],1.15,frame)
        m.cylinder((x-1.35,-5.4,12.4),2,2,2.7,"x",STEEL)
        # Separate scissor tubes cross below the sling. The feet flare out.
        front=(x+side*.6,14,.9)
        rear=(x+side*.6,-13,.9)
        tube(m,rear,(x,12,12.7),1.05,frame)
        tube(m,front,(x,-11.8,12.8),1.05,frame)
        m.cylinder((x-1.4,.5,7),1.5,1.5,2.8,"x",STEEL)
        for xx,yy,zz in [front,rear]:
            m.cylinder((xx,yy,.2),1.45,1.3,2.3,"z",("#5c655f","#747e72","#8f9786"))
    for y,z in [(-17,32),(17,13),(-12.5,2.3),(13.5,2.3)]:
        m.cylinder((-10.8,y,z),1.1,1.1,21.6,"x",frame)
    # The slack at the hinge and seat front separates the seat from the backrest.
    cloth=[(-16.7,31.5),(-13.2,24.3),(-6.1,12.6),(-2.5,11.2),(13,12.3),(17,13.5)]
    for section,segments in enumerate((cloth[:3],cloth[2:])):
        m.part("#7b8876" if section==0 else "#788374")
        for i in range(7):
            l=-9.5+19*i/7
            r=l+19/7
            mat=CANVAS if i%2 else SEAFOAM
            for (y,z),(yy,zz) in zip(segments,segments[1:]):
                m.face([(l,y,z),(r,y,z),(r,yy,zz),(l,yy,zz)],mat)
    # The front cushion and reverse brace stay on opposite faces of the sling.
    m.part("#968773")
    m.cylinder((-8.7,-13.4,29.4),2.6,2.6,17.4,"x",CANVAS)
    for x in (-6.5,5.7):
        m.cylinder((x,-13.4,29.4),2.72,2.72,.8,"x",("#aa9984","#c4b397","#e3d2b4"))
    m.part()
    for x in (-9.1,9.1):
        tube(m,(x,-14.9,28.6),(x,-7,14.5),.44,"#b8cab0")
    m.cylinder((-10.6,-14.8,25.8),1,1,21.2,"x",frame)
    return m


def rinse():
    m=Model()
    stone=("#b7a28d","#d4c4aa","#e6d7bd")
    bevel_box(m,0,4.3,0,19,25,2.6,.8,stone)
    for x in [-5.7,-1.9,1.9,5.7]:
        m.box(x-.55,9.5,2.65,1.1,4.6,.12,"#8f8475")
    m.part("#56796d")
    bevel_box(m,0,-1,2.6,13,12,28,1.1,SEAFOAM)
    m.part("#958977")
    bevel_box(m,0,-1,29.5,13.3,12.3,5.5,1.2,CANVAS)
    m.part()
    m.cylinder((0,-1,35),1.45,1.45,2,"z",BRASS)
    for a,b in [((-3.8,-1,37),(3.8,-1,37)),((0,-4.8,37),(0,2.8,37))]:
        tube(m,a,b,1.12,CORAL)
    m.cylinder((0,-1,37),1,1,.8,"z",BRASS)
    m.part("#93744c")
    m.cylinder((0,5.2,21),3,2.5,1.6,"y",BRASS)
    chain(m,[(0,6.5,21),(0,10,21),(0,11.8,19),(0,11.8,16.2)],1.7,BRASS)
    m.cylinder((0,11.8,15.8),2,2,1.1,"z",BRASS)
    return m


def rescue_flag(phase=0.0):
    m=Model()
    m.cylinder((0,0,0),1.3,1.15,56,"z",WOOD)
    m.cylinder((0,0,56),1.9,1.3,2.5,"z",CANVAS)
    folds=[(1.2,0,53),(5,2.7,54),(10,3.6,54.6),(15,.8,52.5),
           (19,-2.5,51),(24,-3.2,51.4),(28,-.8,53)]
    # The two hoist ties stay put while a wave travels to the free hem.
    folds = [(x + (x/28)*1.6*sin(phase), y + (x/28)*3.8*sin(phase-x*.22),
              z + (x/28)*2.8*sin(phase-x*.19)) for x,y,z in folds]
    for j,mat in enumerate([CORAL,OCHRE]):
        for i,(a,b) in enumerate(zip(folds,folds[1:])):
            x,y,z=a
            u,v,h=b
            m.face([(x,y,z-7*j),(u,v,h-7*j),(u,v,h-7*(j+1)),(x,y,z-7*(j+1))],
                   mat[[1,2,1,0,0,1][i]])
    for z in (39,53):
        m.cylinder((0,0,z-.4),1.65,1.65,1.4,"z",CANVAS)
        tube(m,(1,0,z),(2,1.2,z-1.2),.55,CANVAS)
    return m


def sheet(stem,models,size,anchor):
    """One row per configuration, one column per cardinal heading."""
    w,h=size
    art=Image.new("RGBA",(w*4,h*len(models)))
    shadow=Image.new("RGBA",art.size)
    for row,model in enumerate(models):
        for col,heading in enumerate(HEADINGS):
            fg,shade,_=render(model,heading,size,anchor,ink=BASE_INK[stem],materials=BEACH_INKS)
            art.paste(fg,(col*w,row*h))
            shadow.paste(shade,(col*w,row*h))
    art.save(ROOT/(stem+".png"))
    return shadow


if __name__=="__main__":
    for stem,models,size,anchor in [
        ("entry",[marker()],(40,56),(18,42)),("rope",[fence(1),fence(2)],(152,125),(74,63)),
        ("lounger",[lounger()],(64,64),(30,42)),
        ("rinse",[rinse()],(48,54),(22,37)),("flag",[rescue_flag(i*pi/4) for i in range(8)],(76,100),(36,68))]:
        sheet(stem,models,size,anchor).save(ROOT/(stem+"_shadow.png"))
    draw_oats()
    draw_parasols()
