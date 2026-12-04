"""Bake Red Hare at two native pixels per world unit. The muzzle points along +Y."""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mount_art import Model, ground_shadow, surfaces, unit

IDLE, WALK, GALLOP = 8, 8, 12
BANK = 14
SIZE = (240, 208)
ORIGIN = (120, 151)
SHADOW = (248, 152)
SHADOW_ORIGIN = (117, 71)
COLORS = {
    'coat': '793a38 98483d b25443 c9694e de815b',
    'lower': '683939 82403b 9b4a40 b65b47 c97455',
    'hair': '442831 592d37 713541 8a4248 a84e4d',
    'lock': '482a32 60323a 773940 96464a af544e',
    'mane_sheen': '59303a 713741 8b4148 a64d52 bc5b59',
    'muzzle': '754847 8c5550 a76b5e b97b69 cd9179',
    'hoof': '342e33 433939 574847 695651 80685b',
    'oxblood': '3c2932 503139 653b3a 804b40 975c49',
    'seat': '533833 69443b 875b49 a67555 bf9169',
    'binding': '634431 81573b a67449 c89460 d6a775',
    'hide': '453238 593c39 704a3e 895d4c a87758',
    'cloth': '284d50 346260 427671 588a7c 769c84',
    'brass': '79513d 9b7349 bc935a d5b070 ebcd8a',
}
COLORS = {k: np.array([list(bytes.fromhex(c)) for c in v.split()],np.uint8) for k,v in COLORS.items()}


def posture(pose):
    if pose < IDLE:
        a = tau * pose / IDLE
        return 'idle', a, .55*sin(a), .25*cos(a), .85*sin(a+.3)
    if pose < IDLE+WALK:
        a = tau*(pose-IDLE)/WALK
        return 'walk', a, .75*sin(2*a), 1.7+1.05*cos(2*a), -1+.95*sin(2*a+.4)
    a = tau*(pose-IDLE-WALK)/GALLOP
    return 'gallop', a, 1.6-2.3*cos(a-.9), 3.4+2.5*sin(a+.25), -3.1-1.75*cos(a-.45)


# Clockwise hoof wall viewed from above. The heel is narrower than the toe.
HOOF_WALL = np.array([(1,.40),(1,-.25),(.85,-.80),(.46,-.94),(0,-.84),
                      (-.46,-.94),(-.85,-.80),(-1,-.25),(-1,.40),(-.91,.80),
                      (-.65,1.0),(-.24,1.0),(.48,1.0),(.85,.87)])


def hoof(horse, coronet, lift, group):
    # Preserve the toe's flat front plane and both visible quarters in the small sprite.
    rings = []
    for z,lead,width,length in [(.03,0,.015,.015),(0,0,2.28,2.35),
                                 (-.42,.15,2.84,2.80),(-2.95,.69,3.30,3.47),
                                 (-3.47,.72,3.15,3.32),(-3.49,.72,.02,.02)]:
        ring = np.empty((14,3))
        ring[:,0]=width*HOOF_WALL[:,0]
        ring[:,1]=lead+length*HOOF_WALL[:,1]
        ring[:,2]=z
        rings.append(ring)
    pitch=-.43*lift/16
    rotation=np.array([[1,0,0],[0,cos(pitch),-sin(pitch)],[0,sin(pitch),cos(pitch)]])
    vertices=np.asarray(rings) @ rotation.T + coronet
    normals=unit(np.cross(np.roll(vertices,-1,axis=1)-np.roll(vertices,1,axis=1),
                          np.gradient(vertices,axis=0)))
    indices=np.arange(vertices.shape[0]*14).reshape(-1,14)
    a,b=indices[:-1],np.roll(indices[:-1],-1,axis=1)
    triangles=np.stack((a,b,a+14,b,b+14,a+14),axis=-1).reshape(-1,3)
    horse.parts.append((vertices.reshape(-1,3),normals.reshape(-1,3),triangles,'hoof',group))


