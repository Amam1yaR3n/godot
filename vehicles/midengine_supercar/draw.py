"""Native 2× artwork for the orange mid-engine coupe. Dimensions stay in map pixels."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, Model, road_vehicle
from parked_vehicles import tube

PAINT = ("#a95832","#d57b3e","#f5ab61")
FLANK = ("#8e4a31","#b76036","#dc8546")
RIDGE = ("#b9693c","#e4924e","#ffc47b")
CARBON = ("#252b31","#363b41","#515457")
GLASS = ("#293e45","#425a62","#6e8589")
RUBBER = ("#292c32","#393a3c","#494747")
ALLOY = ("#6b6864","#ada99c","#d3c9b2")
WHEELS = (18,(-25,24),7.4,4.4)

# Longitudinal sections: width and elevations of the centre, hood valley, fender crown and shoulder.
SECTIONS = [(-39.2,16.4,15.3,15.4,15.1,13.1),(-34,19.4,17.2,17.4,17.8,15.0),
            (-24,20.2,18.8,18.0,19.4,16.0),(-13,19.1,17.7,16.7,18.0,14.7),
            (-4,17.6,16.3,15.6,15.6,13.5),(10,17.6,15.9,15.5,15.8,13.2),
            (21.5,19.1,15.6,14.8,17.0,14.0),(29,19.1,13.3,12.6,16.4,13.0),
            (35,17.9,11.7,11.3,14.2,11.7),(39.4,14.4,10.8,10.5,11.6,10.3)]
BANDS = (0,.52,.81,1)


def interpolate(a,b,f):
    return a+(b-a)*f


def top(u, y, lift=0):
    for a,b in zip(SECTIONS,SECTIONS[1:]):
        if a[0] <= y <= b[0]:
            t = (y-a[0])/(b[0]-a[0])
            width, *levels = [interpolate(i,j,t) for i,j in zip(a[1:],b[1:])]
            for k in range(3):
                if abs(u) <= BANDS[k+1]:
                    f = (abs(u)-BANDS[k])/(BANDS[k+1]-BANDS[k])
                    return (u*width,y,interpolate(levels[k],levels[k+1],f)+lift)
    raise ValueError((u,y))


def mirrored(m, side, points, material):
    m.face([(side*x,y,z) for x,y,z in points],material)


def shell(m):
    for a,b in zip(SECTIONS,SECTIONS[1:]):
        y,y2 = a[0],b[0]
        for s in (-1,1):
            for i,mat in enumerate((PAINT,RIDGE,FLANK)):
                u,v = BANDS[i:i+2]
                m.face([top(s*u,y),top(s*v,y),top(s*v,y2),top(s*u,y2)],mat)
            w,w2 = a[1],b[1]
            mirrored(m,s,[(w,y,a[-1]),(w2,y2,b[-1]),(w2-.45,y2,7),(w-.45,y,7)],PAINT)
            mirrored(m,s,[(w-.45,y,7),(w2-.45,y2,7),(w2-1.4,y2,4.9),(w-1.4,y,4.9)],FLANK)
            mirrored(m,s,[(w-.8,y,5.8),(w2-.8,y2,5.8),(w2-.3,y2,3.8),(w-.3,y,3.8)],CARBON)
    for sec in (SECTIONS[0],SECTIONS[-1]):
        y,w,*_ = sec
        for s in (-1,1):
            for u,v in zip(BANDS,BANDS[1:]):
                m.face([top(s*u,y),top(s*v,y),(s*v*w,y,5),(s*u*w,y,5)],FLANK)
    for s in (-1,1):
        # A broad recessed headlamp pocket, an angular daytime blade and a separate projector.
        def hood(points,color,lift):
            m.face([top(s*u,y,lift) for u,y in points],color)
        # Each dark housing wraps the fender. Overlapping facets follow the crease;
        # a single flat quad here would sink through the raised arch in diagonal views.
        hood([(.44,37.4),(.70,31.8),(.86,29.9),(.79,35.8)],"#302f32",1.05)
        hood([(.70,31.8),(.93,27.5),(.97,30.8),(.89,34.7),(.79,35.8)],"#302f32",1.15)
        hood([(.53,36.45),(.71,32.9),(.84,31.0),(.78,34.5)],BULB,1.55)
        hood([(.77,34.5),(.88,32.0),(.93,28.9),(.92,32.6),(.85,34.2)],BULB,1.65)
        hood([(.48,37.5),(.54,37.3),(.79,35.9),(.81,35.5)],"#a47857",1.25)
        # Hood pressing, inset behind the lamp pocket, and a thin body-color nose bridge.
        hood([(.23,38.4),(.29,38.1),(.63,23.3),(.58,23.7)],"#bd6e3c",.65)
        hood([(.29,37.7),(.32,37.3),(.61,24.7),(.59,25)],"#ffc077",.8)
        # Real dark corner grilles, vertical aero teeth and a continuous thin splitter.
        mirrored(m,s,[(6.4,39.65,5.0),(8.5,39.65,9.4),(14.3,39.65,10.0),
                      (16.9,36.9,10.0),(16.0,38.2,5.4)],"#282d31")
        mirrored(m,s,[(5.8,40.1,4.6),(7.3,40.0,7.5),(8.3,39.9,7.9),
                      (7.2,40.3,4.7)],"#656260")
        mirrored(m,s,[(0,40,4.7),(13.8,40,4.7),(17.5,36.3,5.0),
                      (16.8,38.0,3.6),(12.8,40.8,3.5),(0,40.8,3.55)],CARBON)


def cockpit(m):
    # The windshield meets the scuttle in a shallow V; its sides converge towards the small roof.
    lower=[(-14.4,15.5,16.0),(-9.4,21.8,16.2),(0,23.1,16),(9.4,21.8,16.2),(14.4,15.5,16)]
    upper=[(-9.8,3.0,23.5),(-8.2,6.1,24.8),(0,7.0,25),(8.2,6.1,24.8),(9.8,3.0,23.5)]
    for i,mat in enumerate(("#41555a","#698184","#60787b","#41555a")):
        m.face([lower[i],lower[i+1],upper[i+1],upper[i]],mat)
    m.face([(-7.7,19.8,17.3),(-5.9,20.2,17.4),(1.6,8.5,24.4),(-.3,8.6,24.4)],"#91a4a0")
    for a,b in zip(lower,lower[1:]):
        tube(m,a,b,.48,"#303f43",sides=6)
    m.face([*upper,(9,-6.6,24.6),(6.5,-9.8,24.1),(-6.5,-9.8,24.1),(-9,-6.6,24.6)],PAINT)
    m.face([(-8.2,-5.5,24.95),(-7.8,2.7,25.15),(-4,3.3,25.25),(-5.7,2.4,25.25),
            (-6.7,-5.8,24.95)],"#ffc381")
    # Interior is barely discernible through the tinted windshield.
    m.face([(-2.6,8.8,24.05),(2.5,8.8,24.05),(2.0,9.8,23.6),(-2,9.8,23.6)],"#3b5057")
    for s in (-1,1):
        glass=[(14.5,15.6,16.1),(9.9,3.1,23.5),(9,-6.5,24.6),
               (12,-12.5,20.3),(14.3,-10.4,17.3)]
        mirrored(m,s,glass,"#354a52")
        mirrored(m,s,[(14.3,12.9,16.8),(10.3,3.0,23.2),(9.4,-4.8,23.8),
                      (10.8,-5.7,22.4),(12.7,3.9,19.6)],"#5e7880")
        tube(m,(s*14.2,-10.4,17.55),(s*14.6,15.4,16.2),.38,"#303d41",sides=6)
        mirrored(m,s,[(13.7,11.2,18.5),(12.3,6.6,21.1),(11.0,1.1,23),
                      (12.8,5.4,20.2)],"#819698")
        # Rear quarter glass is framed by a thick, orange flying buttress.
        mirrored(m,s,[(9,-6.5,24.6),(6.5,-9.8,24.1),(9.7,-25.7,19.0),
                      (15.4,-16.3,18.3),(12,-12.5,20.3)],RIDGE)
        tube(m,(s*14.4,15.5,16.1),(s*9.8,3,23.5),.56,"#303b40",sides=6)
        tube(m,(s*14.6,12,16),(s*18,12,18.8),.65,CARBON,sides=6)
        mirrored(m,s,[(16.7,10.3,19.3),(20.2,10.9,19.5),(20.8,13,18.8),
                      (17.5,13.6,18.7)],RIDGE)
        mirrored(m,s,[(16.7,10.3,19.3),(20.2,10.9,19.5),(20.2,10.9,18.0),
                      (17.2,10.3,17.8)],CARBON)


def engine_bay(m):
    def deck(x,y,dz=0):
        return (x,y,17.1+(y+34)*.245+dz)
    m.face([deck(x,y) for x,y in [(-9,-35),(9,-35),(10.3,-12),(-10.3,-12)]],"#292e32")
    # Each louver has a dark throat and a lighter lip with a visible gap to the next blade.
    for y in (-32,-27.6,-23.2,-18.8,-14.4):
        w=8.25+(y+32)*.046
        m.face([deck(-w,y-.7,.08),deck(w,y-.7,.08),deck(w-.55,y+1.55,1.0),
                deck(-w+.55,y+1.55,1.0)],"#596064")
        m.face([deck(-w+.55,y+1.55,1),deck(w-.55,y+1.55,1),
                deck(w-.55,y+1.55,.18),deck(-w+.55,y+1.55,.18)],"#92918b")
    for s in (-1,1):
        mirrored(m,s,[(20.15,-16.6,17),(18.85,-4.7,13.5),(18.45,-8.5,7.2),
                      (19.9,-16,8.6)],"#272e32")
        mirrored(m,s,[(19.97,-16.2,16.8),(18.9,-4.5,13.6),(18.55,-3,14.6),
                      (19.9,-11.5,17.6)],RIDGE)
        mirrored(m,s,[(18.5,-7.9,7.4),(18.1,7,8.2),(18.6,14.2,11.4),
                      (18.2,9.5,7.4),(18.5,-7.9,6)],"#a15b39")
        # Door shut line curves into the sill; a flush bright pull sits under the glass.
        for a,b in [((17.9,12.8,14.6),(18.1,12.2,10.0)),
                    ((18.1,12.2,10.0),(18.2,8.8,8.8)),
                    ((18.2,8.8,8.8),(18.8,-4.3,7.8))]:
            tube(m,(s*a[0],a[1],a[2]),(s*b[0],b[1],b[2]),.32,"#935631",sides=5)
        m.box(s*18.0-.45,-3.6,14.3,.9,3.1,.8,"#eab17a")
        for y in (-13.6,-11.6):
            mirrored(m,s,[(19.95,y,13.1),(19.81,y+1,13.4),(19.65,y+.9,9.3),
                          (19.72,y+.2,9.3)],"#565857")
        m.box(s*11.5-5.2,-39.6,10.9,10.4,.75,2.9,CARBON)
        m.box(s*11.5-4.9,-39.95,12.1,9.8,.45,1.0,"#f38a68")
        m.box(s*15.1-.85,-39.9,11.1,1.7,.5,2.0,"#df6048")
    m.box(-10.9,-40.0,5,21.8,1.1,5.2,CARBON)
    for x in (-9,-5.5,0,5.5,9):
        m.box(x-.52,-40.8,3.5,1.04,3.2,3.8,"#32363a")
    for x in (-3,3):
        m.cylinder((x,-40.55,8.6),1.75,1.75,1.05,"y",ALLOY,8)
        m.cylinder((x,-40.8,8.6),1.15,1.15,.32,"y","#252a2e",8)


def wheel(m,side,y,phase):
    r = 7.4
    outside = side*20.65
    m.cylinder((side*18-2.3,y,r),r,r,4.6,"x",RUBBER,24)
    def disc(offset,radius,material):
        # Cylinder axis points east, including for the wheel on the west.
        x = outside+side*offset
        m.cylinder((min(x,x+side*.25),y,r),radius,radius,.25,"x",material,24)
    disc(.02,5.7,ALLOY)
    disc(.32,4.75,"#30363a")
    caliper_x = outside+side*.61
    m.face([(caliper_x,y+dy,r+dz) for dy,dz in [(2.6,-2.9),(4,-2.1),(4,1.8),(3,2.8),(2.5,1.6)]],
           "#d08c54")
    for i in range(5):
        a = phase + tau*i/5
        verts=[(outside+side*.72,y+rr*cos(a+da),r+rr*sin(a+da))
               for rr,da in [(1.1,-.33),(5.05,-.07),(5.1,.17),(2.2,.38)]]
        m.face(verts,ALLOY)
    disc(.85,1.3,"#dbb786")
    for i in range(8):
        a,b = i*pi/8,(i+1)*pi/8
        def arch(angle,radius):
            return side*20.5,y+radius*cos(angle),r+radius*sin(angle)
        m.face([arch(a,7.6),arch(a,8.55),arch(b,8.55),arch(b,7.6)],
               "#de8c4d" if i<6 else "#ba703f")


def supercar(phase=0):
    m=Model()
    shell(m)
    cockpit(m)
    engine_bay(m)
    for side in (-1,1):
        for axle in WHEELS[1]:
            wheel(m,side,axle,phase)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"MidengineSupercar",supercar(),WHEELS,half_width=20,rear=-41,front=40,
                 lamp=(14,34,12.5),door_y=3,speed=388,acceleration=590,brake=785,turn=136,
                 inks={"#784936":PAINT+FLANK+RIDGE,"#2e393e":GLASS,"#333639":CARBON,
                       "#26292c":RUBBER,"#514f4d":ALLOY},density=2,compact_rolling=True,pose_model=supercar,rubber=RUBBER)
