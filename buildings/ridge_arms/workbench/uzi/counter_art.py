"""Side-on Ridge Arms counter plates, drawn independently of the handheld sprite."""
from pathlib import Path
import sys
from PIL import Image

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from pixel_plate import Plate, pack_layers, wound_band

INK, DARK, LOW, STEEL, EDGE, LIGHT = "#393a43", "#464b55", "#58616d", "#76838d", "#a3acac", "#c9c9bb"
WOOD, GRAIN, BROWN = "#8a5d4c", "#bc8b66", "#62483f"
BRONZE, GOLD = "#a47750", "#deba82"
CLEAR = (0, 0, 0, 0)
SIZE, SCALE = (500, 256), 3.2


def stock(p, v):
    if v < 3:
        if v == 2:
            p.poly([(6,31),(55,31),(58,33),(57,38),(33,38),(26,40),(10,54),(6,54)], LOW, INK)
            p.poly([(11,35),(27,35),(24,37),(11,49)], CLEAR, None)
            p.poly([(32,34),(51,34),(50,35.8),(31,36.2)], DARK, INK)
            p.line([(10,32),(52,32)],EDGE,2)
            p.line([(12,49),(25,38),(31,36.8)],STEEL,2)
            x, top, bottom = 3, 28.5, 56
        else:
            x, top, bottom = (49,33,48) if v==0 else (42,28,53)
            p.poly([(x+2,top+1),(x+6,top+1),(x+7,32),(59,32),(59,38),(x+8,39),
                    (x+5,bottom-2),(x+2,bottom-2)],STEEL,INK)
            p.poly([(x+5,34.5),(53,34.5),(x+7,37.5),(x+5,39)],CLEAR,None)
            p.line([(x+4,top+2),(x+5,32.7),(55,33)],EDGE,2)
            p.line([(x+8,38.5),(54,37)],DARK,2)
        p.poly([(x,top+1.5),(x+1.5,top),(x+5.5,top),(x+7,top+1.5),(x+6.6,bottom-1),
                (x+5.3,bottom),(x+.8,bottom),(x,bottom-1.3)],DARK,INK)
        p.poly([(x+1,top+2),(x+2,top+.9),(x+4.8,top+.9),(x+4.7,bottom-2),
                (x+1.7,bottom-1.6)],LOW,None)
        p.line([(x+1,top+5),(x+1,top+2),(x+2.2,top+1),(x+4.6,top+1)],EDGE,2)
        p.line([(x+5.6,top+3),(x+5.5,bottom-2)],INK)
    else:
        p.path((21,28),[(39,28),(42,31),(52,31),(58,33),(57,40),(49,40),
               (41,40.5,36,44,31,50.7),(22,51.2),(20,49),(20,30)],WOOD,INK,2)
        p.path((21,46),[(28,47.4,32,44.8,36.5,41),(40,38,46,37.5,52,37.3),(55,40),
               (47,40.6),(39,42,34.4,47.5,31,50),(22,50)],BROWN)
        p.line([(22,29),(38.6,29),(41.6,32),(50,32)],GRAIN,2)
        for x,y,length in [(25,32,11),(31,34,8),(26,39,10),(37,36,10),(24,46,5)]:
            p.path((x,y),[(x+length*.38,y+.65,x+length*.55,y-.8,x+length,y-.6)],edge="#744f44")
        p.poly([(19,29),(21,28.2),(23,29),(23.5,50),(22,51.4),(19.7,50.5)],DARK,INK)
        p.line([(20,30),(20.6,46)],STEEL,2)
        p.bolt(26.3,33.2,1.05)
        p.bolt(26.6,45.7,.95)
    p.poly([(52,30),(55,29),(60,30),(60,39.5),(54,40.2),(51.7,38)],LOW,INK)
    p.line([(52.7,32),(54,30.5),(58,30.6)],EDGE,2)
    p.bolt(55.4,35.2,1.7)


