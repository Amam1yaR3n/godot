"""Ridge Arms scoped rifle. Native geometry based on art/sniper_concept.png,
the original scoped-rifle silhouette and the carbine's cabinet material studies.
Coordinates use the original 176 x 56 held master; each view is rasterized afresh.
"""
from pathlib import Path
import sys
from PIL import Image

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from pixel_plate import Plate, pack_layers

INK,DARK,STEEL,SATIN,LIGHT = "#41424a","#525964","#78858b","#98a4a5","#c1c6ba"
EDGE,LOW,WOOD,GRAIN,HONEY = "#584035","#74503d","#976749","#b28056","#d1a273"
BRASS,GOLD,CLOTH,SEAM = "#ab845a","#d3b181","#919078","#656d60"
CLEAR=(0,0,0,0)
HELD=((176,64),(0,0),(1,1))
PREVIEW=((656,216),(9,10),(3.51,3.04))
ITEMS=OUT.parents[3]/"characters/items"
SADDLES=(55,78)


def fixed(p):
    p.poly([(83,22),(115,21),(125,22),(171,22),(175,24),(174,27),(125,27),(118,29),(83,29)],DARK,INK)
    p.box(118,23,168,24,SATIN)
    p.poly([(91,22.5),(114,22.1),(121.8,22.8),(121.8,25.0),(114.8,24.5),(91,24.8)],STEEL,None)
    p.line([(114.8,22.2),(121.3,22.9)],LIGHT)
    p.line([(126,23),(150,23)],LIGHT)
    p.line([(134.2,25.4),(162.2,25.4)],"#67717a")
    p.line([(127,26),(164,26)],STEEL)
    p.poly([(163,22),(166,20),(172,20),(175,22),(175,27),(173,29),(165,29),(163,27)],STEEL,INK)
    p.line([(164.5,22.7),(166.5,21.15),(172,21.15)],LIGHT)
    p.line([(172.8,22.6),(172.8,25.4)],SATIN)
    p.poly([(164,26),(172,26),(174,24.8),(174,27),(172,28),(165,28)],DARK,None)
    p.path((48,35),[(50,36),(52,41),(54,43),(59,43),(61.5,41),(64,36),(66,35),
           (65,40),(61,45),(53,45),(50,42)],DARK,INK)
    p.line([(51.5,41.7),(54,44),(59,44),(61,42.4)],SATIN)
    p.path((55,36),[(58,36),(58,39,57,40,55,41),(54,41),(55.8,39,56,38,55,36)],STEEL,INK)


def magazine(p,v):
    # Full magazine, including the top concealed in the well. Draw in socket-local pixels.
    h=(22,15,30,22)[v]
    mid=(STEEL,"#818a88","#68778a",STEEL)[v]
    p.poly([(0,2),(2,0),(16,0),(19,2),(19,h-6),(16,h-2),(14,h-1),
            (3,h-1),(0,h-5)],DARK,INK)
    p.line([(2,2),(16,2)],SATIN)
    p.poly([(2,5),(15,5),(17,7),(17,h-7),(14,h-4),(4,h-4),(2,h-6)],mid,None)
    for x in ((6,12) if v!=2 else (8,)):
        p.line([(x,7),(x,h-8),(x-1,h-6)],DARK)
        p.line([(x+1,8),(x+1,h-8)],SATIN)
    p.line([(2,h-4),(4,h-2),(14,h-2),(17,h-5)],INK)
    p.line([(4,h-1.8),(13,h-1.8)],SATIN)
    p.poly([(3,5.9),(14.7,5.9),(16.1,7.2),(15,7.7),(4,7.1)],SATIN,None)
    p.line([(4.1,h-5.1),(13.8,h-5.1),(15.9,h-7.6)],"#67727c")
    if v==3:
        p.poly([(3,19),(6,19),(6,22),(13,23),(15,19),(18,19),(16,26),
                (13,27),(5,26),(3,24)],CLOTH,SEAM)
        p.poly([(6.7,21.6),(14.8,21.6),(13.2,24),(7,23.7)],CLEAR,SEAM)
        p.line([(4.1,22),(5.1,24),(12.7,25.5)],"#c4b596")


