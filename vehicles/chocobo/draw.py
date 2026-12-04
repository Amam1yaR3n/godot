"""Bake the riding bird from native-pixel geometry. +Y points toward the beak."""
from math import cos, sin, pi, tau
from pathlib import Path

import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mount_art import Model, ground_shadow, surfaces, unit

W, H = 204, 216
ORIGIN = np.array([102, 161])
IDLE, RUN = 8, 12
# Map units per complete gait cycle, matching chocobo.gd.
STRIDE_LENGTH = 112.0
STANCE_FRACTION = .29
TOE_GROUP = 100
DIGITS = 6  # Three articulated toes per foot.
HEAD = 50
HEAD_RADII = (8.2,9.25,8.8)
# Each ramp progresses from reflected shade into warm sunlight.
RAMPS = {
    "gold": ["a76331","c48235","e5a23f","f5bf54","ffda75"],
    "sun": ["b87732","d7973b","edb64b","ffd368","ffe798"],
    "honey": ["975527","bd7634","d8943e","ecb04c","f7c466"],
    "bill": ["9b502e","b86930","db8639","f1a34b","ffc16b"],
    "leg": ["654a42","815d4c","9b7258","b38966","ca9c77"],
    "scute": ["65463a","805745","9b7056","b58968","c99b77"],
    "toe": ["593e35","75503f","8f644d","a97d60","c29876"],
    "horn": ["a47d5e","c6a07c","e2bd93","f1d3aa","fae2bd"],
    "hide": ["593a35","764a3c","955e45","b47a53","c99265"],
    "cloth": ["304d50","3c6569","4d8181","699795","84aaa1"],
    "brass": ["8b653b","b48850","d6ad6e","e9cb8d","f7e0aa"],
}
COLORS = {k:np.array([list(bytes.fromhex(x)) for x in v], dtype=np.uint8) for k,v in RAMPS.items()}


class Bird(Model):
    def __init__(self, head_center, blinking):
        super().__init__()
        self.head_center = head_center
        self.blinking = blinking


def posture(column):
    running = column >= IDLE
    phase = (column-IDLE)/RUN if running else column/IDLE
    a = phase*tau
    bob = 1.45*(1-cos(2*a)) if running else .8*sin(a)
    reach = 3.5+1.55*sin(2*a) if running else .5*cos(a)
    nod = -2.6+1.3*cos(2*a-.6) if running else 1.25*sin(a+.4)
    flick = 2.3*sin(2*a-.8) if running else 1.45*sin(a-.85)
    return running,phase,bob,reach,nod,flick


def sculpt_foot(bird, ankle, side, lift):
    x, y, z = ankle
    # Broad instep covering the three toe roots, with a visible lower rim.
    bird.egg((x,y+.8,z+.35),(3.65,3.7,2.35),"scute",3)
    curl = lift/11
    for digit in (-1,0,1):
        yaw = side*.14 + digit*(.68-.16*curl)
        forward = np.array([sin(yaw),cos(yaw)])
        root = np.array([x+digit*1.9,y+1.0])
        length = (8.4 - 1.45*abs(digit))*(1-.29*curl)

        def ring(distance, height, width, thickness):
            center = root + distance*forward
            return (*center, lift+height, width, thickness)

        # The raised proximal knuckle overlaps a lower, narrower distal pad.
        toe_id = TOE_GROUP + (3 if side>0 else 0) + digit+1
        bird.loft([ring(-1.25,3.05,1.65,1.22),ring(.8,3.15,2.17,1.76),
                   ring(.45*length,2.8,2.04,1.7),ring(.62*length,2.32,1.64,1.38),
                   ring(.78*length,2.48,1.83,1.45),ring(length,2.1,1.62,1.24),
                   ring(length+.5,1.94,1.26,.98)],"toe",toe_id)
        # Bury the base of the keratin sheath in the last joint. Curve its tip
        # down to the pavement; a swinging toe curls underneath the pad.
        bird.loft([ring(length-.65,2.26,1.40,1.04),ring(length+.18,2.40,1.76,1.43),
                   ring(length+1.75,2.13-.35*curl,1.51,1.20),
                   ring(length+2.95-.35*curl,1.18-.5*curl,.95,.78),
                   ring(length+3.55-.8*curl,.20-.55*curl,.12,.12)],"horn",toe_id+DIGITS)


