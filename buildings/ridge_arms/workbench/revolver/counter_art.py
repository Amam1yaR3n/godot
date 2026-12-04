"""Ridge Arms counter side view. Painted on a 462 × 234 native grid.

Coordinates follow the existing revolver_concept.png silhouette and catalogue
mounts. The barrel and drum meet at the y=30 axis on every interchangeable layer.
"""
from math import cos, sin, tau
from pathlib import Path
from PIL import Image
import sys

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from pixel_plate import Plate, pack_layers

INK = "#403e44"
STEEL_EDGE, RECESS, SHADOW = "#55555c", "#474953", "#626974"
MID, PEWTER, SATIN = "#808994", "#aaa8a1", "#c4c3b9"
LIGHT, GLINT = "#dedcd0", "#f1e8d6"
BRASS, GOLD = "#b59160", "#e8c591"
CLEAR = (0, 0, 0, 0)
SIZE = (462,234)


def frame(p):
    path = p.path
    # A stepped thumb spur sits behind the rear shield. Its scalloped root shows
    # through the little notch between the hammer and the top strap.
    path((42.9,29),[(38,30),(36.2,27.7,36.3,24.9,34.5,23.1),(29.6,20.9),
         (28.3,20.4,28.3,19.1,29.1,18.2),(31.2,16.9),(35.2,18.1),
         (36.7,18.8,36.8,20.6,38.1,21.4),(42.7,24.2)],"#838184",INK,2)
    p.poly([(29.4,19.0),(31.5,17.55),(34.6,18.5),(36.2,20.4),(33.6,20.1)],SATIN,None)
    for x in (30.7,32.1,33.5):
        p.line([(x,18.45),(x+.8,19.55)],"#69686b",2)
    # Continuous guard arch. Cut the opening with the inner contour so the mat
    # can be seen behind each of the three different trigger silhouettes.
    path((46,40),[(74,40),(73.2,45.5),(71.7,49,72.8,53.9,68.75,57.15),
         (65.2,60.75,53.0,60.65,49.15,57.75),(45.4,55.15,46.3,48.2,44.95,45.8)],"#92918f",INK,2)
    path((48.5,46.1),[(68.9,45.3),(68.6,48.3,70,53.6,66.4,55.8),
         (63.2,58.1,55.8,58.3,52.25,56.0),(49,53.7,49.6,49,48.5,46.1)],CLEAR,STEEL_EDGE)
    path((47.3,48.2),[(47.3,54.55,49.2,58.45,54.75,59.0),
         (60,59.8,65.2,59.0,67.8,57.2)],edge=LIGHT,width=2)
    # Silver frame drawn around a darker well for the blued cylinder.
    path((31.0,45.05),[(30.9,41.6,34.8,39.0,35.25,35.95),
         (35.8,32.4,37.5,30.4,39.1,28.2),(41.4,25.1,40.5,19.5,45.7,17.1),
         (48.1,15.35,51.3,15.25,54.7,15.25),(75.7,15.25),
         (80.6,15.55,81.3,19.6,83.4,21.9),(88.0,22.7),(87.0,36.3),
         (83.2,37.5),(82.3,43.4,79.4,46.4,74.9,46.7),(65.2,47.1),
         (61.6,48.2,58.0,48.5,54.8,47.4),(49.2,46.3),(45.3,50.2)],"#959497",INK,2)
    path((35.2,37.4),[(38.7,34.2,39.7,31.5,41.65,28.2),
         (43.1,24.8,43.1,20.65,46.9,18.75),(50.4,16.8,52.6,17.0,55.5,16.9),
         (75.1,16.9),(78.7,17.1,79.4,20.1,80.3,21.5),(76.5,21.15),
         (72,19.5),(52.6,19.9),(47.0,22.7),(45.0,33.2),(40.8,37.6)],SATIN)
    p.line([(51.5,16.12),(73.75,16.12),(76.6,16.67)],GLINT,2)
    path((45.4,30.1),[(45.4,24.4,47.6,19.1,53.9,18.75),(75.2,18.75),
         (79.3,19.1,80.7,24.7,81.1,29.0),(82.0,37.7,79.5,42.95,75.3,43.7),
         (54.1,43.75),(47.35,43.2,45.5,37.4,45.4,30.1)],RECESS,STEEL_EDGE)
    p.box(46,28.7,85.2,31.1,"#828892")
    path((48.7,41.4),[(53.8,43.35),(74.85,43.35),(77.3,42.5,78.1,39.95,79.5,37.15),
         (82.25,35.65),(83.65,36.9),(81.8,43.75,78.9,45.9,75.0,46.15),
         (55.9,46.15),(51.0,45.1)],"#b7b5ad",STEEL_EDGE)
    p.line([(55.6,44.45),(74.5,44.45),(77.45,43.42)],LIGHT,2)
    p.bolt(78.8,40.9,1.35)
    # The thumb latch stands proud of a separate side plate.
    path((32.9,42.3),[(35.7,40.1,36.4,36.3,38.9,34.9),(43.3,32.9),(46.4,33.1),
         (46.7,38.7),(51.9,43.9),(48.4,46.7),(42.3,46.7)],"#a9a7a4","#76767b")
    path((36.6,37.1),[(38.9,33.45,41.2,31.8,44.0,30.65),(46.0,30.8),(46.9,32.3),
         (45.45,34.1),(39.65,37.5),(38.15,38.0)],"#646972",STEEL_EDGE)
    p.poly([(37.65,36.4),(40.0,33.55),(44.25,31.37),(45.87,31.35),(44.75,32.73),(39.0,36.65)],SATIN,None)
    for x,y in ((39.8,34.45),(41.1,33.7),(42.4,32.95),(43.7,32.23)):
        p.line([(x,y),(x+.65,y+.88)],STEEL_EDGE,2)
    p.bolt(44.95,40.7,1.34)
    p.bolt(51.0,44.4,.83)