def leg(horse, fore, side, gait, phase, bob, heading):
    shoulder = 16 if fore else -18
    x = side*(6.8 if fore else 7.6)
    foot_x = side*(9.1 if fore else 6.65)
    travel = side*2.2 if fore else (6.5 if side<0 else -2.7)
    lift = 0.0
    if gait != 'idle':
        walking = gait == 'walk'
        strike = ((.25 if fore else 0)+(.5 if side>0 else 0)) if walking else (
                  (5/12 if fore else 0)+(2/12 if side>0 else 0))
        t = (phase-strike)%1
        stance, stride, height = (.49,62,7.5) if walking else (.23,136,16)
        if t < stance:
            step = stance/2-t
        else:
            u = (t-stance)/(1-stance)
            step = -stance/2*cos(pi*u)
            lift = height*sin(pi*u)**1.55
        # Correct for map-depth foreshortening while a hoof is planted.
        angle = heading*pi/4
        travel = step*stride*(cos(angle)**2+sin(angle)**2/.6)
        foot_x += step*stride*sin(angle)*cos(angle)*(1-1/.6)
    y = shoulder + travel
    group = 10 + int(fore)*4 + int(side>0)*2
    upper = np.array([x,shoulder,32+bob])
    fetlock = np.array([foot_x,y-1.8,7.0+lift])
    joint = .42*upper + .58*fetlock
    joint[1] += (1 if fore else -1)*((1.4 if fore else 4.2)+lift*.57)
    joint[2] += 2.4
    if gait == 'idle':
        joint[:2] = fetlock[:2] + [0,.35 if fore else -1.6]
    elbow = .54*upper + .46*joint
    elbow[1] += -1.9 if fore else 4.3

    # Continuous coat from the full forearm (or gaskin) into the joint.
    # Keep the carpus broad in front; the point of a hock projects behind.
    crown = joint + np.array([0,.52 if fore else -1.05,.35])
    horse.loft([(*upper,4.35,5.2),(*elbow,3.65,4.05),
                (*(.26*elbow+.74*joint),2.15,2.4),
                (*(crown+[0,0,1.35]),2.57,2.65),(*crown,3.05,3.15),
                (*(joint+[0,0,-1.35]),2.7,2.55),
                (*(.76*joint+.24*fetlock),1.85,1.8)],'coat',group)
    # Long slim cannon, distinct fetlock, then a short pastern inclining to the toe.
    pastern = np.array([foot_x,y-.63,4.9+lift])
    coronet = np.array([foot_x,y+.52,3.65+lift])
    horse.loft([(*(.82*joint+.18*fetlock),1.94,1.9),
                (*(.56*joint+.44*fetlock),1.61,1.68),
                (*(.21*joint+.79*fetlock),1.52,1.62),
                (*(fetlock+[0,-.18,1.28]),2.29,2.33),
                (*(fetlock+[0,-.42,.18]),2.78,2.77),
                (*(fetlock+[0,-.27,-.92]),2.56,2.46),
                (*pastern,1.68,1.87),(*coronet,2.24,2.39),
                (*(coronet+[0,.18,-.53]),2.44,2.54)],'lower',group)

    hoof(horse,coronet,lift,group+1)


def oval_loop(horse, center, ry, rz, thickness, material, group):
    x,y,z = center
    points = [(x,y+ry*cos(t),z+rz*sin(t)) for t in np.linspace(0,tau,17)]
    horse.tube(points,[thickness]*len(points),material,group)


