"""Body fittings shared by the commercial fleet. Dimensions are in map pixels."""
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, cabin, mirrors, panel

CREAM = ("#b6a284", "#dbc49d", "#edd9b8")
NAVY = ("#304758", "#425d6d", "#657b84")
IVORY = ("#b9b8a7", "#dfdbca", "#f0eada")
ALLOY = ("#757f7a", "#9ba49b", "#c1c6b6")


def cab(m,w,back,nose,paint,sill=24,top=39):
    panel(m,(w-1,back,nose,9,2),(w,back,nose,sill,2),paint)
    cabin(m,(w-.4,back,nose-2,sill),(w-1.5,back+.4,nose-8,top),paint,paint)
    mirrors(m,w,nose-8,sill+3,DARK)
    for side in (-1,1):
        m.box(side*w-.55,back+2,sill-3,1.1,3.2,1.1,DARK)
        m.box(side*(w-3.6)-2.3,nose-.1,15,4.6,.8,3.0,BULB)
        m.box(side*(w-1.5)-.8,nose-.25,19,1.6,.8,2.0,AMBER)
        m.box(side*(w-1.7)-1.7,back+2,7.3,3.4,9,1.5,ALLOY)
    m.box(-w+1,nose-1.1,9,2*w-2,2.3,3.1,DARK)
    m.box(-w*.42,nose-.1,14,w*.84,.8,5.7,DARK)
    for z in (15.2,17.5):
        m.box(-w*.37,nose+.7,z,w*.74,.45,.6,ALLOY)


def rear_doors(m,w,y,bottom,top,paint,split=0):
    height = top-bottom
    for left,right in [(-w,split-.45),(split+.45,w)]:
        m.box(left,y,bottom,right-left,.9,height,paint)
    for s in (-1,1):
        for z in (bottom+height*.2,bottom+height*.76):
            m.box(s*(w-1.3)-1.6,y-.65,z,3.2,.75,1.45,ALLOY)
    m.box(split+1.7,y-.65,bottom+.41*height,1.45,.8,3.2,DARK)


def rear_lights(m,w,y,z):
    for side in (-1,1):
        x=side*(w-2)-1.35
        m.box(x,y,z,2.7,1.1,4.5,TAIL)
        m.box(x,y-.15,z+.25,2.7,.4,1.2,AMBER)
