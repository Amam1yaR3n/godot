"""Bake the witch's broom on a blank native-pixel canvas; +Y points to the handle tip."""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mount_art import Model, ground_shadow, surfaces

STEPS, COLUMNS = 6, 12
SIZE, ORIGIN = (200, 154), (100, 110)
SHADOW_SIZE, SHADOW_ORIGIN = (208, 130), (98, 61)
RAMPS = {
    'wood':'69483d 86583d a66d44 c38a57 dea971',
    'grain':'80563d 996240 b57948 d39b65 e5b781',
    'heart':'513635 69403a 854d3c a76545 bb7851',
    'hazel':'633937 804539 9c5640 b9734f cf895e',
    'copper':'693c36 884a3c a55f44 bc7653 d58d65',
    'umber':'563537 704038 8b4b3c a86145 bf7952',
    'brass':'836140 a4814b c69b55 e2bb75 f5d894',
    'leather':'522f39 703945 90444d ab5758 c2716b',
    'velvet':'652e42 84394b a54757 bd5865 d57479',
    'fold':'4d2b39 683344 833b4f a24c5a b95d67',
}
COLORS={k:np.array([list(bytes.fromhex(c)) for c in ramp.split()],np.uint8)
        for k,ramp in RAMPS.items()}


def brush(b, a, fast):
    # A dense heart below the hoops, then distinct tapering sprays with little
    # wedges of daylight between their tips. The tied end stays anchored.
    b.loft([(0,-8.4,19,.3,.3),(0,-10,19,3.4,3.1),(0,-15,18.8,4.9,4.1),
            (0,-21,18.2,7.6,5.8),(0,-29,17.5,9.3-fast,6.6),
            (.5,-34,17.6,7.4-fast,5.4),(.8,-40,18.1,1.5,1.4)],'heart',2)
    for i in range(15):
        theta=tau*i/15
        x,z=cos(theta),sin(theta)
        end_y=-40.4-3.6*sin(i*2.21)-2.4*cos(i*.95)-2.2*fast
        flick=sin(a-.6+i*.32)*(.50+.65*fast)
        spread=1-.19*fast
        tip=(x*(10.2+1.1*sin(i*2))*spread+1.7+flick,
             end_y,18.3+z*(7.2-fast)+1.9*sin(i*1.7)+flick)
        rows=[(x*2,-10.6,19+z*1.9,1.1,1.1),(x*4.2,-16,18.5+z*3.2,1.65,1.38),
              (x*6.8,-22,18.3+z*5.0,2.55,2.05),
              (x*8.35*spread+.5,-28.4,17.6+z*6.15,2.8,2.1),
              (x*9.45*spread+.8,-33.4,17.5+z*(6.65-.8*fast)+.25*flick,2.15,1.62),
              (.85*tip[0],end_y+3.4,tip[2]-.75,1.35,.94),(*tip,.12,.13)]
        b.loft(rows,('hazel','umber','copper')[i%3],4+i)
        if i in (0,2,5,7,10,13):
            branch=np.array(tip)+[1.65*x,1.35,1.45*z+.4]
            b.tube([rows[-3][:3],np.array(rows[-2][:3])+[.6*x,.5,.7*z],branch],
                   [.65,.65,.16],'hazel',4+i)
    # Short interior sprays fill the cut end, with a few fine twigs protruding
    # between the outer clumps. Their staggered tips keep the rear view legible.
    for i,(x,z,length) in enumerate([(-4,2,43),(1,3.5,45),(5,.1,41),
                                      (3,-3.4,43.8),(-2,-3.6,41.6),(-5,-.5,42.8),(0,0,46)]):
        flick=.7*sin(a+.7*i)
        tip=np.array([x*(1-.15*fast)+flick,-length-1.6*fast,18.5+z+.6*flick])
        root=np.array([x*.35,-30,18+z*.40])
        mid=.48*root+.52*tip+[.38*x,0,.18*z]
        b.loft([(*root,2.1,2.0),(*mid,2.35,2.05),
                (*(.34*mid+.66*tip),1.35,1.25),(*tip,.22,.22)],
               ('umber','copper','hazel')[i%3],9+i)
    for i in (1,4,7,11):
        theta=i*tau/15
        x,z=cos(theta),sin(theta)
        distal=np.array([10.4*x*(1-.16*fast)+.65*sin(a),-44-2.3*fast,18.2+8.15*z])
        b.tube([(8.1*x,-27,17.5+6.65*z),(9.8*x,-33.7,17.85+7.1*z),
                distal,distal+[.62*x,-1.55,.7*z]], [.48,.64,.52,.15],'umber',4+i)
    for y,rx,rz in [(-12.4,4.8,4.35),(-17.0,6.25,5.25)]:
        b.loft([(0,y+1.20,18.8,rx-.55,rz-.50),(0,y+.92,18.8,rx,rz),
                (0,y-.8,18.8,rx+.14,rz+.15),(0,y-1.14,18.8,rx-.25,rz-.30)],
               'brass',22)