def grip(p,v):
    # Different heel lengths and palm swells keep the four silhouettes readable.
    bottom=(68.5,70.2,69.2,64.6)[v]
    left=(24.5,23.0,24.0,26.4)[v]
    right=(42.7,44.0,44.3,42.0)[v]
    dark,shade,body,lit,shine = (
        ("#60453e","#82553f","#a26a4c","#bd865d","#d8a776"),
        ("#503d38","#704b3b","#8e5d43","#a97952","#c99a6c"),
        ("#484749","#565655","#686761","#858276","#aaa291"),
        ("#66463b","#8f5b40","#ad7550","#c88e61","#e0ae7a"))[v]
    contour=[(39.8,37.2,44.9,37.5,47.85,40.8),(50.7,43.55,48.8,47.4,47.4,49.7)]
    if v==2:
        contour += [(44.3,53,48.4,54.0,45.2,57.1),(42.2,59.9,46.5,61.1,43.5,63.8)]
    else:
        contour += [(44.8,54.6,42.5,59.8,right, bottom-5)]
    if v==1:
        contour += [(right+.7,bottom-1.1),(right-.1,bottom),(left+.2,bottom),(left,bottom-3.2)]
    else:
        contour += [(right+.5,bottom-2,right-2,bottom,left+8,bottom),
                    (left+3,bottom,left,bottom-1.75,left,bottom-4)]
    contour += [(left+.15,bottom-12.1,30.35,45.25,36.9,39.45)]
    p.path((36.9,39.45),contour,shade,dark,2)
    p.path((left+1.25,bottom-4.2),[(left+1.4,57.0,32.3,44.25,37.4,40.3),
           (40.5,38.1,44.8,39,46.55,41.55),(46.9,43.2),(43.85,44.9,38.7,45.4,36,49.3),
           (31.8,53.4,left+6.3,59.1,left+3.0,bottom-3.0)],lit)
    p.path((left+3.0,bottom-4.15),[(left+5.2,56.9,33.1,45.0,39.7,42.3),
           (43.1,40.85,45.1,40.8,46.85,43.55),(46.65,46.65),
           (43.65,53.2,40.0,59,right-2.9,bottom-4.1),(right-3.5,bottom-2.6),
           (left+5.75,bottom-2.0)],body)
    p.path((left+1.8,bottom-5.1),[(left+2.35,54.85,33.65,42.25,38.7,40.5)],edge=shine,width=2)
    if v==2:
        for i in range(4):
            x,y=35.1-i*1.65,47.7+i*4.05
            p.path((x,y),[(x+2.0,y-1.25,x+5,y-.9,x+8.0,y+.3),(x+7.5,y+1.6),
                   (x+4.75,y+.6,x+1.7,y+.5,x-.65,y+1.65)],shade,dark)
            p.line([(x+.3,y+.16),(x+2.7,y-.33),(x+5.4,y-.08)],lit,2)
    else:
        p.path((left+5.1,bottom-5.55),[(left+6.1,57.1,34.6,47.5,40.7,45.45),
               (44.3,44.35,45.65,44.9,44.2,47.6),(43.0,49.6,39.5,51.1,37.35,53.6),
               (40.75,48.05,44,47.4,42.7,46.75),(40.5,45.8,33.9,51.15,left+5.1,bottom-5.55)],shade)
        p.path((32.1,53.3),[(35.9,47.35,39.1,45.05,42.1,44.35)],edge=shine,width=2)
        p.path((left+8.8,bottom-3.1),[(left+7.5,59.8,39.6,55.5,42.15,51.65)],edge=shade,width=2)
        if v==1:
            p.line([(left+.9,bottom-1.15),(right-.9,bottom-1.15)],lit,2)
    if v==1:
        # A recessed diamond panel sits inside the square walnut butt.
        p.path((29.6,61.2),[(31.3,54,36.9,46.3,42.9,44.8),(44.4,45.4),
               (43.3,49.2,36.4,56.8,33.4,61.5),(31.4,63.4)],shade,dark)
        for row in range(6):
            for col in range(3):
                x=32.35+row*1.57+col*1.24
                y=60.65-row*2.58-col*.42
                p.line([(x-.35,y+.44),(x+.37,y-.45)],dark,2)
                p.dot(x+.37,y,lit)
        p.path((30.52,61.46),[(32.1,54.7,37.15,47.4,42.5,45.8)],edge=lit)
    elif v==3:
        p.path((left+4,bottom-3.95),[(left+6.5,bottom-1.65,right-2.65,bottom-1.8,right-1.43,bottom-4.75)],edge=lit,width=2)
    if v!=2:
        p.path((left+8.0,bottom-4.63),[(left+9.4,bottom-7.95,38.8,54.5,41.93,53.15)],edge=shade)
        p.path((36.45,43.0),[(38.1,41.2,40.46,40.25,42.48,40.02)],edge=shine,width=2)
    p.bolt(left+6.7,bottom-7.35,1.62,v==1)