def forend(p,v):
    end=(122,111,125,122)[v]
    wood=(WOOD,"#b08a63","#815740",WOOD)[v]
    p.poly([(82,26),(end-5,25),(end,27),(end,31),(end-4,35),(end-11,37),
            (87,39),(82,37)],wood,EDGE)
    p.poly([(83,28),(86,26.7),(end-5,26.4),(end-2,27.5),(end-7,27.6),
            (end-12,28.3),(85,29)],GRAIN,None)
    p.poly([(83,35),(93,36.5),(end-8,33.8),(end-2,30.7),(end-4.4,34),
            (end-11,36),(87.6,38.2),(83,36.7)],LOW,None)
    p.line([(end-13,27.3),(end-6,26.9),(end-4,27.4)],HONEY)
    p.path((86.5,35),[(94,35.6,104,33.7,end-6,31.4)],edge=GRAIN)
    if v in (1,2):
        for x,right,y in ([(87,end-4,30)] if v==1 else [(88,105,30),(108,end-4,29.5)]):
            p.poly([(x,y+1),(x+1,y),(right-1,y),(right,y+.7),(right-1.6,y+1.7),(x+.7,y+1.9)],LOW,EDGE)
            p.line([(x+1,y+2.1),(right-2,y+1.95)],GRAIN)
        p.path((86,34.5),[(95,33,101,35,end-6,32.3)],edge=GRAIN)
    else:
        # A single wound strip follows the top bevel, side and underside of the wood.
        if v==0:
            face,top,fold,under,edge="#a18b70","#baa386","#8a745d","#76614e","#685443"
        else:
            face,top,fold,under,edge="#8c8d73","#a6a58b","#777b63","#626957","#565a49"
        p.poly([(92.4,26.3),(94.6,25.1),(112.8,24.9),(115,25.6),(114.6,28.6),
                (112,34.2),(111.5,36.35),(109.8,37.15),(106.5,37.5),
                (90.1,38.95),(88.1,38.75),(87.85,37),(89.6,32.8)],face,edge)
        # The far edge rolls under. Highlights stop at the upper crease, before the side face.
        p.poly([(92.5,26.6),(94.8,25.4),(112.65,25.2),(114.6,25.8),
                (113.85,27.35),(109.8,27.45),(103.4,27.8),(96.4,28.1),(91.2,28.85)],top,None)
        p.poly([(88.8,34.65),(91.1,35.3),(96.4,35.25),(103.6,34.4),
                (109.5,33.2),(112.7,31.6),(111.4,35.85),(109.8,36.85),
                (90.25,38.65),(88.4,38.4),(88.2,36.8)],fold,None)
        p.poly([(88.35,36.9),(90.2,37.45),(96.8,37.1),(105.7,36.05),(111.8,34.6),
                (111.15,36.15),(109.7,36.85),(90.3,38.55),(88.5,38.4)],under,None)
        # Across the top and underside the same seam turns away from the viewer.
        for x in (99.8,106.4):
            p.line([(x+1.45,25.35),(x+.7,26.35),(x-1.65,27.95)],face)
            p.poly([(x-1.65,27.95),(x-.85,27.75),(x-1.35,30.0),
                    (x-3.75,35.1),(x-4.45,35.65),(x-3.9,33.65),(x-2.1,29.65)],fold,None)
            p.line([(x-1.95,28.6),(x-2.4,30.2)],top)
            p.line([(x-3.9,34.85),(x-4.7,36.2),(x-4.4,37.05),(x-3.85,37.5)],under)
        p.poly([(114.1,27.9),(114.1,28.75),(111.55,34.3),(110.7,35.6),
                (109.5,36.15),(110.45,34.45)],fold,None)
        p.line([(89.25,37.35),(91.25,37.65),(93.2,37.45)],fold)
        if v==3:
            p.line([(104.25,30),(105.7,29.65)],top)
            p.line([(105.45,30.35),(106.2,30.15)],fold)
    p.bolt(end-3.7,29.6,1.0,True)


