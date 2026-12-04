"""Bake the woven design onto a curling cloth at two native pixels per map unit."""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mount_art import Model, surfaces, unit

SIZE = (224,170)
ORIGIN = np.array([112,104])
SHADOW_SIZE = (120,76)
SHADOW_ORIGIN = (59,36)
STEPS, BANK = 8,16
WIDTH, LENGTH = 21,32
INK = ['382745','51406e','61477e','82619b','a37eb0','663451','9c415b',
       'c26068','8c573c','c48a4d','e6b762','f7d88c','504575','f3c996']


def weave():
    # Draw one quadrant, including its tiger and curled vines, on a blank loom.
    q=Image.new('P',(49,79),1)
    pen=ImageDraw.Draw(q)
    pen.rectangle((0,0,48,78),fill=9)
    pen.rectangle((1,1,48,78),fill=10)
    pen.rectangle((2,2,48,78),fill=12)
    pen.rectangle((7,7,48,78),fill=9)
    pen.rectangle((8,8,48,78),fill=0)
    pen.rectangle((9,9,48,78),fill=2)
    for x in range(4,50,8):
        pen.polygon([(x-2,4),(x,2),(x+3,4),(x,6)],fill=10)
        pen.point((x,4),fill=5)
    for y in range(12,80,8):
        pen.polygon([(2,y),(4,y-3),(6,y),(4,y+2)],fill=10)
        pen.point((4,y),fill=5)
    # Red flame lobes entering the field from each short end.
    # Thin purple inlets separate the hooked tongues; the gold line is
    # just wide enough to read on the receding half of the cloth.
    flames=[(12,9),(48,9),(48,15),(46,21),(47,25),(46,28),(44,30),(44,25),
            (42,22),(43,18),(40,19),(39,23),(40,27),(39,31),(36,35),
            (37,29),(36,26),(35,24),(36,20),(34,21),(32,24),(31,28),
            (29,29),(29,25),(31,21),(31,18),(29,17),(26,19),(24,21),
            (21,22),(22,19),(26,16),(27,14),(23,15),(20,17),(17,17)]
    pen.polygon(flames,fill=9)
    pen.polygon([(x,max(9,y-1)) for x,y in flames],fill=6)
    # Golden tiger head in profile with a wine-red open mouth and cheek stripes.
    pen.polygon([(9,9),(19,9),(20,12),(24,12),(22,15),(24,17),(23,20),
                 (26,21),(24,24),(21,25),(19,29),(15,26),(13,22),(10,21)],fill=0)
    pen.polygon([(10,10),(18,10),(19,14),(22,13),(20,16),(23,18),(21,20),
                 (25,21),(23,23),(20,23),(18,27),(15,25),(14,21),(10,20)],fill=10)
    pen.polygon([(11,11),(16,12),(18,15),(14,13)],fill=8)
    pen.polygon([(11,15),(16,16),(18,19),(14,17)],fill=8)
    pen.polygon([(15,21),(18,22),(20,20),(21,23),(18,26),(16,24)],fill=6)
    pen.line([(19,18),(21,19)],fill=0)
    pen.point((24,21),fill=0)
    pen.point((20,22),fill=11)
    # A continuous lavender arabesque with curled leaves, drawn in whole threads.
    pen.line([(48,61),(44,61),(40,58),(36,52),(32,48),(26,46),(21,46),
              (17,43),(17,39),(20,36),(24,36),(27,39),(26,42),(23,43),(21,41)],fill=3,width=3)
    pen.line([(38,55),(34,54),(29,56),(25,60),(20,61),(16,59),(15,56),
              (17,53),(20,52),(23,54),(23,56)],fill=3,width=3)
    pen.line([(30,47),(28,43),(29,39),(33,36),(34,32)],fill=4,width=2)
    pen.polygon([(12,47),(17,46),(21,47),(24,50),(18,49),(15,51)],fill=3)
    pen.line([(45,60),(40,57),(37,52)],fill=4)
    pat=Image.new('P',(97,157))
    for flip_x in (False,True):
        for flip_y in (False,True):
            tile=q
            if flip_x: tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            if flip_y: tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            pat.paste(tile,(48*flip_x,78*flip_y))
    pen=ImageDraw.Draw(pat)
    # Eight flame-shaped petals with a ring of smaller gold buds.
    def petal(points,angle):
        return [(round(48+x*cos(angle)-y*sin(angle)),round(78+x*sin(angle)+y*cos(angle)))
                for x,y in points]
    outline=[]
    for i in range(8):
        angle=i*tau/8
        outline.extend(petal([(11,-4),(14,-3),(16,0),(14,3),(11,4)],angle))
    pen.polygon(outline,fill=10)
    for i in range(8):
        angle=i*tau/8
        pen.polygon(petal([(3,0),(7,-2),(10,-2),(12,0),(10,2),(7,2)],angle),fill=6)
        pen.line(petal([(7,-1),(10,-1)],angle),fill=7)
        pen.polygon(petal([(15,-5),(17,-6),(18,-5),(17,-4)],angle),fill=10)
    pen.polygon([(48,75),(51,78),(48,81),(45,78)],fill=5)
    pen.point((48,78),fill=11)
    return np.asarray(pat)