def barrel(p,v):
    end=(119,100,136,121)[v]
    bottom=(35.2,35.8,35.8,39.6)[v]
    p.path((76.5,22.1),[(80.15,21.7),(end-1.4,21.7),(end,23),(end,bottom-1.5),
           (end-1.4,bottom),(83.2,bottom),(81.4,bottom+1.2),(77.3,bottom+1.2)],"#858994",INK,2)
    p.poly([(80,22.6),(end-1.55,22.55),(end-.8,23.35),(end-1.65,24.8),(80.25,24.8)],LIGHT,None)
    p.poly([(79.3,25.1),(end-1.65,25.1),(end-1.65,29.0),(end-3.3,30.4),
            (83.15,30.4),(80.0,29.6)],"#b6b5b1",None)
    p.line([(83.4,25.55),(end-3.25,25.55)],"#d0cec3",2)
    p.poly([(81.5,31.7),(end-1.35,31.45),(end-1.35,bottom-1.3),(end-2.65,bottom-.72),
            (83.25,bottom-.72),(81.8,bottom+.13)],SHADOW,None)
    if v==2:
        p.poly([(78.6,22.2),(81.3,19.55),(end-5.5,19.55),(end-3.1,21.9)],PEWTER,STEEL_EDGE)
        for x in (86,98.7,111.4):
            p.poly([(x,20.4),(x+8.7,20.4),(x+8.15,21.35),(x-.52,21.35)],RECESS,None)
    if v==3:
        p.path((81.5,33.0),[(end-2.1,33),(end-1.35,34.45),(end-2.65,36.7),
               (85,36.7),(82.15,35.6)],"#767b87",STEEL_EDGE)
        p.line([(85,36.74),(end-3.15,36.74)],SATIN,2)
    else:
        p.line([(83.15,32.2),(end-4.1,32.2)],"#a4a8a8",2)
    if v in (0,2):
        # Slender polished insert beneath the barrel, buried at the frame end.
        rod_end=end-(9 if v==0 else 15)
        p.path((82.3,33.4),[(rod_end-.9,33.4),(rod_end,33.55,rod_end+.4,34.05,rod_end+.4,34.65),
               (rod_end+.35,35.75,rod_end-.2,36.23,rod_end-.9,36.24),(82.4,36.24)],
               "#767a83",STEEL_EDGE)
        p.line([(84,34.12),(rod_end-1.45,34.12)],SATIN,2)
        for i in range(4):
            x=rod_end-1.15-i*1.08
            p.line([(x,34.05),(x-.35,35.55)],STEEL_EDGE,1)
    p.poly([(82.25,25.48),(85,25.18),(end-4,25.18),(end-5.3,26.37),
            (88.1,26.37),(84.2,26.86)],"#cac9bf",None)
    p.path((83.4,28.4),[(85.6,27.95),(end-6.2,27.95),(end-3.6,27.53)],edge="#c0c0b9")
    p.poly([(end-1.35,22.8),(end-.22,23.5),(end-.22,bottom-1.45),(end-1.45,bottom-.7)],
           "#656976",None)
    p.line([(end-.66,25.6),(end-.66,29.1)],INK,2)
    p.poly([(end-10,21.75),(end-7.6,20.0),(end-5.7,17.55),(end-3.25,17.55),
            (end-3.05,21.75)],SHADOW,INK)
    p.line([(end-7.8,20.55),(end-5.42,18.23),(end-3.9,18.23)],SATIN,2)
    p.line([(81.75,23.2),(81.8,29.15),(83.25,30.15)],"#7e7c81",2)