def tack(horse, bob):
    # Saddlecloth wraps down the flanks. Raised corners and paired trim follow its cut.
    # Rows run crosswise over the spine and turn down over the ribs.
    for length,width,drop,material in [(1,1,0,'brass'),(.94,1.014,1.0,'cloth')]:
        rows=[]
        for x,z,half_length,thickness in [
            (-13.65,29.5,10.9,.3),(-13.65,31.2,12.25,.55),(-13.0,35,13.0,.65),
            (-11.9,39.2,13.25,.75),(-9.2,42.35,13.3,.85),(-5.2,44,13.35,.85),
            (0,44.7,13.4,.8),(5.2,44,13.35,.85),(9.2,42.35,13.3,.85),
            (11.9,39.2,13.25,.75),(13,35,13,.65),(13.65,31.2,12.25,.55),
            (13.65,29.5,10.9,.3)]:
            rise = drop * (abs(x)/13.65)**2
            rows.append((x*width,-2.0,z+bob+rise-2.0*(1-abs(x)/13.65),half_length*length,thickness))
        horse.loft(rows,material,34,(0,1,0))
    # The broad skirts bear against the pad, leaving the woven border visible.
    for side in (-1,1):
        horse.loft([(side*5.5,-2,43.5+bob,10,1.5),(side*10.4,-2,42.1+bob,11.8,2.0),
                    (side*12.6,-1.7,39.9+bob,11.05,1.65),(side*13.7,-1.2,37.8+bob,9.5,1.20),
                    (side*14.05,-1.3,36.65+bob,7.25,.70)],'oxblood',35,(0,1,0))

    # Concave seat between two curved saddle bows. Both bows cross the back:
    # the far horn disappears behind the rider when seen from the side.
    horse.loft([(0,-14.7,43+bob,5.1,1.7),(0,-12,44.1+bob,9.7,2.5),
                (0,-7.5,43.6+bob,10.3,1.9),(0,-2.8,43.25+bob,9.2,1.55),
                (0,2.6,43.8+bob,8.7,1.8),(0,7,45.2+bob,7.5,2.1),
                (0,9.2,45.2+bob,5.3,1.55)],'seat',37)
    for rear in (True,False):
        y = -12.2 if rear else 7.9
        span = 10.2 if rear else 8.65
        rows=[]
        binding=[]
        for u in np.linspace(-1,1,13):
            arch=1-u*u
            dx=span*u
            cy=y+(-2.15 if rear else 1.6)*arch
            cz=44.25+bob+(4.55 if rear else 3.65)*arch
            rows.append((dx,cy,cz,1.0+1.1*arch,1.1+1.15*arch))
            binding.append((dx,cy+(-.45 if rear else .36),cz+1.05+arch))
        horse.loft(rows,'oxblood',42 if rear else 43,(0,1,0))
        horse.tube(binding,[.46+.18*(1-abs(u)) for u in np.linspace(-1,1,13)],'binding',44)
    # Embossed escutcheon centred on the rear face of the cantle.
    horse.egg((0,-16.28,48.8+bob),(2.25,.54,1.55),'brass',45)
    horse.egg((0,-16.78,48.92+bob),(.85,.22,.75),'oxblood',45)
    for side in (-1,1):
        # Rounded flaps, capped rivets and an open bronze stirrup with a flat tread.
        horse.loft([(side*10.3,.5,42.3+bob,4,1.45),(side*12.65,.5,40.35+bob,5.8,1.6),
                    (side*14.05,.25,37.9+bob,5.35,1.25),(side*14.62,-.3,36.0+bob,4.45,.85),
                    (side*14.8,-.5,35.25+bob,2.3,.55)],'hide',38,(0,1,0))
        for dy in (-3.1,3.0):
            horse.egg((side*14.95,dy,38.2+bob),(.62,.82,.82),'brass',45)
        horse.loft([(side*14.65,-.65,36.2+bob,1.35,.58),
                    (side*15.0,-.95,33.6+bob,1.24,.55),
                    (side*14.65,-1.5,30.6+bob,1.05,.55)],'oxblood',39,(0,1,0))
        horse.egg((side*15.38,-1.1,33.7+bob),(.44,1.4,.67),'brass',45)
        stirrup=[(side*14.8,y,z+bob) for y,z in
                 [(-1.5,31.2),(-3.1,30.3),(-4.05,27.6),(-3.75,27.1),
                  (.8,27.1),(1.1,27.6),(.15,30.3),(-1.5,31.2)]]
        horse.tube(stirrup,[.56,.56,.68,.8,.8,.68,.56,.56],'brass',40)