def sculpt(column, heading=0):
    run,t,bob,reach,nod,flick = posture(column)
    hy,hz = 20+reach,54+bob+nod
    b = Bird((0,hy,hz), not run and column==6)
    # During stance the toes travel linearly backward under the moving pelvis.
    # The return stroke folds at the hock and opens the toes for the next landing.
    # Undo the camera's ground foreshortening in bird-local coordinates so
    # planted claws cover the same map distance at every compass heading.
    angle = heading * pi/4
    stride_x = STRIDE_LENGTH * sin(angle)*cos(angle) * (1-1/.6)
    stride_y = STRIDE_LENGTH * (cos(angle)**2 + sin(angle)**2/.6)
    for side in [-1,1]:
        x = side*6.4
        toe_x = x + side*2.25
        foot = (t + (.5 if side==1 else 0))%1
        lift = 0
        y = side*2.3
        if run:
            if foot < STANCE_FRACTION:
                travel = STANCE_FRACTION/2 - foot
            else:
                u = (foot-STANCE_FRACTION)/(1-STANCE_FRACTION)
                travel = -STANCE_FRACTION/2*cos(pi*u)
                lift = 11*sin(pi*u)**1.35
            toe_x += stride_x*travel
            y = stride_y*travel
        hip = (x,-1,25+bob)
        hock = (x+.43*(toe_x-x),-6+.43*y-.52*lift,12+.30*lift+.45*bob)
        ankle = (toe_x,y,3.05+lift)
        b.tube([hip,(x+.20*(toe_x-x),2+.20*y,20+bob),hock,ankle],
               [3.8,3.4,2.65,2.0],"leg",1)
        b.egg(hock,(2.8,2.7,2.6),"scute",2)
        # Broad scales along the front of the shin; their lower lips overlap.
        shank = np.array(ankle)-hock
        for fraction in (.20,.50,.78):
            p = np.array(hock) + fraction*shank + [0,.43,0]
            width = 2.78-.62*fraction
            b.loft([(*p-.13*shank,width*.76,width*.70),
                    (*p,width,width*.91),
                    (*p+.085*shank,width*1.01,width*.97),
                    (*p+.14*shank,width*.76,width*.72)],"scute",2)
        sculpt_foot(b,ankle,side,lift)
    # Tail fan. Each vane is flattened across the fan and pointed at the end.
    for k in [-2,2,-1,1,0]:
        b.plume((k*2,-10,29+bob),(k*6.1,-36+abs(k)*2,48-abs(k)*4+bob+flick),
                5.1,3.1,2.6,"sun" if abs(k)!=2 else "honey",10+k)
    b.egg((0,-1,28+bob),(12.7,21.1,12.9),"gold",20)
    # The breast rises into a curved neck with a narrower throat under the jaw.
    b.loft([(0,6,21+bob,6,6),(0,10,26+bob,11,10),(0,13,32+bob,10.8,10),
            (0,14+reach*.4,38+bob,7.3,7.5),(0,16+reach*.7,46+bob+nod*.5,5.3,5.8),
            (0,19+reach,53+bob+nod,6.1,6.2),(0,20+reach,55+bob+nod,4,4)],"sun",20)
    for k in [-1,0,1]:
        b.plume((k*3.4,17+reach*.3,40+bob),(k*5.4,18.6-abs(k),27+abs(k)*2+bob),
                3.5,2.2,0,"sun",25+k)
    # Saddle blanket, contrast piping and sculpted cupped leather seat.
    b.egg((0,-3,35+bob),(13.2,13.5,5.5),"cloth",30)
    for side in [-1,1]:
        for j,mat in enumerate(["brass","cloth"]):
            b.egg((side*(11.5+.38*j),-2,32.5+j*.8+bob),
                  (2.45,10.5-j*.65,6.5-j*.5),mat,31+j)
    b.loft([(0,-16,40+bob,1,1),(0,-13,40+bob,7.8,3.9),(0,-10,40+bob,10,4.2),
            (0,-6,39+bob,10.1,2.25),(0,1,39+bob,9.3,2.15),(0,6,40+bob,8,3.7),
            (0,8,40+bob,6,2.8),(0,9,40+bob,.4,.4)],"hide",34)
    b.egg((0,-12.3,41.6+bob),(8.8,2.2,2.7),"hide",36)
    for side in [-1,1]:
        b.egg((side*8.7,-10.4,41.1+bob),(.72,1,.82),"brass",37)
    for side in [-1,1]:
        for k in range(3):
            b.plume((side*10.7,4-k,31.6+bob),(side*(12+k*.85),-12-k*3.7,23.8+k*2.0+bob+flick*.55),
                    3.85,2.85,2.2,"honey" if k==0 else "gold",41+k,(0,0,1))
        b.plume((side*11.8,6.2,34.3+bob),(side*14,-9,27+bob+flick*.45),
                4.65,2.65,1.5,"sun",44,(0,0,1))
        b.tube([(side*7,3.2,41.4+bob),(side*10.8,3,38+bob),(side*13.5,3.4,33.5+bob)],
               [1.15,1.5,.95],"hide",45)
        b.egg((side*12.8,3.25,35.8+bob),(1.1,1.6,1.65),"brass",46)
    b.egg(b.head_center,HEAD_RADII,"sun",HEAD)
    for k in [-1,1,0]:
        b.plume((k*2.1,hy-.7,hz+4),(k*6,hy-16-3*(k==0),hz+12-abs(k)*3+flick),
                3.7,2.2,2.1,"sun" if k==0 else "gold",54+k)
    for side in [-1,1]:
        b.plume((side*4.9,hy-.4,hz+.3),(side*7.6,hy-9,hz-3+flick*.45),
                2.5,1.4,0,"gold",58,(0,0,1))
    # The orange upper bill overhangs a smaller and darker mandible.
    b.loft([(0,hy+4,hz-2,3.8,2.3),(0,hy+7.2,hz-2.2,4.65,2.65),
            (0,hy+12,hz-2.7,3.45,1.7),(0,hy+15,hz-3.4,.22,.35)],"honey",60)
    b.loft([(0,hy+4.8,hz,4.35,3.1),(0,hy+8,hz+.35,5.15,3.6),
            (0,hy+12,hz-.2,3.9,3.15),(0,hy+15,hz-1.65,2.05,2.1),
            (0,hy+16,hz-4,.3,.45)],"bill",61)
    for side in [-1,1]:
        b.egg((side*3.6,hy+9.7,hz+2),(1,.65,.52),"hide",62)
        cheek=(side*7.65,hy+3.1,hz-2.5)
        b.tube([(side*4.25,hy+6.4,hz+.9),cheek,(side*6.5,hy-2.1,hz-2.8),
                (side*4.9,hy-5.5,hz-.4)],[.87,.96,.80,.63],"hide",65)
        b.egg(cheek,(1.15,1.42,1.4),"brass",66)
        b.tube([cheek,(side*6.3,hy,44+bob+nod*.6),(side*8.1,10,38.8+bob),
                (side*7.3,4.4,43+bob)],[.63,.67,.65,.62],"hide",67)
    return b