def cylinder(p,v):
    x,y,w,h = ((48.4,18.3,29.7,24),(47.35,17.45,33.55,26.75),
               (49.15,19.45,25.9,22.25),(48.0,18.1,30.2,24.6))[v]
    right,bottom=x+w,y+h
    def shell(inset,top,base,col,outline=None):
        l,r=x+inset,right-inset
        p.path((l,top+4.4),[(l+.65,top+1.4,l+2.55,top,l+5,top),(r-3.2,top),
               (r-.9,top+.45,r,top+2.8,r,top+4.55),(r,base-4.2),
               (r-.1,base-2.3,r-1.25,base,r-4,base),(l+4.55,base),
               (l+1.5,base-.25,l+.05,base-2.9,l,base-5.0)],col,outline,2)
    shell(0,y,bottom,SHADOW,INK)
    shell(.65,y+.55,bottom-2.1,"#8493a1")
    # Follow the round cross-section with long lit, reflected and shaded bands.
    p.path((x+1.5,y+4.9),[(x+2.5,y+1.75,x+3.85,y+1.2,x+6.8,y+1.2),(right-3.75,y+1.2),
           (right-2.5,y+1.6,right-1.8,y+3.2,right-1.75,y+4.45),(right-5,y+5.1),
           (x+6.3,y+4.65),(x+2.8,y+6.2)],"#bac6ca")
    p.line([(x+5.8,y+1.72),(right-7.3,y+1.72)],"#e2dfd3",2)
    p.path((x+.85,bottom-9.1),[(x+2.0,bottom-6.5,x+4.15,bottom-5.85,x+6.15,bottom-5.8),
           (right-3.2,bottom-5.8),(right-1.37,bottom-6.8),(right-1.2,bottom-4.23),
           (right-2.2,bottom-2.0,right-3,bottom-1.68,right-5.3,bottom-1.65),
           (x+5.2,bottom-1.65),(x+2,bottom-2.1,x+.75,bottom-4.4,x+.85,bottom-6.55)],"#657481")
    # The far two rows roll out of sight at grazing angles. Leave one fully
    # visible flute on the factory drum, two on the wide and three on the deep.
    if v in (0,2):
        p.path((x+7.1,y+4.05),[(x+8.3,y+3.35,x+10.1,y+3.03,x+12.6,y+3.07),
               (right-4.35,y+3.07),(right-4.38,y+4.0),(x+10.15,y+4.52),
               (x+8.4,y+4.57,x+7.45,y+4.4,x+7.1,y+4.05)],"#8999a4")
        p.path((x+7.95,bottom-5.4),[(x+9.1,bottom-5.78,x+9.65,bottom-5.82,x+11.1,bottom-5.76),
               (right-4.05,bottom-5.6),(right-4.42,bottom-4.65),(x+11.3,bottom-4.64),
               (x+9.1,bottom-4.76,x+8.65,bottom-5.03,x+7.95,bottom-5.4)],"#606d7b")
    # The visible pockets open into shadow, with a narrow lip catching reflected light.
    cuts=([(.45,.17)],[(.27,.12),(.56,.18)],[(.44,.20)],[(.19,.11),(.44,.19),(.73,.12)])[v]
    for pos,depth in cuts:
        t=y+h*pos; low=t+h*depth; l=x+w*.26; r=right-4.15
        p.path((l,t+.55),[(l+.85,t-.05,l+2.3,t-.35,l+3.75,t-.35),(r-.6,t-.35),
               (r+.3,t+.2,r+.3,low-.65,r-.25,low-.33),(r-.8,low),(l+2.55,low),(l-.95,low-.22,l-1.5,t+1.65,l,t+.55)],
               "#57616f","#535964")
        p.path((l,t+1.65),[(l+1.1,t+.4,l+2.55,t+.35,l+4,t+.35),(r-.7,t+.35)],edge="#454c58",width=2)
        p.line([(l+1.75,low+.30),(r-.85,low+.30)],"#b4c0c2",2)
    # The forward lip turns away from the viewer; keep the near cap narrow
    # enough to leave each scallop opening visible behind it.
    p.path((right-3.1,y+1.25),[(right+.2,y+2.8,right+.55,bottom-3.55,right-3.3,bottom-1.05),
           (right-4.2,bottom-1.52),(right-2.1,bottom-4.15,right-2.2,y+4.5,right-3.8,y+1.7)],
           "#75808e")
    p.path((x+2.30,y+3.95),[(x+.55,y+8.6,x+.7,bottom-6.25,x+3.22,bottom-2.35),
           (x+4.55,bottom-1.7),(x+2.08,bottom-7.5,x+1.74,y+7.45,x+3.67,y+2.35)],"#697583")
    p.path((right-2.8,y+2.45),[(right-.85,y+6.5,right-.96,bottom-6.8,right-2.1,bottom-3.25)],
           edge="#acb5b7",width=2)
    p.path((x+3.35,y+4.3),[(x+5,y+2.15,x+10.75,y+2.1,x+13.0,y+2.25)],edge="#e1e2d7",width=2)
    if v!=3:
        q=x+.49*w
        p.poly([(q,bottom-4.05),(q+3.3,bottom-4.05),(q+4.15,bottom-3.25),
                (q+4.0,bottom-2.72),(q+.6,bottom-2.72)],"#505764",None)
        p.line([(q+.8,bottom-2.63),(q+3.7,bottom-2.63)],"#92a0a6",1)
    p.path((right-3.2,y+1.0),[(right-.1,y+2.9,right-.55,bottom-2.75,right-3.4,bottom-.85)],
           edge="#525a67",width=3)
    p.path((x+2.6,y+3.6),[(x+.6,y+9.2,x+.7,bottom-7.2,x+2.85,bottom-3.05)],
           edge="#a9b4b9",width=2)
    p.line([(x+5.4,bottom-1.2),(right-5.1,bottom-1.2)],"#78838c",2)


