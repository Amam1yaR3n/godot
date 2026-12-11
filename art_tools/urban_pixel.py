"""Faceted walls and glazing in the commercial buildings' fixed island projection."""
from math import hypot
from commercial_pixel import FRAME, INK, TRIM


def visible_walls(b, plan):
    for a, c in zip(plan, plan[1:] + plan[:1]):
        if b.project(*a)[0] > b.project(*c)[0]:
            yield a, c


def slab(b, plan, low, high, top, wall, edge=INK):
    for a, c in visible_walls(b, plan):
        b.face([(*a,low),(*c,low),(*c,high),(*a,high)], wall, edge)
    b.face([(*p,high) for p in plan], top, edge)


def curtain(b, plan, low, high, pitch=26):
    for a,c in visible_walls(b,plan):
        dx,dy=c[0]-a[0],c[1]-a[1]
        bays=max(1,round(hypot(dx,dy)/pitch))
        def at(u,z):
            return (a[0]+dx*u,a[1]+dy*u,z)
        for i in range(bays):
            u,v=i/bays,(i+1)/bays
            color=("#668783","#789a90","#738f89","#81a095")[(i+int(low)//20)%4]
            b.face([at(u,low),at(v,low),at(v,high),at(u,high)],color,FRAME)
            b.face([at(u+.12/bays,low+4),at(u+.36/bays,low+9),
                    at(u+.36/bays,low+15),at(u+.12/bays,low+10)],"#96b1a2")
            b.line([at(u,high-6),at(v,high-6)],"#587970")
            if i%3==1:
                b.line([at(u+.19/bays,high-10),at(u+.70/bays,high-10)],"#cfccaa",2)


def shrub(b, x,y,z, radius=7):
    cx,cy=b.project(x,y,z)
    r=radius
    pts=[(-r,0),(-r,-r//3),(-r+2,-r//2),(-r//2,-r//2),
         (-r//3,-r),(1,-r-1),(3,-r+2),(r-2,-r+2),(r,-r//2),(r,0),(r-3,2),(-r+2,2)]
    b.pen.polygon([(cx+a,cy+h) for a,h in pts],"#73895b","#50664e")
    b.pen.rectangle((cx-r//2,cy-r+2,cx-1,cy-r+4),"#a1ad74")
    b.pen.line((cx+1,cy-4,cx+r-2,cy-4),"#899e67")


def lettering(f, x, height, word, ink, scale=1):
    """Three-by-five native sign lettering with one pixel between capitals."""
    left, top = f.point(x, height)
    pixel_lettering(f.pen, left, top, word, ink, scale)


def pixel_lettering(pen, left, top, word, ink, scale=1):
    rows = {
        'A':(2,5,7,5,5),'B':(6,5,6,5,6),'C':(3,4,4,4,3),'D':(6,5,5,5,6),
        'E':(7,4,6,4,7),'F':(7,4,6,4,4),'G':(3,4,5,5,3),'H':(5,5,7,5,5),
        'I':(7,2,2,2,7),'K':(5,5,6,5,5),'L':(4,4,4,4,7),'M':(5,7,7,5,5),
        'N':(5,7,7,7,5),'O':(2,5,5,5,2),'P':(6,5,6,4,4),'Q':(2,5,5,3,1),'R':(6,5,6,5,5),
        'S':(3,4,2,1,6),'T':(7,2,2,2,2),'U':(5,5,5,5,7),'V':(5,5,5,5,2),
        'W':(5,5,7,7,5),'Y':(5,5,2,2,2),' ':(0,0,0,0,0),'&':(2,5,2,5,3),
    }
    for i,ch in enumerate(word):
        for j,bits in enumerate(rows[ch]):
            for k in range(3):
                if bits & (4>>k):
                    px,py=left+(4*i+k)*scale,top+j*scale
                    pen.rectangle((px,py,px+scale-1,py+scale-1),ink)


def roof_shell(b, rect, base, profile, palette, along_x=False, seam_step=0, fascia_only=False):
    """Extrude an eave-to-eave height profile, drawing only camera-facing panels.

    Profile positions run from 0 to 1. Heights are offsets above the wall plate.
    Each colour in the palette belongs to its corresponding roof panel.
    """
    left, north, right, south = rect
    if along_x:
        start, end, far, near = north, south, -right, -left
    else:
        start, end, far, near = left, right, north, south

    def point(u, v, z):
        return (-v, u, z) if along_x else (u, v, z)

    def visible(face):
        pts = [b.project(*p) for p in face]
        return sum(a[0]*c[1] - c[0]*a[1] for a,c in zip(pts,pts[1:]+pts[:1])) > 0

    ridge = [(round(start+(end-start)*t), base+z) for t,z in profile]
    for v, reverse in ((far, True),(near, False)):
        face = [point(u,v,z) for u,z in ridge] + [point(end,v,base-2),point(start,v,base-2)]
        if fascia_only:
            face = [point(u,v,z) for u,z in ridge] + [point(u,v,z-4) for u,z in reversed(ridge)]
        if reverse:
            face.reverse()
        if visible(face):
            b.face(face, palette[0], INK)

    for ((a,h),(c,k)),tone in zip(zip(ridge,ridge[1:]),palette):
        face = [point(a,far,h),point(c,far,k),point(c,near,k),point(a,near,h)]
        if not visible(face):
            continue
        b.face(face,tone,INK)
        if seam_step:
            for v in range(far+seam_step,near,seam_step):
                b.line([point(a,v,h),point(c,v,k)],TRIM)
