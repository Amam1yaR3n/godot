"""Native directional cloud art. Ray-cast the puffs and ink the visible wind curls."""
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
W, H = 236, 268
DENSITY = 2
SEAT_HEIGHT = 22
GOLD = np.array([(168,105,50), (197,132,57), (225,159,66), (240,183,83),
                 (249,204,106), (255,220,137), (255,231,163)], dtype=np.uint8)
# Centers and radii are in map units. +Y is the rounded nose.
PUFFS = [
    ((0,0,15.3),(16.5,21.5,8.6)),
    ((0,12.5,15),(13.6,13.2,8.8)),
    ((-11.7,6.4,14.6),(9.8,12.4,8.2)),
    ((11.7,6.6,14.6),(9.6,11.6,8.4)),
    ((-12,-6.8,14.3),(7.4,9.9,6.7)),
    ((12,-7.5,14.3),(7.5,9.8,6.8)),
    ((-6,-13.1,15.7),(7.9,10.3,6.6)),
    ((4.8,-14.2,16),(9,9.1,6.1)),
    ((-5,13.0,12.2),(7.4,8.4,5.8)),
]


def puffs():
    shapes = list(PUFFS)
    # An unbroken tapered streamer sweeps back from the saddle and curls over.
    for t in np.linspace(0,1,38):
        y = -14 - 31*t + 12*t**3
        z = 14.8 + 14*t**2 + 2.8*sin(t*pi*2)
        x = 2 + 3.6*sin(t*1.55*pi)
        r = 6.3*(1-t)**.74+.34
        shapes.append(((x,y,z),(r*.83,r*1.22,r*.83)))
    return shapes


def spiral(u,v,radius):
    # A broad outer hook tightens into a short center stroke.
    nearest = np.full(u.shape,np.inf)
    prev = None
    for a in np.linspace(-.30*pi,1.92*pi,56):
        r = radius*(1-.92*(a+.30*pi)/(2.22*pi))
        end = np.array([r*cos(a),r*sin(a)*.82])
        if prev is not None:
            dx,dy=end-prev
            t=np.clip(((u-prev[0])*dx+(v-prev[1])*dy)/(dx*dx+dy*dy),0,1)
            nearest=np.minimum(nearest,(u-prev[0]-dx*t)**2+(v-prev[1]-dy*t)**2)
        prev=end
    return nearest


def paint(heading, speed):
    yy,xx=np.indices((H,W))
    sx,sy=(xx-W//2)/DENSITY,(yy-H//2)/DENSITY
    a=(heading-2)*pi/4
    c,s=cos(a),sin(a)
    # At fixed screen coordinates, solve each ellipsoid along the camera ray.
    ray=np.array([.8*s,.8*c,.6])
    origin=np.stack([c*sx+s*.6*sy,-s*sx+c*.6*sy,-.8*sy])
    depth=np.full((H,W),-1e6)
    color=np.zeros((H,W,4),dtype=np.uint8)
    owner=np.full((H,W),-1,int)
    shade=Image.new("RGBA",(W,H))
    pen=ImageDraw.Draw(shade)
    for idx,(center,radii) in enumerate(puffs()):
        cx,cy,cz=center
        # Stretch along the cloud's forward axis before projecting any heading.
        scale=np.array([1-.11*speed,1+.20*speed,1-.05*speed])
        center=np.array([cx*scale[0],cy*scale[1],SEAT_HEIGHT+(cz-SEAT_HEIGHT)*scale[2]])
        radii=np.array(radii)*scale
        cx,cy,cz=center
        rx,ry,rz=radii
        local=(origin-np.array(center)[:,None,None])/np.array(radii)[:,None,None]
        vr=ray/np.array(radii)
        b=np.einsum('i,ijk->jk',vr,local)
        disc=b*b-np.dot(vr,vr)*((local*local).sum(axis=0)-1)
        t=(-b+np.sqrt(np.maximum(0,disc)))/np.dot(vr,vr)
        visible=(disc>=0)&(t>depth)
        if visible.any():
            p=origin[:,visible]+ray[:,None]*t[visible]
            n=(p-np.array(center)[:,None])/np.square(radii)[:,None]
            n/=np.linalg.norm(n,axis=0)
            screen_x=c*n[0]-s*n[1]
            ground_y=s*n[0]+c*n[1]
            light=-.47*screen_x-.28*ground_y+.84*n[2]
            colors=GOLD[np.digitize(light,[-.54,-.20,.08,.40,.70,.95])]
            sides={1:(0,1,6.5),2:(-.9,.42,6.1),3:(.9,.42,6.1),
                   4:(-.9,-.38,4.0),5:(.9,-.38,4.0)}
            if idx in sides:
                nx,ny,r=sides[idx]
                facing=.82*(n[0]*nx+n[1]*ny)+.57*n[2]
                u=(p[0]-cx)*ny-(p[1]-cy)*nx
                v=.82*(p[2]-cz)-.55*((p[0]-cx)*nx+(p[1]-cy)*ny)+1.5
                dist=spiral(u,v,r)
                colors[(facing>.56)&(dist<.63**2)]=(188,126,56)
                colors[(facing>.56)&(dist<.40**2)]=(178,116,50)
            color[visible,:3]=colors
            color[visible,3]=255
            depth[visible]=t[visible]
            owner[visible]=min(idx,len(PUFFS))
        # Cast each ellipsoid onto the ground plane in the shared sun direction.
        points=[]
        for theta in np.linspace(0,2*pi,40,endpoint=False):
            lx,ly=rx*cos(theta),ry*sin(theta)
            x=c*(cx+lx)-s*(cy+ly)+cz*.098
            y=.6*(s*(cx+lx)+c*(cy+ly))+cz*.054
            points.append((round(W/2+2*x),round(H/2+2*y)))
        pen.polygon(points,fill=(71,59,66,54))
    im=Image.fromarray(color)
    alpha=im.getchannel("A")
    inside=np.asarray(alpha.filter(ImageFilter.MinFilter(3)))>0
    # Distant puffs meet through a softer single-pixel seam on their lower edge.
    below=np.roll(owner,-1,axis=0)
    seam=(owner>=0)&(below!=owner)&(below>=0)&inside
    color[seam,:3]=np.maximum(color[seam,:3].astype(int)-[14,17,9],0)
    color[(color[:,:,3]>0)&~inside,:3]=(137,94,52)
    # Foreground cloud lobes can cover the rider's hem at the standing point.
    # Front half-space starts at the vertical plane through the rider's feet.
    ground_y=.6*sy+.8*depth
    cover=color.copy()
    cover[(ground_y<=0)|(np.abs(sx)>16)|(sy<-.8*SEAT_HEIGHT-4),3]=0
    return Image.fromarray(color),shade,Image.fromarray(cover)


if __name__=="__main__":
    # Keep the same native pixel pitch but omit the empty margins of the working canvas.
    crops=[(30,38,206,158),(32,82,212,190),(84,94,152,158)]
    sheets=[Image.new("RGBA",(5*(r-l),8*(b-t))) for l,t,r,b in crops]
    for heading in range(8):
        for stage in range(5):
            for target,frame,crop in zip(sheets,paint(heading,stage/4),crops):
                w,h=crop[2]-crop[0],crop[3]-crop[1]
                left,top,right,bottom=frame.getbbox()
                assert crop[0]<=left and crop[1]<=top and right<=crop[2] and bottom<=crop[3]
                target.paste(frame.crop(crop),(stage*w,heading*h))
    for sheet,name in zip(sheets,["cloud","shadow","foreground"]):
        sheet.save(HERE/(name+".png"))