def sight(p,v):
    if v==0:
        p.poly([(43.9,17.65),(44.85,15.05),(48.8,14.65),(50.2,16.7),(49.8,17.55)],SHADOW,INK)
        p.line([(45.4,15.55),(47.9,15.35)],SATIN,2)
    elif v==1:
        p.path((43.9,17.65),[(44.2,12.35),(45.25,11.25),(48.5,11.25),(49.8,14.15),
               (53.65,14.15),(54.6,11.25),(57.85,11.25),(59.2,15.3),(60.4,16),(60.1,17.6)],SHADOW,INK,2)
        p.line([(45.4,12.0),(47.55,12.0)],GLINT,4)
        p.line([(55.1,12.0),(57.15,12.0)],GLINT,4)
        p.line([(45.3,16),(58.4,16)],"#909aa0",2)
    else:
        p.path((44.1,17.7),[(44.55,10.5),(48.9,6.0),(59.25,6.0),(63.45,9.45),
               (63.65,14.8),(67.1,15.7),(67.25,17.7)],SHADOW,INK,2)
        p.poly([(46.5,11.45),(49.9,7.85),(58.6,7.85),(61.23,10.1),(61.23,13.78),(46.5,13.78)],
               "#9f774a","#675a4d")
        p.poly([(47.35,11.85),(50.2,8.4),(55.3,8.4),(50.35,13.15),(47.35,13.15)],"#d8ad70",None)
        p.line([(52.9,12.95),(57.55,8.65)],"#edd39a",2)
        p.line([(45.25,10.67),(49.2,6.8),(58.5,6.8)],SATIN,2)
        p.bolt(63.55,16.1,.69)