def magazine(p,v):
    end=(65,61.4,77.5,66)[v]
    left,right=(74.7,84) if v==2 else (74,85)
    p.poly([(left,46),(right,46),(right+.8,end-1),(right-.1,end),
            (left+.6,end),(left,end-1)],STEEL,INK)
    p.line([(left+.65,48),(left+.9,end-1.6)],EDGE,2)
    for dx in (2.5,6.1):
        x=left+dx
        p.path((x,49.5),[(x+1,49.3),(x+1.35,end-3),(x+.85,end-2.3),
               (x+.35,end-2.9)],LOW,DARK)
        p.line([(x+1.5,50.1),(x+1.7,end-3.1)],"#94a0a2")
    p.poly([(left-.6,end-1.4),(right+1,end-1.4),(right+1.35,end+.1),
            (right+.6,end+1.1),(left,end+1.1),(left-.9,end+.3)],DARK,INK)
    p.line([(left+.1,end-.8),(right+.2,end-.8)],EDGE,2)
    if v==3:
        p.path((76,67),[(74,69.2,74.5,72.7,77,74),(80,75.7,84.6,74.1,85.1,71),
               (85.4,69.2,84.5,67.8,83.3,67),(81.5,67),(83.6,69.7,83,72,80.7,72.6),
               (78,73.4,75.7,70.9,77.9,68),(78.6,67)],BRONZE,INK,2)
        p.path((75.7,69),[(74.8,71.4,76.7,74.2,79.4,74.1)],edge=GOLD,width=2)
        for x in (76.3,82.8):
            p.box(x-.6,66.1,x+.6,68,DARK,INK)


def optic(p,v):
    if v in (0,1):
        for x in ((61,) if v==0 else (65,78)):
            p.poly([(x,25),(x+.5,20.7),(x+1.5,19.8),(x+4.1,20),(x+5.5,23.4),
                    (x+7,23.7),(x+7,26)],LOW,INK)
            p.line([(x+1,23.5),(x+1.5,20.7),(x+3.7,20.6)],EDGE,2)
            if v==1:
                p.box(x+1.55,21,x+2.6,22.1,"#e6d5a6")
            p.bolt(x+4,24.5,.65)
    else:
        if v==2:
            p.poly([(70.5,22.4),(71,17),(73.5,15.6),(76.4,15.5),(79,12),
                    (85,12),(87.6,14),(88,22.5)],LOW,INK)
            p.poly([(79.3,16.7),(80.2,13.5),(84.5,13.5),(85.6,14.8),(85.6,18.5),
                    (80.5,18.2)],"#b38353",DARK)
            p.line([(80.4,16.5),(81,14.1),(84,14.1)],GOLD,2)
            p.line([(72,17.3),(74.2,16.3),(76.9,16.2),(79.5,12.8),(84.5,12.8)],EDGE,2)
        else:
            p.draw.ellipse([p.point(72,6.7),p.point(89.2,24)],fill=LOW,outline=INK,width=2)
            p.draw.ellipse([p.point(74.1,8.2),p.point(88,22.1)],fill=STEEL,outline=DARK)
            p.draw.ellipse([p.point(75.5,9.7),p.point(86.5,20.7)],fill=CLEAR,outline=INK,width=2)
            p.draw.arc([p.point(72.8,7.3),p.point(88.6,23)],190,295,fill=LIGHT,width=2)
            p.poly([(69,11.5),(72.8,11.5),(73.4,13),(73.4,17.7),(69,17.7),(68.3,16)],LOW,INK)
            p.line([(69.4,12.3),(72.2,12.3)],EDGE,2)
        p.poly([(70,22.8),(71.4,20.8),(86.5,20.8),(88.6,22.7),(88.2,24.6),(70,24.6)],DARK,INK)
        p.line([(72,21.4),(85.6,21.4)],STEEL,2)
        for x in (73,85.8):
            p.bolt(x,22.7,.85)
    if v:
        p.poly([(64,24.4),(89,24.4),(90.3,25.4),(90,26.5),(63.4,26.5),(63,25.3)],LOW,INK)
        p.line([(65,25),(88.7,25)],EDGE)