def stock(p,v):
    x=(0,6,-0.0,0)[v]
    top=19 if v==2 else 24
    metal=v==1
    edge,shade,mid,lit=(INK,DARK,STEEL,SATIN) if metal else (EDGE,LOW,WOOD,GRAIN)
    p.poly([(x,29),(x+4,top+1),(23,top),(29,top+.5),(38,29),(47,27),(54,30),
            (54,37),(49,44),(44,45),(38,41),(33,40),(x+11,51),(x+6,53),(x,52)],mid,edge)
    p.poly([(x+3,29),(x+5,top+2),(23,top+1.3),(29,top+1.6),(37,30),(46,28.4),
            (47,30.1),(38,32),(28,top+4.1),(x+7,top+4.7)],lit,None)
    p.poly([(x+6.8,49),(31,37.3),(37.3,37.5),(44.8,42.1),(50.7,39.7),
            (48.5,43),(44,44),(37,40),(32.7,39),(x+9.3,51.1),(x+5.7,51.9)],shade,None)
    p.poly([(x+7,32),(24,31),(30,32.5),(31,35),(x+12,45),(x+7,45)],CLEAR,edge)
    p.line([(x+8,46.3),(x+12.4,46.3),(29.3,37.7)],lit)
    p.poly([(x,29),(x+3,25),(x+4.5,26),(x+4.5,50),(x+3,52.6),(x,52)],DARK,INK)
    p.line([(x+1.4,29),(x+1.4,48.6)],SATIN)
    if not metal:
        p.path((x+6,29.9),[(13,28.5,23,30,27,27.7),(24.7,29.4),(16,30.1),(x+6,30.4)],HONEY)
        p.path((33.1,36.2),[(36,35,40,34.8,45,31.3)],edge=LOW)
        p.bolt(x+5.9,49.2,.85,True)
        p.path((x+6.7,47.9),[(13.3,47.2,21.4,41.2,29.2,38.8),(32,38.1),
               (29.4,39.4),(18.6,45),(x+10.2,48.1)],GRAIN)
        p.path((34.7,34.5),[(37.7,33.8,42.8,33.1,46.1,30.7)],edge=HONEY)
        p.path((x+6.3,27.6),[(12.6,26.7,21.4,27.9,25.7,26.5),
               (23.7,27.6),(17.8,28.3),(x+6.8,28.1)],GRAIN)
        p.path((36.4,37.9),[(39.6,37.2,41.8,35,44.7,34.6),
               (41.4,37.6),(38.4,39)],LOW)
    else:
        p.line([(x+5.8,27),(22.5,26)],LIGHT)
        p.bolt(42,36.2,1.25)
    if v==2:
        p.line([(6,22.4),(22.7,21.6),(27,22)],HONEY)
        p.bolt(29.3,25.5,.8,True)
    if v==3:
        p.poly([(4.4,25.5),(10,23.1),(22.4,23.1),(27.6,24),(29,27.4),
                (26.4,30.8),(11,30.8),(6.1,32.3),(4.4,31)],"#895d47",EDGE)
        for k in range(4):
            p.line([(8+k*4,26.1),(10.2+k*4,25.8)],"#c0916b")
        # A leather keeper crosses the pad and folds back under the upper wooden rail.
        p.poly([(9.45,24.03),(10.4,23.12),(12.9,23.03),(13.7,23.65),
                (13.35,29.2),(13.05,30.9),(12.5,31.78),(9.65,32.02),
                (9.18,31.55),(9.45,29.9)],"#815943","#684936")
        p.poly([(9.7,24.4),(10.55,23.4),(12.63,23.4),(13.2,23.85),
                (12.98,24.66),(9.7,25.22)],"#a07955",None)
        p.poly([(9.5,30.17),(12.95,29.85),(12.77,30.96),(12.22,31.65),
                (9.83,31.82),(9.51,31.36)],"#694938",None)
        p.poly([(9.34,27.65),(13.42,27.3),(13.31,28.94),(9.22,29.27)],"#785d43",None)
        p.line([(9.61,28.72),(9.72,27.91),(12.96,27.64),(12.86,28.55)],"#ba9868")
        p.line([(11.2,27.94),(11.12,28.59)],BRASS)