PATTERN=weave()
THREAD=np.array([list(bytes.fromhex(v)) for v in INK])
PALETTE=np.array([np.clip(THREAD*np.array(gain),0,255) for gain in
                  [(.70,.69,.76),(.84,.81,.89),(1,1,1),(1.075,1.06,1.045)]],dtype=np.uint8)


def cloth(x,y,phase,flying,bank):
    u,v=x/WIDTH,y/LENGTH
    crest=sin(phase)
    bob=1.55*crest
    # Forward tips curl towards the rider; the tail lifts in a travelling wave.
    nose=np.maximum(v,0)**3
    tail=np.maximum(-v,0)**1.8
    raised=(.5+.5*u)*nose
    nose_height=(5.0+1.6*np.sin(phase-.45))*nose
    wave=np.sin(phase+2.9*v)*(.95+2.9*tail)*(abs(v)**1.65)
    z=15+bob+1.10*u*u+nose_height+wave+raised*(3+2.45*crest)
    if flying:
        z+=2.4*v+3.45*np.sin(phase+3*v)*tail+2.65*tail
    z+=bank*u*(2.0+.45*v*v)
    py=y-(1.3+.6*crest)*nose-raised*(1.1+.45*crest)
    px=x*(1-.035*abs(v)**3)
    return np.stack(np.broadcast_arrays(px,py,z),axis=-1)


def tassels(phase,flying,bank):
    pieces=Model()
    for side in (-1,1):
        for end in (-1,1):
            root=cloth(side*WIDTH,end*LENGTH,phase,flying,bank)
            swing=sin(phase+.85*side-.55*end)
            trail=(3.2 if flying else .7)
            delta=np.array([side*(3.4+.75*swing),end*(3.15+.55*swing)-trail,-3.1+1.5*swing])
            knot=root+delta
            pieces.tube([root,root+.40*delta+[side*.3,.2,1.05],knot],[.72,.76,.84],'silk',2)
            pieces.egg(knot,(1.32,1.44,1.3),'knot',3)
            brush=np.array([side*(1.9+.6*swing),end*2.7-trail,-3.75+1.15*swing])
            # A pinched neck and a broad fan make the four tassels read at street zoom.
            pieces.loft([(*knot,1.05,1.0),(*(knot+.24*brush),.85,.82),
                         (*(knot+.57*brush),1.90,1.56),(*(knot+.90*brush),2.15,1.65),
                         (*(knot+brush),1.65,1.26)],'silk',4)
            for j in (-1,0,1):
                tip=knot+brush+[j*1.58, .38*j, -.64-.5*(j==0)]
                half=knot+.62*brush+[j*1.12,0,-.18]
                pieces.loft([(*half,.83,.76),(*(.30*half+.70*tip),.99,.85),
                             (*tip,.42,.42)],'bright' if j==0 else 'silk',4)
    return pieces