def grip(p,v):
    skin,hi,shadow=[("#6a625b","#958673","#514c49"),(WOOD,GRAIN,BROWN),
                    ("#565961","#83868a","#404149"),("#a18b70","#c3ac88","#776956")][v]
    p.path((73,42),[(87,42),(87.6,45.8),(86.2,48),(86.8,57.5),(85.6,59.8),
           (73,59.8),(71.7,58.5),(72.8,49.6),(74.2,46.7),(74,45.4),(72.5,44.7)],DARK,INK,2)
    p.path((75.1,45.4),[(84.3,45.1),(85.2,46),(84.8,51),(85.2,57.5),
           (84.3,58.5),(74,58.5),(73.3,57.6),(74.5,49.3),(75.5,47.3)],skin,INK)
    p.line([(74.4,56.5),(75.3,49.8),(76.2,47),(76.1,46.1),(82.9,46)],hi,2)
    if v==1:
        for x,y,dx,dy in [(77,48,.3,5),(80,49,-1.2,6.9),(82.5,48,-.4,5.8),(76.4,54,-.3,2.7)]:
            p.path((x,y),[(x+.8,y+1,x-1.1,y+dy-1,x+dx,y+dy)],edge=shadow)
        p.bolt(81.8,47.5,.83,True)
        p.bolt(76.8,56.5,.85,True)
    elif v==2:
        p.path((73.8,47),[(77,46.4,81.5,46.4,85.5,46.8),(86.6,47.6),
               (85.1,49,85.5,50,86.8,50.6),(86.9,51.2),(85,52.6,85.6,53.7,87,54.2),
               (87.6,57.3),(86.1,59.1),(73.3,59.1),(72.3,57.5),(73.2,51.7)],skin,INK)
        p.path((74.5,48.4),[(77.3,47.4,82.5,47.4,85.5,48)],edge=hi,width=2)
        p.poly([(76.4,49.2),(82.3,49),(83.7,50.1),(83.8,55.8),(82.4,57.4),
                (75.7,57.5),(74.8,56.5),(75.3,50.5)],shadow,None)
        for row in range(4):
            for col in range(3):
                x=76.7+2.2*col+(row%2)*.45
                y=50.5+1.7*row
                p.line([(x-.35,y+.35),(x+.35,y-.35)],"#73757a",2)
        p.line([(73.5,57.7),(74.1,58.2),(85.4,58.2)],"#6b6c72",2)
    elif v==3:
        wound_band(p,[
            ((74.55,47.45),(72.88,57.4)), ((76.58,47.62),(74.90,58.02)),
            ((83.44,46.12),(83.63,56.48)), ((85.05,46.47),(85.29,56.92)),
            ((85.6,47.25),(85.64,57.65))],
            ("#b9a387","#a08b71","#89765e","#726353","#6a5e51"),(.29,.62))
    else:
        for y in (49.3,51.4,53.5,55.6):
            x=77
            p.line([(x,y+.6),(82.8,y-.6)],shadow,2)
            p.line([(x+.3,y+.95),(82.4,y-.17)],hi)
        p.bolt(82.7,57.1,.62)
    p.line([(73.2,59),(85.5,59)],LOW,2)