def mane(horse, hy, hz, bob, gait, phase):
    # The crest extends from the poll to the stationary withers. The long
    # side of the mane falls to +X, as in the retained front reference.
    horse.loft([(-.6,hy-.4,hz+5.1,2.5,2.0),(-.25,hy-3.5,hz+6.7,3.6,3.2),
                (.35,hy-7.6,hz+6.0,4.35,3.7),(1.0,hy-13.1,hz+3.2,4.5,3.5),
                (1.8,hy-18.4,hz-.9,4.4,3.2),(2.2,8.5,49+bob,3.3,2.8),
                (2.1,6.7,46.3+bob,1.2,.9)],'hair',55)
    wind = {'idle':0.0, 'walk':.20, 'gallop':1.0}[gait]
    # Four overlapping waves, each with a weighted belly and an upturned end.
    # Offsets are relative to the ear and withers so the roots track the neck;
    # only the free lengths follow the delayed head motion and speed.
    locks = [
        (.03, 9.1, 15.2, 2.9, 2.85),
        (.27,14.45,17.8, 5.4, 3.65),
        (.56,12.15,16.1, 7.95, 3.65),
        (.82,10.65,11.0,10.7, 3.1),
    ]
    for i,(t,spread,length,drop,width) in enumerate(locks):
        y=(hy-2.6)*(1-t)+8.6*t
        z=(hz+5.8)*(1-t)+(49.4+bob)*t
        curl = sin(phase-.76-i*.46)
        tip_y = y-length-4.65*wind-(.45+1.0*wind)*curl
        tip_z = z-drop+wind*(1.45+.50*i)+(.45+wind)*curl
        tip_x = spread+.55*curl-1.75*wind
        rows=[(.6,y+1.0,z-.65,2.15,1.7),(2.0,y-.3,z+.1,width*.90,2.65),
              (4.15,y-2.0,z-1.2,width,3.15),(6.2,y-4.1,z-3.15,width*1.05,2.85),
              (.74*tip_x,.55*y+.45*tip_y,.40*z+.60*tip_z-.8,width*.92,2.2),
              (.92*tip_x,.23*y+.77*tip_y,tip_z-1.40,width*.53,1.40),
              (.98*tip_x,.085*y+.915*tip_y,tip_z-.52,width*.28,.76),
              (tip_x,tip_y,tip_z+.50,.23,.22)]
        horse.loft(rows,'lock' if i in (0,2) else 'hair',70+i,(0,0,1))
        if i in (1,3):
            # A broken wine-coloured ridge traces the fold on the exposed side.
            horse.loft([(4.45,y-1.25,z+.60,.18,.22),
                        (6.35,y-3.7,z-1.05,.64,.58),
                        (.74*tip_x+1.25,.55*y+.45*tip_y,.40*z+.60*tip_z+.18,.60,.65),
                        (.88*tip_x+.70,.29*y+.71*tip_y,tip_z-.45,.12,.14)],
                       'mane_sheen',70+i,(0,0,1))
    # A smaller sweep on the other side breaks the poll silhouette in profile.
    horse.loft([(-1.4,hy-2.8,hz+5.25,1.25,1.0),(-2.4,hy-4.5,hz+6.5,2.15,2.35),
                (-3.0,hy-7.1,hz+5.95,2.35,2.55),(-3.55,hy-10.0,hz+4.4,2.0,1.75),
                (-4.0,hy-12.5-2*wind,hz+4.0+wind,.18,.18)],'hair',74,(0,0,1))
    # Parted fringe: one broad S-shaped lock comes forward between the ears
    # and sweeps across the forehead; its shorter neighbour leaves the eye clear.
    flick=.38*sin(phase-.35)
    horse.loft([(1.75,hy-4.8,hz+5.0,2.1,1.45),(1.55,hy-2.55,hz+7.1,3.05,2.15),
                (.7,hy+.15,hz+7.4,3.4,2.08),(-.65,hy+2.65,hz+6.15,3.05,1.85),
                (-1.85,hy+5.45,hz+4.0,2.3,1.50),
                (-2.45+flick*.35,hy+7.3,hz+2.2,1.4,1.02),
                (-2.0+flick,hy+9.0,hz+.35,.12,.19)],'lock',75)
    horse.loft([(1.8,hy-2.8,hz+5.8,1.6,1.2),(2.4,hy-.3,hz+6.7,2.1,1.45),
                (2.95,hy+2.25,hz+5.3,1.95,1.45),(2.65,hy+4.65,hz+3.65,1.25,1.05),
                (1.6+flick*.4,hy+6.55,hz+2.5,.1,.16)],'hair',76)
    horse.loft([(.82,hy-2.7,hz+8.35,.25,.26),(.42,hy-.5,hz+9.18,1.02,.54),
                (-.62,hy+1.48,hz+8.28,1.0,.59),(-1.55,hy+3.55,hz+6.15,.65,.44),
                (-2.12,hy+4.9,hz+4.92,.14,.18)],'mane_sheen',75)