TASSELS={k: np.array([list(bytes.fromhex(c)) for c in v.split()],dtype=np.uint8) for k,v in {
    'silk':'896039 aa7841 ca994f e4b65f f4cf7e',
    'knot':'78503f 9c6746 c88e4b e2ad61 f6d388',
    'bright':'a07846 bb9150 d7ab60 edc876 f4d895'}.items()}
GX,GY=np.meshgrid(np.linspace(-WIDTH,WIDTH,15),np.linspace(-LENGTH,LENGTH,33))
UV=np.stack(((GX/WIDTH+1)*48,(GY/LENGTH+1)*78),axis=-1).reshape(-1,2)
IDS=np.arange(GX.size).reshape(GX.shape)
A,B,C,D=IDS[:-1,:-1],IDS[:-1,1:],IDS[1:,:-1],IDS[1:,1:]
TRIS=np.stack((A,B,C,B,D,C),axis=-1).reshape(-1,3)


def raster_cloth(coordinates,basis):
    p=coordinates.reshape(-1,3) @ basis.T
    p[:,:2]=p[:,:2]*2+ORIGIN
    triangles=p[TRIS]
    a,b,c=triangles[:,0],triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]
    area=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    low=np.floor(triangles[:,:,:2].min(axis=1)).astype(int)
    span=np.ceil(triangles[:,:,:2].max(axis=1)).astype(int)-low
    yy,xx=np.indices(tuple(span.max(axis=0)[::-1]+1))
    x=low[:,0,None,None]+xx
    y=low[:,1,None,None]+yy
    dx,dy=x+.5-a[:,0,None,None],y+.5-a[:,1,None,None]
    inv=np.divide(1,area,out=np.zeros_like(area),where=abs(area)>1e-9)[:,None,None]
    u=(dx*c[:,1,None,None]-dy*c[:,0,None,None])*inv
    v=(dy*b[:,0,None,None]-dx*b[:,1,None,None])*inv
    valid=(u>=0)&(v>=0)&(u+v<=1)&(abs(area[:,None,None])>1e-9)
    face,j,i=np.where(valid)
    xs,ys=x[face,j,i],y[face,j,i]
    assert xs.min()>0 and xs.max()<SIZE[0]-1 and ys.min()>0 and ys.max()<SIZE[1]-1
    w=np.stack([1-u[valid]-v[valid],u[valid],v[valid]],axis=1)
    z=(triangles[face,:,2]*w).sum(axis=1)
    depth=np.full(SIZE[::-1],-1e6)
    np.maximum.at(depth,(ys,xs),z)
    keep=z>=depth[ys,xs]
    face,w,xs,ys=face[keep],w[keep],xs[keep],ys[keep]
    uv=np.rint((UV[TRIS[face]]*w[:,:,None]).sum(axis=1)).astype(int)
    thread=PATTERN[uv[:,1],uv[:,0]]
    normals=unit(np.cross(np.gradient(coordinates,axis=1),np.gradient(coordinates,axis=0)))
    light=normals.reshape(-1,3) @ (basis[0]*-.48+basis[2]*.10+[0,0,.60])
    shades=np.digitize((light[TRIS[face]]*w).sum(axis=1),[.18,.46,.80])
    color=np.zeros((*SIZE[::-1],4),dtype=np.uint8)
    color[ys,xs,:3]=PALETTE[shades,thread]
    back=area[face]<0
    color[ys[back],xs[back],:3]=PALETTE[0,np.where(thread[back]==2,5,thread[back])]
    color[ys,xs,3]=255
    return color,depth