def trigger(p,v):
    if v==1:
        p.path((56.25,45.55),[(61.52,45.6),(59.13,47.17,55.8,49.62,56.85,52.12),
               (57.72,54.1,60.33,53.42,62.65,53.2),(61.2,55.0),
               (57.25,56.4,53.55,54.55,54.06,51.0),(54.23,48.6,56.42,47.23,56.25,45.55)],
               "#a99a83",INK,2)
        p.path((56.42,47.73),[(53.4,51.4,55.03,55.36,59.7,54.67)],edge=GLINT,width=2)
        return
    w=1.1 if v==2 else 0
    p.path((55.2-w,45.55),[(61.4,45.55),(60.6,47.4,57.75,48.7,57.45,50.9),
           (57.3,52.5,58.6,53.75,61.45+w,54.75),(60.35+w,55.8),
           (56.85,55.62,54.7-w,53.55,54.75-w,51.2),(54.8-w,48.75,55.15-w,47.4,55.2-w,45.55)],
           ("#a3a3a2","#b6aa94","#74808a")[v],INK,2)
    p.path((56.0-w,47.55),[(55.4-w,51.25,55.15-w,53.48,59.4+w,54.97)],
           edge=GLINT if v!=2 else SATIN,width=2)
    if v==2:
        p.line([(55.3,49.2),(55.04,51.7)],"#505864",2)