def sculpt(pose, heading):
    gait,a,bob,reach,nod = posture(pose)
    horse = Model()
    for fore in (False,True):
        for side in (-1,1):
            leg(horse,fore,side,gait,a/tau,bob,heading)
    horse.loft([(0,-29.4,33+bob,.3,1),(0,-27,34+bob,7.7,8.3),(0,-22,34.7+bob,11.5,10.5),
                (0,-14,34.6+bob,12,10.6),(0,-6,33.8+bob,11.8,9.9),(0,3,33.7+bob,12.1,10.5),
                (0,12,34.4+bob,11.4,11.5),(0,18,35.5+bob,9.9,11.6),
                (0,22,36.4+bob,6.8,9.2),(0,24,36.8+bob,.3,1)],'coat',20)
    for side in (-1,1):
        horse.egg((side*6.75,-18.9,31+bob),(5.9,8.6,10.1),'coat',20)
        horse.egg((side*6,14.3,32.7+bob),(5.5,6.6,10.5),'coat',20)
    # Arched neck: broad shoulder attachment blending into a narrow throat latch.
    hy,hz = 28+reach,57.5+bob+nod
    horse.loft([(0,11,34+bob,8.7,9),(0,15,40+bob,9.1,10.1),(0,17+reach*.3,47+bob,7.7,9.2),
                (0,20+reach*.6,52.4+bob+nod*.5,5.95,7),(0,hy-3.3,hz-.5,5,5.9),
                (0,hy,hz+1,3.8,3.7)],'coat',20)
    # Long, weighted tail with a root, a broad flowing middle and separated ends.
    moving = gait == 'gallop'
    swing = (2.7 if moving else 3.1)*sin(a-.7)
    stream = (12+3*sin(a-.5)) if moving else (2 if gait=='walk' else 0)
    for k in (0,-1,1):
        horse.loft([(k*.75,-25,39+bob,2.2,2.4),(k*1.1,-29.8,38.4+bob,3.1,3.3),
                    (k*1.4+swing*.24,-33-stream*.25,32+bob,3.9,4.4),
                    (k*1.8+swing*.58,-34.1-stream*.6,23+stream*.45+bob,3.9,4),
                    (k*1.8+swing,-37-stream*.9,15+stream*.67+abs(k)*1.1+bob,2.8,3.1),
                    (k*2+swing*1.3,-42-stream+1.9*k,10.5+stream*.85+2.2*k+bob,.15,.25)],
                   'hair' if k==0 else 'lock',25)
    tack(horse,bob)
    horse.loft([(0,hy-6,hz+1,2.4,3),(0,hy-3.8,hz+1.5,5.5,6.6),(0,hy,hz,6.3,7.0),
                (0,hy+3.4,hz-1.0,5.6,6.65),(0,hy+7.4,hz-2.8,4.2,4.8),
                (0,hy+10.8,hz-5.3,3.7,3.3),(0,hy+13,hz-6.8,3.3,2.8)],'coat',50)
    horse.loft([(0,hy+10.9,hz-5.9,3.5,2.9),(0,hy+12.4,hz-6.4,4.0,3.25),
                (0,hy+14.9,hz-7.15,3.6,2.75),(0,hy+16,hz-7.6,2.8,1.9),
                (0,hy+16.45,hz-7.6,.2,.25)],'muzzle',51)
    for side in (-1,1):
        flick = (1.6 if side<0 else -.5)*cos(a) if gait=='idle' else .6*sin(a)
        x = side*3.55
        horse.loft([(x,hy-2,hz+4,2.2,2.5),(x+side*.25,hy-2.1,hz+7,2.14,2.1),
                    (x+side*.7,hy-2.7+flick*.4,hz+10,1.65,1.5),
                    (x+side*1.5,hy-2.4+flick,hz+13,.12,.18)],'coat',53)
        horse.loft([(x,hy-.4,hz+6,.48,.24),(x+side*.4,hy-.35,hz+8.2,1.13,.6),
                    (x+side*1.1,hy-1.9+flick*.77,hz+11.7,.13,.13)],'lower',54)
    mane(horse,hy,hz,bob,gait,a)
    for side in (-1,1):
        cheek = (side*4.0,hy+10.8,hz-5.4)
        horse.tube([(side*3.75,hy-3,hz+5.4),(side*5.8,hy-1.4,hz+.45),
                    (side*5.9,hy+2.1,hz-2.65),cheek],[.71,.75,.73,.75],'hide',56)
        horse.tube([cheek,(side*3.1,hy+10.45,hz-3.05),(0,hy+10.2,hz-1.7)],
                   [.76,.78,.82],'hide',56)
        oval_loop(horse,cheek,1.13,1.43,.48,'brass',57)
        horse.tube([cheek,(side*6,hy+7.8,hz-9.4),(side*8.8,hy-1,42.8+bob+nod*.44),
                    (side*8.1,15.1,42+bob),(side*6.8,6.8,46+bob)],
                   [.55,.59,.62,.64,.55],'hide',58)
    return horse,(hy,hz)