def ribbon(b,a,fast):
    # The folded ends of the bow point in different directions. Its two
    # loops curl around empty centres, exposing the darker velvet lining.
    knot=np.array([1.7,-16,24.15])
    for side in (-1,1):
        axis=np.array([side*.56,side*.83,0.0])
        depth=np.array([-.83,.56,0.0])
        trail=np.array([.55*sin(a-.7),-3.5*fast,1.3*fast+.55*cos(a)])
        def loop_point(out,back,height):
            return knot+axis*out+depth*back+[0,0,height]+trail*(out/9)
        b.loft([(*loop_point(.2,0,.1),.8,.58),(*loop_point(2.5,.1,2.2),1.70,.83),
                (*loop_point(5.9,.2,4.9),2.65,1.25),(*loop_point(8.4,.1,5.0),2.40,1.22),
                (*loop_point(9.2,-.45,3.0),2.10,.89),(*loop_point(8.8,-.85,1.4),1.85,.77),
                (*loop_point(5.4,-1.0,.65),1.42,.58),(*loop_point(1.0,-.4,.1),.72,.48)],
               'velvet',24,depth)
        ribbon_tip=knot+[side*(5.7 if side>0 else 7.6),-7.6-4.2*fast,-3.6+1.5*fast]
        ribbon_tip+=np.array([.8*sin(a+side),.65*cos(a+side),.9*sin(a-.5*side)])
        mid=.45*knot+.55*ribbon_tip+[side*1.5,0,1.8]
        b.loft([(*knot,1.3,.55),(*mid,2.05,.70),(*(.32*mid+.68*ribbon_tip),1.8,.5),
                (*ribbon_tip,1.4,.35)],'fold' if side<0 else 'velvet',25)
    b.egg(knot,(2,1.8,1.8),'velvet',26)


def sculpt(mode,step):
    a=tau*step/STEPS
    flying=mode>0
    b=Model()
    b.loft([(0,-13,18.8,1.7,1.7),(0,-8,19,2.35,2.25),
            (.3,0,18.25,2.12,1.95),(.35,8,19.6,2.04,1.97),
            (0,14,20.45,2.05,1.94),(-.7,21,19.4,2.04,1.96),
            (-1.1,28,18.1,1.95,1.97),(-.9,34,18.45,1.90,2.10),
            (.15,38.5,20.2,1.97,2.2),(1,41.4,22.65,2.24,2.38),
            (1.20,42.75,23.45,1.73,1.78),(1.26,43.42,23.86,.25,.30)],'wood',1)
    # A shallow oval knot on the forward crook and a streak following the grain.
    b.egg((-.85,26.8,19.97),(1.09,1.95,.38),'heart',1)
    b.egg((-.80,27.1,20.25),(.48,.85,.20),'grain',1)
    b.tube([(.62,33,20.05),(.87,36,20.7),(1.2,38.6,21.7)],[.23,.40,.17],'grain',1)
    for j in range(5):
        y=5.65+j*1.75
        z=19.18+.145*(y-5)
        b.loft([(.28,y-.98,z,2.01,1.95),(.27,y-.69,z,2.37,2.34),
                (.27,y+.55,z+.2,2.47,2.36),(.27,y+.94,z+.25,2.14,2.08)],'leather',20)
    brush(b,a,int(flying))
    ribbon(b,a,int(flying))
    # Rotate around the riding point. These angles and the bob are shared
    # with the rider anchors in broom_rider.gd.
    roll=(mode-2)*.34 if flying else .035*sin(a)
    pitch=(-.085 if flying else 0)+.027*sin(a)
    rot=np.array([[cos(roll),0,sin(roll)],[0,1,0],[-sin(roll),0,cos(roll)]])
    tilt=np.array([[1,0,0],[0,cos(pitch),-sin(pitch)],[0,sin(pitch),cos(pitch)]])
    transform=tilt@rot
    pivot=np.array([0,0,18.25])
    for points,normals,_,_,_ in b.parts:
        points[:]=(points-pivot)@transform.T+pivot+[0,0,1.55*sin(a)]
        normals[:]=normals@transform.T
    return b