def receiver(p,v):
    base,hi,shade=[(STEEL,EDGE,LOW),("#687786","#aeb6b4","#505d6b"),
                   ("#99a4a4","#ced0c1","#687680"),("#646c78","#a0a9ad","#4a5261")][v]
    # The guard and trigger stay behind the forward handguard.
    p.path((85,42),[(88,42),(88.5,51),(91,51.9,96,51.5,97.5,51.1),
           (99.5,50.2,100,47.5,100,43),(102.1,43),(102.1,50.7,100.4,53.5,97.8,54),
           (88.5,54.5),(86.1,53.1)],shade,INK,2)
    p.path((89.8,42.7),[(92.3,42.7),(90.5,46,91.1,48.4,93.1,49.7),
           (90.5,50,88.7,47.4,89.8,42.7)],DARK,INK)
    p.line([(89.1,52.6),(96.4,52.5),(99,51.7)],EDGE)
    # Short barrel with rolled collar and a recessed dark end.
    p.poly([(125,30.3),(131,30.3),(132.3,31.6),(143.5,31.6),(145.3,32.7),
            (145.3,37.8),(143.7,39),(131.7,39),(130.2,40),(125,40)],shade,INK)
    p.poly([(125.7,30.2),(129.7,30.2),(131.2,31.7),(131.2,38.7),(130,40),
            (125.7,40)],base,INK)
    p.line([(126.8,31),(129.3,31),(130.3,32.2)],hi,2)
    for x in (127.2,128.4,129.6):
        p.line([(x,32.4),(x,38.3)],shade,2)
    p.line([(132,32.5),(142.7,32.5)],hi,2)
    p.line([(132.3,37.7),(142.3,37.7)],base,2)
    p.poly([(135,34),(141.4,34),(142.4,35),(141.7,36),(135,36)],DARK,INK)
    p.line([(135.8,36.5),(140.7,36.5)],STEEL)
    p.line([(144.2,33),(144.2,37.7)],INK,2)
    # Top cover is shared by finishes. Keep a quiet middle band for the markings.
    p.poly([(57,27),(59,25),(124.5,25),(127.5,27.8),(127.5,40.6),
            (125.3,43.1),(104,43.1),(101.5,45.4),(75.4,45.4),(73.6,44.2),(58.3,44.2),
            (56.9,42.3)],base,INK)
    p.poly([(57.8,39.9),(73.8,40.2),(76,42.4),(100.3,42.4),(103.2,39.8),
            (126.8,39.8),(125,42.6),(103.8,42.6),(101.2,44.6),(75.6,44.6),
            (73.3,43.5),(58.6,43.5)],shade,None)
    p.poly([(58.4,27),(60,25.4),(124.4,25.4),(126.6,27.9),(126.3,29.1),
            (58.5,29.1)],shade,INK)
    p.line([(59.8,26.2),(123.9,26.2),(125.7,27.5)],hi,2)
    for x in (91,95,99,103,107,111):
        p.poly([(x,25.4),(x+.5,24.1),(x+2.9,24.1),(x+3.4,25.4)],DARK,INK)
        p.line([(x+.8,24.35),(x+2.7,24.35)],STEEL)
    p.poly([(116,25),(116.5,20.6),(117.4,19.8),(120.5,19.8),(122,23),
            (124,23.5),(124.4,25.6)],shade,INK)
    p.line([(117,22.7),(117.8,20.6),(120,20.6)],hi,2)
    p.bolt(120,23.7,.68)
    # Stamped rear panel and the lip of its inset opening carry the midtone.
    p.line([(58.5,30),(96.1,30)],hi,2)
    p.poly([(58.8,31),(60.3,30.7),(76.5,30.7),(77.2,31.5),(77,34.8),
            (76,35.4),(59.2,35.4)],base,shade)
    p.line([(60.6,31.2),(73.4,31.2)],hi)
    p.line([(64,33.7),(69,33.7)],shade)
    p.line([(70,33.7),(71.4,33.7)],shade)
    p.line([(59,36.7),(82.4,36.7),(84,37.3),(95.5,37.3)],shade,2)
    p.poly([(79,30.1),(95,30.1),(96,31.4),(95.8,35.7),(94.8,36.6),
            (79.7,36.6),(78.3,35.4),(78.3,31.2)],shade,INK)
    p.poly([(80,31.1),(94.8,31.1),(94.8,34.5),(93.6,35.4),(80.1,35.4)],DARK,None)
    p.poly([(86,32.2),(95.3,32.2),(95.3,33.9),(86,33.9),(85.2,33)],STEEL,INK)
    p.line([(86.8,32.55),(94.9,32.55)],hi)
    p.line([(80,36.75),(94.5,36.75)],hi)
    p.poly([(68.6,40),(71.5,37.5),(72.8,37.5),(76.4,40),(75.6,41.1),(72.2,39.3),
            (70.2,41)],LOW,INK)
    p.line([(69.6,40.2),(72,38.2),(74.8,40)],EDGE)
    for x,y in [(60,31.8),(63.9,40),(94.5,40.9)]:
        p.bolt(x,y,.9)
    p.poly([(78.4,40.4),(86.8,40.4),(88.5,41.2),(88.1,42.6),(79.4,42.6),
            (78.2,42)],shade,None)
    p.line([(79.3,40.7),(85.8,40.7)],base)
    p.bolt(88.7,39.8,.73)
    # Side handguard with a raised sill and metal showing on its slot edges.
    p.poly([(98,29),(124.5,29),(126.5,30.4),(126.5,39.6),(124.9,41.6),
            (99,41.6),(97.4,40.1),(97.4,30.2)],base,INK)
    p.line([(98.3,32),(98.3,30.4),(99.4,29.7),(124.2,29.7)],hi,2)
    p.poly([(98.1,38.8),(125.9,38.8),(124.7,41),(99.2,41)],shade,None)
    for x in (102,109,116):
        p.poly([(x,36.1),(x+2.7,32.7),(x+6,32.7),(x+6.1,33.4),
                (x+3.5,36.7),(x,36.7)],DARK,INK)
        p.line([(x+.5,37),(x+3.6,37),(x+6.4,33.6)],hi)
    for x,y in [(99.8,32),(123.7,38.1)]:
        p.bolt(x,y,.76)
    if v==3:
        p.poly([(98.5,30.1),(113.8,30.1),(115,31.4),(115,39.7),(113.7,40.7),
                (98.5,40.7),(97.5,39.4),(97.5,31.4)],DARK,INK)
        for x,y in ((98.9,31.5),(113.5,31.5),(98.9,39.2),(113.5,39.2)):
            p.bolt(x,y,.5,True)
        p.line([(98.3,31.4),(99,30.8),(113.3,30.8)],BRONZE)
        p.poly([(99.4,38.4),(104.6,32.6),(107.7,36),(109.8,33.8),(113.6,38.6),
                (109.6,35.7),(107.6,38.1),(104.7,35.3)],BRONZE,None)
        p.line([(100.7,37),(104.55,33.1),(106,34.9)],GOLD,2)
        p.line([(110,34.4),(112,36.7)],GOLD)
    elif v==1:
        for x,y in ((61,29.9),(68,42.4),(87,37.3),(116,27.3)):
            p.line([(x,y+.2),(x+1.7,y-.1)],"#b1ada0")
    elif v==2:
        for x in (61,62.6,64.2):
            p.line([(x,33),(x+.7,33)],shade,2)


PAINTERS = (magazine, stock, optic, grip, receiver)


def layers():
    result = []
    for paint in PAINTERS:
        for variant in range(4):
            plate = Plate(SIZE, (0,0), (SCALE,SCALE))
            paint(plate, variant)
            result.append(plate.image)
    return result


def export():
    masters = layers()
    pieces = [(im.getbbox(), im.crop(im.getbbox())) for im in masters]
    lines = pack_layers(pieces, 512, OUT / "preview.png")
    (OUT / "atlas_layout.gd").write_text("# Generated by counter_art.py in native texture pixels.\nextends RefCounted\n\n" + "\n".join(lines) + "\n")
    icons = Image.new("RGBA",(64,48*15))
    for slot, paint in enumerate(PAINTERS):
        for variant in range(1,4):
            left,top,right,bottom = pieces[slot*4+variant][0]
            zoom = min(56/(right-left),39/(bottom-top))
            origin = (32-(left+right)*zoom/2,24-(top+bottom)*zoom/2)
            icon = Plate((64,48),origin,(SCALE*zoom,SCALE*zoom))
            paint(icon,variant)
            icons.paste(icon.image,(0,48*(slot*3+variant-1)))
    icons.save(OUT / "icons.png")


if __name__ == "__main__":
    export()
