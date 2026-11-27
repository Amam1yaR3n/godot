"""Flat-front surf bus with two staggered fin-up longboards on raised crossbars."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

SEA = ("#608a80", "#83a99a", "#a5c5ae")
CREAM = ("#b9aa90", "#daceb2", "#f1e4c8")
CORAL = ("#a55d50", "#ce8068", "#e69a80")
MINT = ("#608784", "#83afa7", "#a3c9b7")
STRAP = ("#745b43", "#ab8053", "#cfaa72")
WHEELS = (16.1, (-26, 27), 6.6, 4)


def longboard(m, cx, cy, material):
    outline = [(0,31),(3.2,25),(5,13),(5.3,-9),(4.1,-23),(2.1,-29),
               (-2.1,-29),(-4.1,-23),(-5.3,-9),(-5,13),(-3.2,25)]
    base = [(cx+x,cy+y,40.8) for x,y in outline]
    m.solid(base, [(x,y,42.2) for x,y,_ in base], material)
    m.box(cx-.55,cy-23,42.2,1.1,48,.26,CREAM)
    fin = [(cx-.55,cy+y,z) for y,z in [(-22,42.3),(-15,42.3),(-18,46),(-23,47.5)]]
    m.solid(fin,[(x+1.1,y,z) for x,y,z in fin],material)


def surf_van():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(16.1,-40,39,6,3.2),(18,-41,40,12,3),SEA)
    panel(m,(18,-41,40,12,3),(17.5,-40,40,22.5,3.3),SEA)
    cabin(m,(17.5,-40,40,22.5),(15.8,-37.8,33,35.3),CREAM,CREAM,(.24,.49,.73))
    m.face([(-14.5,40.3,22.5),(14.5,40.3,22.5),(0,40.3,8.5)],CREAM)
    mirrors(m,17.2,32,24,CREAM)
    for s in (-1,1):
        x=s*12
        m.cylinder((x,39.7,15.3),3.1,3.1,1.1,"y",STEEL,14)
        m.cylinder((x,40.8,15.3),2.25,2.25,.5,"y",BULB,14)
        m.box(x-1.6,40.3,9.7,3.2,.6,1.3,AMBER)
        m.box(x-1.6,-41.1,11.7,3.2,.85,4.3,TAIL)
        m.box(s*17.9-.4,14.5,19.5,.8,3.6,1.2,DARK)
        for z in (16.5,18.5,20.5):
            m.box(s*17.9-.35,-36,z,.7,6.6,.65,DARK)
    for y in (-41.6,38.9):
        m.box(-15,y,6.7,30,2.6,2.7,CREAM)
    for y in (-17,17):
        for x in (-12,12):
            m.box(x-.8,y-1,36.9,1.6,2,3.1,DARK)
        m.box(-14,y-1.1,39.6,28,2.2,1.2,STEEL)
    longboard(m,-6.1,1.8,CORAL)
    longboard(m,6.1,-2.5,MINT)
    for y in (-17,17):
        m.box(-11.3,y-.8,42.35,22.6,1.6,.6,STRAP)
    return m


if __name__ == "__main__":
    road_vehicle(HERE, "SurfVan", surf_van(), WHEELS, half_width=18, rear=-42, front=42,
                 lamp=(12,41.3,15.3), door_y=22, speed=209, acceleration=278, brake=553,
                 turn=113, height=48, inks={"#48695f":SEA, "#766d5e":CREAM,
                 "#835447":CORAL, "#496d69":MINT})