def bake():
    w,h=SIZE
    sw,sh=SHADOW_SIZE[0]//2,SHADOW_SIZE[1]//2
    body=Image.new('RGBA',(COLUMNS*w,16*h))
    front=Image.new('1',body.size)
    shadow=Image.new('L',(COLUMNS*sw,16*sh))
    for mode in range(4):
        for step in range(STEPS):
            b=sculpt(mode,step)
            n=mode*STEPS+step
            for direction in range(8):
                color,owner,depth,basis=surfaces(b,direction,SIZE,ORIGIN,COLORS)
                alpha=Image.fromarray(color[:,:,3])
                box=alpha.getbbox()
                assert box[0]>0 and box[1]>0 and box[2]<w and box[3]<h,(n,direction,box)
                edge=(owner!=0)&(np.asarray(alpha.filter(ImageFilter.MinFilter(3)))==0)
                seam=np.zeros(edge.shape,bool)
                for axis in (0,1):
                    for shift in (-1,1):
                        neighbor=np.roll(owner,shift,axis)
                        seam|=(owner!=0)&(neighbor!=0)&(neighbor!=owner)&(depth>np.roll(depth,shift,axis)+2.25)
                color[seam & ~edge,:3]=(color[seam & ~edge,:3]*[.80,.76,.79]).astype(np.uint8)
                color[edge,:3]=(color[edge,:3]*.30+[48,32,35]).astype(np.uint8)
                yy,xx=np.indices(edge.shape)
                sy=(yy+.5-ORIGIN[1])/2
                screen_depth=.6*sy+.8*depth
                # Cut the foreground only above the hem. Hands wrap over the grip.
                cover=(owner!=0)&(owner!=20)&(screen_depth>1.8)&(sy< -16)&(abs(xx-ORIGIN[0])<30)
                col,row=n%COLUMNS,8*(n//COLUMNS)+direction
                body.paste(Image.fromarray(color),(col*w,row*h))
                front.paste(Image.fromarray(cover),(col*w,row*h))
                cast=ground_shadow(b,direction,SHADOW_SIZE,SHADOW_ORIGIN,1.55*sin(tau*step/STEPS),())
                box=cast.getbbox()
                assert box[0]>0 and box[1]>0 and box[2]<2*sw and box[3]<2*sh,(n,direction,box)
                shadow.paste(cast.resize((sw,sh),Image.Resampling.BOX),(col*sw,row*sh))
        print('flight state',mode,flush=True)
    indexed=body.convert('RGB').quantize(127,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    values=np.asarray(indexed).copy()+1
    values[np.asarray(body.getchannel('A'))==0]=0
    values[np.asarray(front)]|=128
    Image.fromarray(values).save(HERE/'broom.png',optimize=True)
    colors=indexed.getpalette()
    swatches=Image.new('RGBA',(128,1))
    for i in range(0,len(colors),3):
        swatches.putpixel((1+i//3,0),(*colors[i:i+3],255))
    swatches.save(HERE/'palette.png')
    cast=Image.new('LA',shadow.size,(255,0))
    cast.putalpha(shadow)
    cast.save(HERE/'shadow.png',optimize=True)


if __name__=='__main__':
    bake()
