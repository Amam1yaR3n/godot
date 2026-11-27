from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from commercial_pixel import draw_views, Facade, CREAM, LIGHT, SAND, INK, FRAME, GOLD, TRIM
from urban_pixel import slab, shrub
from shell_form import SHELLS, panels, point

GLASS=("#567b7b","#618684","#537777","#638784")
IVORY=("#f4e5cd","#eddec7","#e7d5be","#dfcdb6","#d5c1ac")


def outline(shell):
    pairs=[(-.94+i*.094,.06) for i in range(21)]
    pairs += [(.94,.06+i*.088) for i in range(1,11)]
    pairs += [(.94-i*.094,.94) for i in range(1,21)]
    pairs += [(-.94,.94-i*.088) for i in range(1,10)]
    return [point(shell,u,v) for u,v in pairs]


def volume(b,shell,lobby):
    wall=outline(shell)
    plan=[(x,y) for x,y,z in wall]
    bounds=(min(x for x,y in plan),min(y for x,y in plan),
            max(x for x,y in plan),max(y for x,y in plan))
    b.layer("Foyer" if lobby else "Auditorium",bounds)
    b.solid_plans.append(("Foyer" if lobby else "Stage",plan))
    for i,(a,c) in enumerate(zip(wall,wall[1:]+wall[:1])):
        if b.project(*a)[0]<=b.project(*c)[0]:
            continue
        x,y,h=a
        xx,yy,k=c
        color=GLASS[(i//2)%4] if lobby else ("#baafa0","#b7aa9b")[(i//3)%2]
        b.face([(x,y,0),(xx,yy,0),c,a],color,FRAME if lobby else TRIM)
        if lobby:
            b.line([(x,y,57),(xx,yy,57)],"#95b1a6",2)
            b.line([(x,y,h-8),(xx,yy,k-8)],"#456966",3)
            if i%3==1:
                b.line([(x+(xx-x)*.2,y+(yy-y)*.2,24),
                        (x+(xx-x)*.8,y+(yy-y)*.8,38)],"#93ada3",2)
    f=Facade(b,bounds)
    if lobby and b.view=="Front":
        for x in (f.width//2-24,f.width//2):f.door(x,24,h=50)
        for x in (f.width//2-81,f.width//2+71):
            f.rect(x,27,x+14,70,"#9a997b",FRAME)
            f.poly([(x+2,60),(x+6,55),(x+12,61),(x+10,52),(x+6,49)],CREAM)
    elif not lobby and b.view=="Back":
        f.shutter(30,99,67)
        f.door(117,22,h=48,glass=False)
        for x in range(164,f.width-34,51):
            f.rect(x,33,x+32,61,SAND,TRIM)
            for z in range(37,60,5):f.line(x+4,z,x+28,z,INK)
    # Convex shell panels are opaque. Cull the far-facing strips where the
    # curve folds out of sight, keeping a narrow fascia along the eave.
    outer=[point(shell,-1+i*.1,0) for i in range(21)]
    outer += [point(shell,1,i/6) for i in range(1,7)]
    outer += [point(shell,1-i*.1,1) for i in range(1,21)]
    outer += [point(shell,-1,1-i/6) for i in range(1,6)]
    for a,c in zip(outer,outer[1:]+outer[:1]):
        if b.project(*a)[0]>b.project(*c)[0]:
            b.face([a,c,(c[0],c[1],c[2]-5),(a[0],a[1],a[2]-5)],"#bfae99",TRIM)
    for i,j,face in panels(shell):
        screen=[b.project(*p) for p in face]
        if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(screen,screen[1:]+screen[:1]))<=0:
            continue
        tint=min(4,(i//6)+(1 if j>=4 else 0))
        b.face(face,IVORY[tint])
        if i%4==0:b.line([face[0],face[3]],"#d3c1aa")


def draw(b):
    b.ground((-226,-161,225,105))
    b.shadow((-215,-150,137,-18),(-172,-45,219,67))
    b.layer("FanSteps",(-161,62,187,139),-1)
    for i in range(6):
        w=171-4*i
        end=140-i*11
        plan=[(22-w,53),(22+w,53),(22+w,end-23),(22+w*.62,end-7),
              (22+w*.30,end),(22-w*.30,end),(22-w*.62,end-7),(22-w,end-23)]
        slab(b,plan,i,i+1.8,LIGHT if i%2 else CREAM,SAND,TRIM)
    volume(b,SHELLS[0],False)
    volume(b,SHELLS[1],True)
    for x in (-177,203):
        r=(x-13,74,x+13,91)
        b.layer("Banner"+str(x+180),r,solid=True)
        b.box(r,0,13,CREAM,SAND)
        for dx in (-7,1,8):shrub(b,x+dx,84,16,5)
        b.line([(x,77,13),(x,77,79)],FRAME,2)
        b.line([(x-1,77,77),(x+12,77,77)],GOLD,2)
        b.face([(x+2,77,74),(x+11,77,74),(x+11,77,49),
                (x+7,77,52),(x+2,77,49)],"#75949b",FRAME)


if __name__=="__main__":
    draw_views(__file__,"PerformingArts",draw)