def paint_face(color,owner,world,center,blink):
    hy,hz = center
    x,y,z = world.T
    face = owner.ravel()==50
    # Paint an almond into the actual visible cheek. Its eyelid tapers into both corners.
    u = (y-hy-2.35)/2.55
    v = (z-hz-1.67)/1.46 + .30*u
    opening = face & (abs(x)>3.1) & (abs(u)**1.6 + abs(v)**1.32 < 1)
    flat = color.reshape(-1,4)
    if blink:
        flat[opening & (abs(v-.19*(1-u*u))<.26),:3] = (66,40,39)
    else:
        flat[opening,:3] = (48,36,36)
        flat[opening & (v<-.27),:3] = (99,63,46)
        for side in (-1,1):
            candidates=np.flatnonzero(opening & (x*side>0) & (abs(u)<.54) & (abs(v)<.53))
            if len(candidates)>3:
                i=candidates[np.argmin((u[candidates]-.14)**2+(v[candidates]-.22)**2)]
                flat[i,:3]=(179,134,100)
    nostril = (owner.ravel()==51) & (((y-hy-14.5)/1.39)**2+((z-hz+6.38)/1.13)**2<1) & (abs(x)>2.45)
    flat[nostril,:3]=(77,48,48)


def tooling(color, owner, world, bob):
    """Pressed channels follow the cut of the leather, underneath the bows and rivets."""
    x,y,z = world.T
    ids = owner.ravel()
    flat = color.reshape(-1,4)
    # Paired seams around the inset seat pad. Leave the centre of the seat quiet.
    seat = (ids==37) & (z>43.9+bob)
    curve = (x/8.05)**2 + ((y+2.7)/10.25)**4
    groove = seat & (abs(curve-1.00)<.11)
    lip = seat & (abs(curve-.82)<.057)
    flat[groove,:3]=(flat[groove,:3]*[.73,.70,.73]).astype(np.uint8)
    flat[lip,:3]=(flat[lip,:3]*.78+[48,34,24]).astype(np.uint8)
    # Scalloped welt at the lower edge of each rounded flap; the central
    # rosette is stamped into the leather above the stirrup strap.
    flap = ids==38
    height = z-bob
    welt = height-(35.95+.076*(y+.45)**2)
    line = flap & (abs(welt)<.28)
    flat[line,:3]=(flat[line,:3]*.62).astype(np.uint8)
    cy=(y+.4)/2.15
    cz=(height-38.65)/1.68
    radius=np.hypot(cy,cz)
    bevel=flap & (abs(radius-1)<.18)
    flat[bevel,:3]=(flat[bevel,:3]*.7+[45,28,16]).astype(np.uint8)
    stamp=flap & (abs(cy)+abs(cz)<.64)
    flat[stamp,:3]=(183,133,76)