# Pixel origin of the ground anchor inside a tightly cropped shadow frame.
SHADOW_SIZE = (172, 116)
SHADOW_ORIGIN = (73, 51)


def cast_shadow(bird, heading, column):
    return ground_shadow(bird,heading,SHADOW_SIZE,SHADOW_ORIGIN,posture(column)[2],("toe","horn"))


def paint_eyes(bird, color, owner, depth, basis):
    # Map the visible cheek pixels back to the head surface. The crest, bill
    # and bridle already own their pixels, including when the far eye turns away.
    y,x = np.where(owner==HEAD)
    screen = np.column_stack(((x+.5-ORIGIN[0])/2,(y+.5-ORIGIN[1])/2,depth[y,x]))
    face = unit((screen @ basis - bird.head_center)/HEAD_RADII)
    longitude = np.arctan2(abs(face[:,0]), face[:,1])
    latitude = np.arcsin(face[:,2])
    u = (longitude-.76)/.27
    v = (latitude-.45)/.35 - .15*u
    if bird.blinking:
        lid = (abs(u)<1.05) & (abs(v+.20*u*u)<.16)
        color[y[lid],x[lid],:3] = (88,58,43)
        return

    # A tapered upright iris, a dark upper lid and a warmer lower rim.
    opening = u*u*(1+.08*v)**2 + v*v < 1
    lower_rim = opening & (v<-.40)
    upper_lid = opening & (v>.48)
    outer_corner = opening & (u-.36*v>.43) & (v<.58)
    color[y[opening],x[opening],:3] = (60,44,40)
    color[y[lower_rim],x[lower_rim],:3] = (90,61,46)
    color[y[upper_lid],x[upper_lid],:3] = (48,37,34)

    color[y[outer_corner],x[outer_corner],:3] = (227,197,154)

    # Keep at most one muted catchlight inside each visible dark iris.
    mask = np.zeros(owner.shape,bool)
    iris = opening & ~outer_corner
    mask[y[iris],x[iris]] = True
    interior = mask.copy()
    for axis in (0,1):
        interior &= np.roll(mask,1,axis) & np.roll(mask,-1,axis)
    for side in (-1,1):
        inside = np.flatnonzero(interior[y,x] & (side*face[:,0]>0))
        if inside.size >= 3:
            nearest = inside[np.argmin((u[inside]+.22)**2 + (v[inside]-.30)**2)]
            color[y[nearest],x[nearest],:3] = (202,178,145)