def optic(p,v):
    left,right=[(36,103),(48,87),(31,114),(47,90)][v]
    for x in SADDLES:
        # Broader at the bottom. The receiver's near lip is painted over both toes.
        p.poly([(x-.4,11.2),(x+4.7,11.2),(x+4.7,15.6),(x+6.7,17.6),
                (x+7.3,18.3),(x+7.3,21.2),(x-2.5,21.2),(x-2.5,18.3),
                (x-.8,16.7)],"#66717a",INK)
        p.poly([(x+.1,13.5),(x+1.55,13.5),(x+1.55,16.55),(x-.3,18.25),
                (x-1.75,18.25),(x+.1,16.5)],STEEL,None)
        p.poly([(x+2.4,14.1),(x+4.15,13.9),(x+4.15,15.9),(x+5.9,17.8),
                (x+3.5,17.8),(x+2.4,16.65)],DARK,None)
        p.line([(x-.9,18.65),(x+4.6,18.65)],SATIN)
    if v==3:
        p.poly([(left,7),(left+3,5),(right-4,5),(right,8),(right,15),
                (right-3,16),(left+3,16),(left,14)],DARK,INK)
        p.poly([(55,8),(57,6.8),(80,6.8),(82,8.7),(82,13.4),(55,13.4)],"#b28450",INK)
        p.poly([(56,10),(59,7.6),(65,7.6),(60,12.7),(56,12.7)],"#dbba80",None)
        p.line([(65,14.6),(80,14.6)],SATIN)
        p.poly([(78.4,8.1),(80.7,8.1),(81.4,9),(81.4,11.8),(76.3,12.4)],"#9f784e",None)
        p.line([(49.3,7.8),(51,6.5),(54,6.5)],SATIN)
        p.poly([(49,10),(50.6,8.6),(53,8.6),(53,12.7),(49,12.7)],STEEL,None)
        p.poly([(82.8,7.2),(86,7.2),(88.6,9),(88.6,13.7),(86.6,14.7),
                (83.3,14.7),(84.5,13.1),(86.9,12.8),(86.9,9.4)],STEEL,None)
        p.line([(58.5,7.45),(69.1,7.45)],"#edce96")
        p.line([(63.6,12.5),(70.6,12.5),(73.9,11.75)],"#986a43")
    else:
        face=("#68727b","#757e80","#5b6878")[v]
        p.poly([(left,6),(left+2,4),(left+8,4),(left+12,6),(right-18,6),
                (right-9,2),(right-2,2),(right,4),(right,14),(right-2,16),(right-9,16),
                (right-19,12),(left+12,12),(left+7,14),(left+2,14),(left,12)],face,INK)
        p.poly([(left+1.1,7),(left+3,5.6),(left+7.5,5.6),(left+12,7.3),
                (right-18,7.3),(right-8.5,3.6),(right-2,3.6),(right-2,5.5),
                (right-9,5.9),(right-18,9.2),(left+12,9.2),(left+7,7.6)],SATIN,None)
        p.line([(right-16,11.2),(right-8,14.1),(right-2,14.1)],DARK)
        # Broken glints reveal three planes on the eyepiece and leave a dark lower rim.
        p.poly([(left+.8,8.1),(left+2.8,6.7),(left+4.6,6.7),(left+4.6,11.6),
                (left+2.5,12.4),(left+.8,11.4)],STEEL,None)
        p.poly([(left+4.2,4.55),(left+6.25,4.55),(left+6.8,5.5),(left+6.8,12.6),
                (left+6,13.5),(left+4.2,13.5),(left+3.75,12.6),(left+3.75,5.5)],DARK,INK)
        p.line([(left+4.45,6.6),(left+4.45,5.55),(left+5.75,5.55)],LIGHT)
        p.line([(left+7.7,10.8),(left+11,9.85)],STEEL)
        p.line([(left+12,10.9),(right-18,10.9)],"#58636e")
        p.line([(right-7.7,7.2),(right-3.6,7.2)],SATIN)
        p.line([(right-14,7.4),(right-8.6,5.1),(right-4.5,5.1)],LIGHT)
        p.poly([(right-15.5,10.4),(right-8.1,12.2),(right-3.3,12.2),
                (right-3.3,13.5),(right-8.4,13.5)],DARK,None)
        p.poly([(right-3.3,3),(right-1.9,3),(right-.45,4.6),(right-.45,13.5),
                (right-1.95,15),(right-3.3,15),(right-2.4,13.1),(right-2.4,5)],DARK,None)
        p.line([(right-1.25,5.15),(right-1.25,12.45)],"#819b9d")
        p.line([(right-1.55,5.45),(right-1.55,8.1)],"#c4d1c3")
        p.poly([(right-14.6,8.35),(right-8.25,6.1),(right-4.05,6.1),
                (right-4.05,6.75),(right-8.15,6.75)],STEEL,None)
        if v==2:
            p.box(right-4.5,3.2,right-3.5,14.5,BRASS)
    for x in SADDLES:
        if v==3:
            continue
        p.poly([(x-.55,6.7),(x+.3,5.3),(x+3.55,5.3),(x+4.45,6.5),
                (x+4.45,11.9),(x+3.55,13.4),(x+.15,13.4),(x-.55,12.3)],DARK,INK)
        p.poly([(x+.08,6.9),(x+.65,5.95),(x+3.28,5.95),(x+3.68,6.55),
                (x+2.8,6.9)],SATIN,None)
        p.line([(x+.45,7.5),(x+.45,10.2)],STEEL)
        p.line([(x+.8,12.5),(x+2.85,12.5)],STEEL)
        p.poly([(x+1.05,9.25),(x+1.8,8.45),(x+3.05,8.45),(x+3.45,9),
                (x+2.8,10.05),(x+1.5,10.05)],INK,None)
        p.line([(x+1.65,10.2),(x+2.8,10.2),(x+3.4,9.6)],STEEL)
    if v!=3:
        p.poly([(62.6,7.1),(64.2,5.85),(70.6,5.85),(72.6,7.1),
                (72.1,10.6),(70.65,11.4),(63.9,11.4),(62.6,10.2)],DARK,INK)
        p.poly([(64.1,3),(70.5,3),(70.5,8.8),(69.35,9.7),(65,9.7),(64.1,8.9)],STEEL,DARK)
        p.poly([(64.6,4.6),(67,4.6),(67,8.55),(65.25,8.55),(64.6,8.05)],SATIN,None)
        p.poly([(63.25,2.1),(64.3,1),(70.1,1),(71.25,1.95),(71.25,3.7),
                (70.25,4.3),(64.15,4.3),(63.25,3.6)],DARK,INK)
        p.line([(63.9,2.2),(64.65,1.65),(69.1,1.65)],LIGHT)
        for x in (65.0,66.55,68.1,69.65):
            p.line([(x,2.6),(x,3.5)],STEEL)
        p.line([(65.15,10.45),(70.05,10.45)],STEEL)