def weave_border(color, owner, world, bob):
    # A continuous gold key band turns down at the cut corners. Two narrow
    # lines leave a dark-teal margin. The leather flaps occlude it naturally.
    x,y,z = world.T
    panel = (owner.ravel()==34) & (abs(x)>12.6)
    y = abs(y+2.0)
    hem = z-bob-30.9 - .08*np.maximum(0,y-5)**2
    flat=color.reshape(-1,4)
    flat[panel & (hem>=0) & (hem<.72),:3] = (191,149,83)
    flat[panel & (hem>=.72) & (hem<1.20),:3] = (54,89,82)
    # Woven stepped lozenges stay within the silk; pairs show beside the strap.
    diamond=abs((y+1.45)%5.8-2.9)/2.2 + abs(hem-2.6)/1.38
    flat[panel & (diamond>.55) & (diamond<1.08),:3] = (169,143,85)


def frame(pose,heading):
    horse,center = sculpt(pose,heading)
    color,owner,depth,basis = surfaces(horse,heading,SIZE,ORIGIN,COLORS)
    yy,xx=np.indices(owner.shape)
    sx,sy=(xx+.5-ORIGIN[0])/2,(yy+.5-ORIGIN[1])/2
    world = np.column_stack([sx.ravel(),sy.ravel(),depth.ravel()]) @ basis
    paint_face(color,owner,world,center,pose==6)
    bob = posture(pose)[2]
    tooling(color,owner,world,bob)
    weave_border(color,owner,world,bob)
    alpha = Image.fromarray(color[:,:,3])
    edge=(owner!=0)&(np.asarray(alpha.filter(ImageFilter.MinFilter(3)))==0)
    seam=np.zeros_like(edge)
    for axis in (0,1):
        for step in (-1,1):
            adjacent=np.roll(owner,step,axis)
            seam |= (owner!=0)&(adjacent!=0)&(owner!=adjacent)&(depth>np.roll(depth,step,axis)+1.65)
    color[seam & ~edge,:3]=(color[seam & ~edge,:3]*[.80,.77,.74]).astype(np.uint8)
    color[edge,:3]=(color[edge,:3]*.25+[45,29,31]).astype(np.uint8)
    cover = (owner!=0) & (.6*sy+.8*depth > -3*basis[0,0]+1.5) & (abs(sx)<18) & (sy < -24)
    cast=ground_shadow(horse,heading,SHADOW,SHADOW_ORIGIN,posture(pose)[2],('hoof',))
    for img,size in [(cast,SHADOW),(alpha,SIZE)]:
        l,t,r,b=img.getbbox()
        assert l>0 and t>0 and r<size[0] and b<size[1],(pose,heading,img.getbbox(),size)
    return Image.fromarray(color),Image.fromarray(cover),cast


def bake():
    width,height=SIZE
    sheet=Image.new('RGBA',(width*BANK,height*16))
    overlaps=Image.new('1',sheet.size)
    sw,sh=(n//2 for n in SHADOW)
    shadows=Image.new('L',(sw*BANK,sh*16))
    for pose in range(IDLE+WALK+GALLOP):
        for heading in range(8):
            image,cover,cast=frame(pose,heading)
            col,row=pose%BANK,heading+8*(pose//BANK)
            offset=(col*width,row*height)
            sheet.paste(image,offset)
            overlaps.paste(cover,offset)
            shadows.paste(cast.resize((sw,sh),Image.Resampling.BOX),(col*sw,row*sh))
        print('pose',pose,flush=True)
    pal=sheet.convert('RGB').quantize(colors=127,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    indices=np.asarray(pal).copy()+1
    indices[np.asarray(sheet.getchannel('A'))==0]=0
    indices[np.asarray(overlaps)] |= 128
    Image.fromarray(indices).save(HERE/'coat.png',optimize=True)
    swatches=Image.new('RGBA',(128,1))
    colors=pal.getpalette()
    for i in range(0,len(colors),3):
        swatches.putpixel((1+i//3,0),(*colors[i:i+3],255))
    swatches.save(HERE/'palette.png')
    shadow=Image.new('LA',shadows.size,(255,0))
    shadow.putalpha(shadows)
    shadow.save(HERE/'shadow.png',optimize=True)


if __name__=='__main__':
    bake()
