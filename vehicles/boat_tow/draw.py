"""The existing slipway trailer carries a clinker-blue dinghy and visible outboard."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import DARK, STEEL, Model
from trailer_art import attach_trailer,bake_trailer
from parked_vehicles import IVORY,trailer,tube

HULL=("#567e8b","#78a2aa","#a0bbba")
LINER=("#b5a891","#d5c6ad","#e7deca")
WOOD=("#9b724f","#bd9164","#d8ac7d")
STRAP=("#a27c43","#c9a05c","#dfb976")
MOTOR=("#4b5559","#657073","#88918e")


def boat():
    m=Model()
    # Shift the map prop so its actual axle becomes the articulated pivot.
    for pts,mat in trailer(fixed_tongue=False).faces:
        m.face([(x,y+12,z) for x,y,z in pts],mat)
    plan=[(-10.7,-26),(10.7,-26),(12.8,-17),(13.4,-2),(12.3,9),
          (9.4,18),(5.1,25.4),(0,30),(-5.1,25.4),(-9.4,18),
          (-12.3,9),(-13.4,-2),(-12.8,-17)]
    def ring(width,length,z):
        return [(x*width,y*length,z+max(0,y-15)*.13) for x,y in plan]
    bottom=ring(.51,.85,14.1)
    outer=ring(1,1,25.4)
    lip=ring(1.015,1.01,27)
    inner=ring(.87,.95,26.8)
    floor=ring(.57,.81,16.5)
    m.face(floor,LINER)
    for low,hi,mat in [(bottom,outer,HULL),(outer,lip,IVORY),(lip,inner,IVORY),(inner,floor,LINER)]:
        for i in range(len(low)):
            j=(i+1)%len(low)
            m.face([low[i],low[j],hi[j],hi[i]],mat)
    for y,w in [(-12.3,11.3),(8,10.4)]:
        m.box(-w,y,24.1,2*w,3.8,1.65,WOOD)
    for y,width in [(-15.8,12.85),(10.7,11.7)]:
        for s in (-1,1):
            m.face([(s*12,y,9),(s*12,y+1.65,9),(s*width,y+1.65,27.2),(s*width,y,27.2)],STRAP)
        m.box(-width,y,27.1,width*2,1.65,.6,STRAP)
    m.box(-2.6,-29.4,21,5.2,4,3,STEEL)
    tube(m,(0,-30,13.1),(0,-28.8,28.5),1.85,MOTOR)
    m.box(-3.15,-32.1,27.7,6.3,6.1,4.9,MOTOR)
    m.box(-2.65,-31.7,32.6,5.3,5.3,1.1,MOTOR)
    tube(m,(0,-29.8,13.7),(0,-34.1,12.5),1,DARK)
    tube(m,(-2.4,-34,12.1),(2.4,-34,13.1),.75,MOTOR)
    return m


if __name__=="__main__":
    inks={"#446572":HULL,"#8b806d":LINER+IVORY,"#7f5d41":WOOD,
          "#896b3d":STRAP,"#42494c":MOTOR}
    bake_trailer(HERE,"BoatTrailer",boat(),(16,(0,),6.4,4.5),inks,
                 [(-34.7,-3),(-30,-15),(-10,-19.1),(10,-19.1),(27,-6.5),(32.5,-2),
                  (32.5,2),(27,6.5),(10,19.1),(-10,19.1),(-30,15),(-34.7,3)],
                 (32,6.3),size=(104,116),density=2,hitch_height=9)
    scene=HERE/"BoatTow.tscn"
    scene.write_text('''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://vehicles/pickup/Pickup.tscn" id="pickup"]

[node name="BoatTow" instance=ExtResource("pickup")]
impact_mass = 2.2
drive_speed = 178.0
acceleration = 214.0
braking = 419.0
turn_speed = 93.0
''')
    attach_trailer(scene,"BoatTrailer",45,58.5,50)