def loader(p,v,n):
    if v==1:
        p.path((99.25,54.4),[(99.6,49.3,105.1,46.0,112.1,46.0),
               (119.2,46.0,124.65,49.5,124.65,54.4),(124.65,58.0),
               (124.65,63,119.25,66,112.1,66),(104.8,66,99.25,62.7,99.25,57.9)],SHADOW,INK,2)
        p.draw.ellipse((p.point(99.45,46.0),p.point(124.45,61.9)),fill="#909aa1",outline=STEEL_EDGE,width=2)
        p.draw.arc((p.point(100.4,46.75),p.point(123.5,61.1)),185,310,fill=LIGHT,width=2)
        for i in range(n):
            a=tau*i/n-tau/4
            x=112.0+8.55*cos(a); y=54.0+4.95*sin(a)
            p.draw.ellipse((p.point(x-2.1,y-1.5),p.point(x+2.1,y+1.5)),fill=GOLD,outline="#69594a",width=2)
            p.line([(x-.7,y+.2),(x+.2,y-.4)],"#b38d59",2)
        p.bolt(112.05,53.95,1.6)
    else:
        x=100; y=49.8
        for i in range(n):
            l=x+3.7*i
            p.path((l,y+3.3),[(l+.2,y+1.35,l+.72,y,l+1.43,y),(l+2.65,y+.1,l+3.01,y+1.8,l+3.05,y+3.3),
                   (l+3.05,y+11.5),(l,y+11.5)],BRASS,"#786451")
            p.line([(l+.66,y+3.1),(l+.66,y+9.9)],GOLD,2)
        end=x+3.7*n+1.45
        p.poly([(x-1.1,y+10.4),(end-.8,y+10.4),(end+1,y+11.45),(end+.45,y+14.2),
                (x-.75,y+14.2),(x-1.5,y+13.3)],"#697580",INK)
        p.line([(x+.3,y+11.25),(end-.65,y+11.25)],"#a4adb0",2)


SLOTS = (barrel,cylinder,sight,trigger,grip)
COUNTS = (3,3,2,2,3)


def layers():
    # Frame, each mounted slot's factory part and variants, then loose loaders.
    painters = [(frame,())]
    for paint,count in zip(SLOTS,COUNTS):
        painters.extend((paint,(v,)) for v in range(count+1))
    painters.extend((loader,(v,n)) for v in (1,2) for n in (5,6,7))
    result=[]
    for paint,args in painters:
        plate=Plate(SIZE,(0,0),(3,3))
        paint(plate,*args)
        result.append(plate.image)
    return result


def export():
    pieces=[]
    masters=layers()
    for image in masters:
        bounds=image.getbbox()
        pieces.append((bounds,image.crop(bounds)))
    lines=pack_layers(pieces,512,OUT/"preview.png")
    (OUT/"atlas_layout.gd").write_text("# Generated by counter_art.py in native texture pixels.\nextends RefCounted\n\n"
                                       + "\n".join(lines)+"\n")

    # Frame each isolated option in its own 64 × 48 catalogue cell.
    icons=Image.new("RGBA",(64,48*15))
    row=0
    index=0
    for painter,count in zip(SLOTS,COUNTS):
        index+=1
        for variant in range(1,count+1):
            index+=1
            icon=draw_icon(painter,(variant,),masters[index].getbbox())
            icons.paste(icon,(0,row*48))
            row+=1
    for variant in (1,2):
        bounds=masters[index+2+(variant-1)*3].getbbox()
        icons.paste(draw_icon(loader,(variant,6),bounds),(0,row*48))
        row+=1
    icons.save(OUT/"icons.png")


def draw_icon(painter,args,bounds):
    left,top,right,bottom=bounds
    zoom=min(55/(right-left),39/(bottom-top))
    origin=(32-(left+right)*.5*zoom,24-(top+bottom)*.5*zoom)
    plate=Plate((64,48),origin,(3*zoom,3*zoom))
    painter(plate,*args)
    return plate.image


if __name__ == "__main__":
    export()