def raster(bird, heading):
    color,owner,depth,basis = surfaces(bird,heading,(W,H),ORIGIN,COLORS)
    c = basis[0,0]
    paint_eyes(bird,color,owner,depth,basis)
    alpha = Image.fromarray(color[:,:,3])
    edge = (color[:,:,3]>0)&(np.asarray(alpha.filter(ImageFilter.MinFilter(3)))==0)
    # Ink the nearer side of major overlaps; ankle scales and little highlights stay legible.
    seam = np.zeros_like(edge)
    for axis in [0,1]:
        near = np.roll(depth,1,axis)
        neighbor = np.roll(owner,1,axis)
        seam |= (neighbor!=0)&(owner!=neighbor)&(depth>near+1.5)
        seam |= np.roll((owner!=0)&(owner!=neighbor)&(near>depth+1.5),-1,axis)
    # Ink the brown side of each visible claw socket and the lip of the instep.
    # Pair each nail with its own toe so crossed digits retain their real depth order.
    toe_skin = (owner>=TOE_GROUP)&(owner<TOE_GROUP+DIGITS)
    for axis in (0,1):
        for step in (-1,1):
            neighbor = np.roll(owner,step,axis)
            seam |= toe_skin & (neighbor==owner+DIGITS)
            seam |= (owner==3) & (neighbor>=TOE_GROUP) & (neighbor<TOE_GROUP+DIGITS)
            seam |= (owner==2) & (neighbor==1) & (depth>=np.roll(depth,step,axis))
    seam &= ~edge & (owner!=0)
    color[seam,:3] = (color[seam,:3]*np.array([.80,.76,.74])).astype(np.uint8)
    color[edge,:3] = (color[edge,:3]*.25+[61,37,32]).astype(np.uint8)
    sy = (np.indices((H,W))[0]-ORIGIN[1])/2
    # Parts in front of the saddle can pass in front of the rider. Limit the
    # duplicate layer to the actual rider's screen-space bounds.
    ground_y = .6*sy+.8*depth
    cover = color.copy()
    cover[(ground_y < -3*c+2)|(abs(np.indices((H,W))[1]-ORIGIN[0])>31)|(sy > -22),3]=0
    return Image.fromarray(color),Image.fromarray(cover)


# Tight cells keep the working resolution and ground anchor identical in every pose.
CROPS = [(18,23,186,212),(68,23,136,121)]


def bake():
    sizes = [(r-l,b-t) for l,t,r,b in CROPS]
    sheets = [Image.new("RGBA",(w*(IDLE+RUN),h*8)) for w,h in sizes]
    sw, sh = SHADOW_SIZE
    # One coverage texel per map unit, sampled from the native-pixel silhouette.
    frame_width, frame_height = sw//2, sh//2
    shadow_alpha = Image.new("L",(frame_width*(IDLE+RUN),frame_height*8))
    for col in range(IDLE+RUN):
        for heading in range(8):
            bird = sculpt(col,heading)
            mask = cast_shadow(bird,heading,col)
            left,top,right,bottom = mask.getbbox()
            assert left > 0 and top > 0 and right < sw and bottom < sh, (col,heading,mask.getbbox())
            mask = mask.resize((frame_width,frame_height),Image.Resampling.BOX)
            shadow_alpha.paste(mask,(col*frame_width,heading*frame_height))
            layers = raster(bird,heading)
            for i,img in enumerate(layers):
                cell = img.crop(CROPS[i])
                if img.getbbox():
                    l,t,r,b = img.getbbox()
                    x,y,xx,yy = CROPS[i]
                    assert x<=l and y<=t and xx>=r and yy>=b, (col,heading,i,img.getbbox())
                sheets[i].paste(cell,(col*cell.width,heading*cell.height))
        print("pose",col,flush=True)
    # One grayscale byte carries both a palette entry and a rider-occlusion bit.
    # The body and its foreground pass share this texture in GPU memory.
    body = sheets[0]
    rgb = body.convert("RGB")
    palette = rgb.quantize(colors=127,method=Image.Quantize.MEDIANCUT,
                           dither=Image.Dither.NONE)
    indices = np.asarray(palette).copy()+1
    indices[np.asarray(body.getchannel("A"))==0] = 0
    x,y,_,_ = CROPS[0]
    cx,cy,_,_ = CROPS[1]
    mask_sheet = sheets[1].getchannel("A")
    for col in range(IDLE+RUN):
        for heading in range(8):
            w,h = sizes[1]
            mask = mask_sheet.crop((col*w,heading*h,(col+1)*w,(heading+1)*h))
            left,top = col*sizes[0][0]+cx-x, heading*sizes[0][1]+cy-y
            indices[top:top+h,left:left+w] += (np.asarray(mask)>0).astype(np.uint8)*128
    Image.fromarray(indices).save(HERE/"plumage.png",optimize=True)
    swatches = Image.new("RGBA",(128,1))
    colors = palette.getpalette()
    for i in range(len(colors)//3):
        swatches.putpixel((i+1,0),tuple(colors[3*i:3*i+3])+(255,))
    swatches.save(HERE/"palette.png")
    shadow = Image.new("LA",shadow_alpha.size,(255,0))
    shadow.putalpha(shadow_alpha)
    shadow.save(HERE/"shadow.png",optimize=True)


if __name__=="__main__":
    bake()