def frame(mode,step,heading):
    phase=tau*step/STEPS
    flying=mode!=0
    bank=(mode-3) if flying else 0
    xyz=cloth(GX,GY,phase,flying,bank)
    fringes=tassels(phase,flying,bank)
    trim,_,trim_z,basis=surfaces(fringes,heading,SIZE,ORIGIN,TASSELS)
    color,z=raster_cloth(xyz,basis)
    # Bind the two fabric faces with a continuous narrow welt on the exposed lip.
    lower=np.roll(z,2,axis=0)-.75
    welt=(lower>z)&(lower>-1e5)
    z[welt]=lower[welt]
    color[welt]=[118,67,69,255]
    closer=(trim[:,:,3]>0)&(trim_z>z)
    color[closer]=trim[closer]
    z[closer]=trim_z[closer]
    silhouette=Image.fromarray(color[:,:,3])
    edge=(color[:,:,3]>0)&(np.asarray(silhouette.filter(ImageFilter.MinFilter(3)))==0)
    color[edge,:3]=(color[edge,:3]*.38+[41,27,43]).astype(np.uint8)
    assert all(0<n<s for n,s in zip(silhouette.getbbox(),SIZE+SIZE)), (mode,step,heading,silhouette.getbbox())
    yy,xx=np.indices(z.shape)
    sy=(yy+.5-ORIGIN[1])/2
    ground=.6*sy+.8*z
    cover=(color[:,:,3]>0)&(ground>1)&(sy<-.8*(15+1.55*sin(phase)))&(abs(xx-ORIGIN[0])<32)
    shadow=Image.new('L',SHADOW_SIZE)
    pen=ImageDraw.Draw(shadow)
    def project(v):
        ground=v[...,:2] @ basis[:2,:2].T
        return np.rint(ground+v[...,2,None]*[.15,.10]+SHADOW_ORIGIN).astype(int)
    points=project(xyz)
    outline=np.concatenate([points[0],points[1:,-1],points[-1,-2::-1],points[-2:0:-1,0]])
    density=round(71-2.5*sin(phase))
    pen.polygon(list(map(tuple,outline)),fill=density)
    for verts,_,faces,_,_ in fringes.parts:
        points=project(verts)
        for tri in points[faces]:
            pen.polygon(list(map(tuple,tri)),fill=density)
    return Image.fromarray(color),Image.fromarray(cover),shadow.filter(ImageFilter.GaussianBlur(.8))


def bake():
    w,h=SIZE
    sw,sh=SHADOW_SIZE
    atlas=Image.new('RGBA',(w*BANK,h*24))
    covers=Image.new('1',atlas.size)
    shadow=Image.new('L',(sw*BANK,sh*24))
    for mode in range(6):
        for step in range(STEPS):
            n=mode*STEPS+step
            for heading in range(8):
                body,mask,cast=frame(mode,step,heading)
                col,row=n%BANK,heading+8*(n//BANK)
                atlas.paste(body,(col*w,row*h))
                covers.paste(mask,(col*w,row*h))
                shadow.paste(cast,(col*sw,row*sh))
        print('cloth state',mode,flush=True)
    pal=atlas.convert('RGB').quantize(colors=127,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    indices=np.asarray(pal).copy()+1
    indices[np.asarray(atlas.getchannel('A'))==0]=0
    indices[np.asarray(covers)] |= 128
    Image.fromarray(indices).save(HERE/'carpet.png',optimize=True)
    swatches=Image.new('RGBA',(128,1))
    rgb=pal.getpalette()
    for i in range(0,len(rgb),3):
        swatches.putpixel((1+i//3,0),(*rgb[i:i+3],255))
    swatches.save(HERE/'palette.png')
    cast=Image.new('LA',shadow.size,(255,0))
    cast.putalpha(shadow)
    cast.save(HERE/'shadow.png',optimize=True)


if __name__=='__main__':
    bake()