def reticle(p,v):
    # Front-on glass sample shared by the parts tray and cabinet inset.
    p.poly([(0,5),(5,0),(16,0),(21,5),(21,16),(16,21),(5,21),(0,16)],DARK,INK)
    p.poly([(1.6,5.8),(5.9,1.6),(15.2,1.6),(19.4,5.8),(19.4,15.2),
            (15.2,19.4),(5.8,19.4),(1.6,15.2)],"#405455",SATIN)
    if v==2:
        for pts in [[(5,8),(5,6.8),(7,5)],[(13.8,5),(16,7),(16,8)],
                    [(16,13),(16,14.5),(14,16)],[(7,16),(5,14),(5,13)]]:
            p.line(pts,LIGHT)
    elif v==3:
        p.line([(10.5,5),(10.5,10.5)],LIGHT)
        p.line([(8,14),(9.8,14)],GOLD)
        p.line([(11.5,14),(13.3,14)],GOLD)
    else:
        for pts in [[(4,10.5),(8,10.5)],[(13,10.5),(17,10.5)],[(10.5,4),(10.5,8)],[(10.5,13),(10.5,17)]]:
            p.line(pts,LIGHT)


def receiver(p,v):
    mid,roof,shade=[(STEEL,SATIN,"#5b656e"),("#667486","#8998a5","#4e5868"),
                    ("#808e80","#9eaa98","#59685d"),("#636976","#8d969c","#505660")][v]
    p.poly([(46,25),(50.8,20.3),(52.6,20.3),(54,18.5),(60.6,18.5),
            (62.6,19.7),(75.3,19.7),(77,18.5),(83.6,18.5),(86,20.3),
            (91,23),(92,30),(90,33),(83,38),(51,39),(46,35)],mid,INK)
    p.poly([(47.1,25.4),(51.2,20.9),(53,20.9),(54.4,19.1),(60.5,19.1),
            (62.5,20.25),(75.55,20.25),(77.35,19.1),(83.55,19.1),(85.8,21.1),
            (89.8,23.1),(86.1,24.15),(54.2,24.15),(50.3,26.25)],roof,None)
    # Top light is interrupted by the two seats. Each seat casts onto the same side plane.
    for x in SADDLES:
        p.poly([(x-2.5,20.6),(x-1,18.85),(x+5.55,18.85),(x+6.8,19.8),
                (x+5.35,21.9),(x-.9,21.9)],shade,None)
        p.poly([(x-1.45,20.15),(x-.65,19.35),(x+4.95,19.35),(x+4.25,20.15)],mid,None)
        p.line([(x-.85,21.95),(x+5.4,21.95),(x+6.7,20.55)],mid)
        p.line([(x-.45,19.65),(x+1.15,19.65)],roof)
    p.line([(48.8,24.4),(51.4,21.8),(52.6,21.8)],LIGHT)
    p.line([(63.6,20.6),(73.3,20.6)],LIGHT)
    p.line([(86,21.55),(88.5,22.8)],LIGHT)
    p.poly([(46.8,33.4),(51,35.5),(61.5,35.5),(65.2,33.3),(82,33.3),
            (88.7,30.7),(90.2,30.5),(88,33.3),(82.5,37),(51.6,38),(46.8,34.9)],shade,None)
    p.line([(54,36.7),(62.5,36.2),(65.9,34.3),(74.6,34.3)],roof)
    p.poly([(64,27.2),(67.5,24.55),(80,24.55),(81.25,24),(84.5,24),
            (86.4,25.65),(85.5,28.65),(83.2,30.6),(65.4,30.6)],DARK,INK)
    p.poly([(65.3,27.35),(68.2,25.35),(78.65,25.35),(79.75,26.25),
            (78.3,27.6),(68.05,27.6),(66.5,28.75)],mid,None)
    p.line([(68.45,25.65),(76.9,25.65)],roof)
    p.poly([(80.9,25.2),(83.8,25.2),(85.1,26.1),(83.7,28.55),
            (81.6,29.6),(79.4,29.6),(81.15,27.7)],shade,None)
    p.line([(81.4,25.5),(83.3,25.5),(84.25,26.25)],roof)
    p.line([(66.4,31.25),(76.8,31.25)],roof)
    p.line([(79.8,31.25),(83.55,31.25),(86.15,28.95)],roof)
    for x in (60.7,62.6,64.5):
        p.line([(x,24.8),(x-1.35,27.15)],shade)
    p.line([(70.7,35.6),(80.7,35.6),(84.25,33.5)],mid)
    p.line([(87.3,24.2),(89.7,25.7),(90.25,28.7)],shade)
    p.bolt(87.45,28.75,.88)
    color="#a38b6b" if v in (0,3) else shade
    p.poly([(49.6,32.9),(55,26.8),(58.3,30),(60.9,28.5),(65.1,32.8),
            (60.4,30.5),(58.3,32.1),(55.1,29.4)],color,None)
    if v in (0,3):
        p.line([(52.2,30.75),(55,27.6),(56.05,28.65)],"#bea486")
    if v==3:
        p.line([(50.6,34),(54.8,30.7),(58.2,33.7),(61,32.3)],BRASS)
    elif v==2:
        p.line([(51.2,30.7),(53.7,30.7),(52.2,33)],LIGHT)
        p.line([(54.7,31),(57,31),(57,33),(54.7,33)],LIGHT)
    elif v==1:
        p.line([(54.1,23.05),(57.3,23.05)],SATIN)
        p.line([(77.5,23.05),(80.5,23.05)],SATIN)


