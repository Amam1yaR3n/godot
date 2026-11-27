"""Three-wheel passenger cycle, with an arched striped canopy over the rear bench."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, bake, panel
from beach_cruiser.draw import RUBBER, SADDLE, hoops
from draw_beach import chain, tube
from driver_art import bake_rider

GREEN = ("#50644e","#708161","#8fa183")
CUSHION = ("#884f51","#aa6a65","#c88c7c")
CORAL = ("#aa665a","#d08a78","#e5a38d")
CREAM = ("#bba68c","#e2cbaa","#f0dfbd")
BRASS = ("#876c46","#ac905d","#d2b57a")
INKS = {"#424f42":GREEN,"#704442":CUSHION,"#885047":CORAL,"#887961":CREAM}
GRIP = (6.2,12.5,24.2)
WHEELS = (0,(-17,22),7.5,2)


def pedicab(phase=0):
    m=Model()
    hoops(m,22,phase)
    wheel=Model()
    hoops(wheel,-17,phase)
    for s in (-1,1):
        for pts,mat in wheel.faces:
            m.face([(x+s*13.7,y,z) for x,y,z in pts],mat)
        chain(m,[(s*12.5,-17,7.5),(s*9,-5,8.2),(0,7.2,7.5),(s*1.25,22,7.5)],.7,GREEN)
        tube(m,(s*1.4,22,7.5),(0,17.2,21),.65,GREEN)
        tube(m,(0,16.5,23),(s*GRIP[0],*GRIP[1:]),.72,STEEL)
        a=phase if s>0 else phase+pi
        pedal=(s*2.4,7.2+3*cos(a),7.5+3*sin(a))
        tube(m,(s*2,7.2,7.5),pedal,.43,STEEL)
        m.box(pedal[0]-1.1,pedal[1]-.7,pedal[2]-.35,2.2,1.4,.7,DARK)
        for y in (-24,-6):
            tube(m,(s*11.7,y,11.5),(s*12,y,36),.67,BRASS)
        m.box(s*11.1-.8,-24,12,1.6,16,6.2,GREEN)
        m.box(s*13.2-1.6,-7,7,3.2,6,1.1,STEEL)
        m.box(s*9-1.1,-26.1,10.5,2.2,1,1.8,TAIL)
        m.box(s*5.3-5.05,-22.8,13.2,10.1,9.6,2.6,CUSHION)
        m.box(s*5.3-5.05,-24,15.5,10.1,2.4,7,CUSHION)
    tube(m,(0,6,20.7),(0,7.2,7.5),.72,GREEN)
    tube(m,(0,7.2,9),(0,17.2,19.2),.7,GREEN)
    m.box(-2.5,2.8,20.1,5,5.6,1.8,SADDLE)
    m.box(-11.8,-25.5,8.9,23.6,23,2,GREEN)
    m.box(-11,-25.5,10.9,22,13,2.5,GREEN)
    # Each longitudinal stripe follows the curved section, including the valance.
    xs=[-14,-10,-6,-2,2,6,10,14]
    def roof_z(x):
        return 39.3-3.5*(abs(x)/14)**2
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        mat=CORAL if i%2==0 else CREAM
        za,zb=roof_z(a),roof_z(b)
        m.face([(a,-27,za),(b,-27,zb),(b,-3.8,zb),(a,-3.8,za)],mat)
        for y in (-27,-3.8):
            m.face([(a,y,za),(b,y,zb),(b,y,zb-1),((a+b)/2,y,(za+zb)/2-2.7),(a,y,za-1)],mat)
    m.cylinder((0,18.6,20),1.45,1.45,1.8,"y",STEEL,12)
    m.cylinder((0,20.3,20),1.12,1.12,.5,"y",BULB,12)
    return m


if __name__ == "__main__":
    bake(HERE,"Pedicab",pedicab(),size=(98,112),wheels=WHEELS,lamp=(0,20.8,20),
         footprint=[(-27,-11),(-22,-15),(-6,-15),(7,-5),(30,-2),(30,2),(7,5),(-6,15),(-22,15),(-27,11)],
         door=(22,6),handling=dict(drive_speed=127,acceleration=174,braking=402,turn_speed=127,
         single_headlamp="true",combustion_engine="false",enclosed_doors="false"),
         inks=INKS,density=2,pose_model=pedicab,rubber=RUBBER,driver_scene="PedicabRider.tscn")
    poses=[(7+2*sin(tau*i/12)**2,.85*sin(tau*i/12)) for i in range(12)]
    bake_rider(HERE,pedicab(),INKS,seat=(0,5.3,21.9),grip=GRIP,poses=poses,
               half_width=44,above_anchor=108,sheet="pedaling.png")