PAINTERS=(optic,forend,stock,magazine,reticle,receiver)
ORDER=(3,2,1,0,5)


def layer(surface, painter, variant=0):
    size,origin,scale=surface
    if painter==magazine:
        origin=(origin[0]+66*scale[0],origin[1]+30*scale[1])
    plate=Plate(size,origin,scale)
    if painter==fixed:
        fixed(plate)
    else:
        painter(plate,variant)
    if painter==magazine:
        # Hide exactly the same rows that the animated magazine reveals on extraction.
        plate.draw.rectangle((0,0,size[0]-1,plate.point(0,8)[1]-1),fill=CLEAR)
    return plate.image


def export():
    layout=["# Generated by draw_parts.py","extends RefCounted",""]
    for name,surface,width in (("PREVIEW",PREVIEW,704),("HELD",HELD,256)):
        images=[layer(surface,fixed)]
        for painter in PAINTERS:
            for v in range(4):
                # Reticles are shown face-on in the cabinet, never as a second object on the rifle.
                images.append(layer(surface,painter,v))
        pieces=[(im.getbbox(),im.crop(im.getbbox())) for im in images]
        layout.extend(x.replace("PREVIEW",name) for x in pack_layers(pieces,width,OUT/(name.lower()+".png")))
        if name=="HELD":
            for empty,filename in ((False,"sniper.png"),(True,"sniper_empty.png")):
                im=images[0].copy()
                for slot in ORDER:
                    if slot!=3 or not empty:
                        im.alpha_composite(images[1+slot*4])
                im.crop((0,0,176,56)).save(ITEMS/filename)
    (OUT/"atlas_layout.gd").write_text("\n".join(layout)+"\n")
    for v,file in enumerate(("sniper_magazine","short_magazine","long_magazine","loop_magazine")):
        p=Plate((20,(22,15,30,28)[v]),(0,0),(1,1))
        magazine(p,v)
        p.image.save((ITEMS if v==0 else OUT)/(file+".png"))
    icons=Image.new("RGBA",(64,18*48))
    for slot,painter in enumerate(PAINTERS):
        for v in range(1,4):
            p=Plate((200,80),(4,4),(1,1))
            painter(p,v)
            l,t,r,b=p.image.getbbox()
            z=min(55/(r-l),37/(b-t))
            p=Plate((64,48),(32-(l+r-8)*z/2,24-(t+b-8)*z/2),(z,z))
            painter(p,v)
            icons.paste(p.image,(0,(slot*3+v-1)*48))
    icons.save(OUT/"icons.png")


if __name__=="__main__":
    export()
