"""Ridge Arms pump shotgun. Native plates based on characters/items/art/shotgun_concept.png."""
from pathlib import Path
import sys
from PIL import Image

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from pixel_plate import Plate, pack_layers, wound_band

INK,DARK,SHADE,STEEL,EDGE,GLINT = "#393941","#464b55","#59636d","#77848c","#9fa9a8","#c5c6b9"
WOOD,LOW,RED,CHEST,HONEY = "#574039","#6c4d3e","#8c5e46","#aa7852","#c79a68"
BRASS,GOLD = "#ab8456","#d8ba82"
CLEAR = (0,0,0,0)
PREVIEW = ((610,226),(24,50),(7.75,6.9))
HELD = ((162,72),(8,16),(2,2))


def fixed(p):
    # The long edges share scanlines through the entire exposed span.
    p.poly([(34.6,3.3),(37.5,3.04),(72.42,3.04),(72.8,3.45),
            (72.8,5.77),(72.42,6.07),(36.3,6.07)],SHADE,INK)
    p.box(39,3.29,71.94,3.97,"#96a0a1")
    p.box(39,5.39,71.94,5.85,DARK)
    p.line([(41.15,3.44),(55,3.44)],"#b6bbb4")
    p.poly([(39.9,3.23),(42.55,3.23),(42.95,3.68),(42.95,5.48),
            (42.55,5.86),(39.9,5.86)],STEEL,DARK)
    p.line([(40.35,3.48),(42.34,3.48)],EDGE)
    p.poly([(40.18,5.07),(42.29,5.07),(42.71,4.7),(42.71,5.41),
            (42.42,5.64),(40.18,5.64)],SHADE,None)
    p.line([(43.18,4.81),(57.55,4.81)],"#717d85")
    p.line([(64.2,3.52),(68.1,3.52)],EDGE)
    p.line([(60.96,5.60),(70.91,5.60)],"#535b65")
    p.poly([(71.94,3.23),(72.54,3.22),(72.86,3.61),(72.86,5.77),(72.51,6.12),
            (71.92,6.11)],SHADE,INK)
    p.line([(72.17,3.64),(72.48,3.62)],EDGE)
    p.path((23.9,10.1),[(25.25,10.32),(24.87,13.66),(25.46,15.14,28.61,15.08,29.72,14.42),
           (31.1,13.7,31.49,12.05,31.51,10.01),(33.04,10.11),(32.9,13.55,31.5,15.19,30.39,15.81),
           (28.53,16.78,25.1,16.35,24.39,15.62),(23.41,14.59,23.6,12.17,23.9,10.1)],SHADE,INK)
    p.poly([(24.47,14.49),(24.98,15.01),(25.85,15.37),(27.09,15.54),
            (28.27,15.54),(29.1,15.37),(28.38,15.77),(26.94,15.85),
            (25.65,15.65),(24.89,15.29)],STEEL,None)
    p.path((27.31,10.55),[(28.78,10.5),(28.51,11.89,27.54,13.06,26.36,13.64),
           (26.01,13.54),(26.91,12.57,27.43,11.72,27.31,10.55)],STEEL,INK)
    p.path((31.89,11.72),[(31.78,13.55,30.79,14.99,29.3,15.54)],edge=STEEL)
    p.line([(27.66,11.39),(27.39,12.19),(26.87,12.81)],EDGE)


def tube(p,v):
    end=(63.7,59.45,72.05,64.45)[v]
    p.poly([(35.1,7.33),(end-.94,7.33),(end,8.15),(end,9.68),
            (end-.94,10.59),(35.1,10.59)],SHADE,INK)
    p.box(36,7.76,end-.94,8.43,"#94a09f")
    p.box(36,9.64,end-.94,10.31,DARK)
    w=2.7 if v==3 else 1.05
    p.line([(end-w-3.14,8.69),(end-w-.48,8.69)],STEEL)
    if v==1:
        p.line([(end-2.24,8.04),(end-2.24,9.75)],DARK)
    elif v==2:
        p.poly([(63.05,8.75),(69.52,8.75),(70.07,8.94),(69.66,9.16),
                (63.47,9.16)],"#65717a",None)
    p.path((end-w,7.44),[(end-w+.36,7.01),(end-.57,7.01),(end+.16,7.46),(end+.41,8.19),
           (end+.39,9.63),(end+.14,10.3),(end-.44,10.77),(end-w+.27,10.77),(end-w,10.31)],STEEL,DARK)
    p.line([(end-w+.23,7.74),(end-w+.52,7.46),(end-.51,7.46)],EDGE)
    p.line([(end-w+.34,10.29),(end-.51,10.29),(end+.05,9.75)],SHADE)
    p.poly([(end-.32,7.62),(end+.13,8.22),(end+.13,9.59),
            (end-.32,10.09)],SHADE,None)
    if v==3:
        for x in (end-1.95,end-1.34,end-.73):
            p.line([(x,7.91),(x,9.98)],SHADE)
    # A single shaded strap bridges barrel and lower tube.
    x=min(61.0,end-w-.92)
    p.poly([(x-.73,5.47),(x+.55,5.45),(x+.88,6.12),(x+.76,9.58),
            (x+.39,10.32),(x-.68,10.27),(x-.93,9.74)],SHADE,DARK)
    p.line([(x-.56,6.02),(x+.32,5.96)],EDGE,2)
    p.poly([(x-.62,6.46),(x+.44,6.46),(x+.44,7.67),
            (x-.19,7.67),(x-.62,7.28)],STEEL,None)
    p.bolt(x,8.92,.33)


def pump(p,v):
    l=(39.65,41.15,39.1,39.65)[v]
    r=(58.58,55.38,59.1,58.58)[v]
    top=(6.68,6.92,6.61,6.68)[v]
    bottom=(13.36,12.78,14.45,13.46)[v]
    mid=(CHEST,"#986545","#946047",CHEST)[v]
    light=(HONEY,"#bd8a59","#b98562",HONEY)[v]
    # The lower arris stays straight through the hand's travel. The wide
    # fore-end gains depth through its lower face, not an inflated highlight.
    bevel=.82 if v==2 else .57
    p.poly([(l,top+.73),(l+.91,top),(r-.75,top),(r,top+.62),
            (r,bottom-1.06),(r-1.35,bottom),(l+1.12,bottom),(l,bottom-.86)],mid,WOOD)
    p.poly([(l+.19,top+.81),(l+1.04,top+.16),(r-.9,top+.16),
            (r-.52,top+.48),(r-1.15,top+bevel),(l+1.25,top+bevel)],light,None)
    p.poly([(l+.25,bottom-1.48),(l+1.3,bottom-1.25),(r-1.47,bottom-1.25),
            (r-.23,bottom-1.77),(r-.23,bottom-1.13),(r-1.41,bottom-.17),
            (l+1.18,bottom-.17),(l+.25,bottom-.93)],LOW,None)
    # One lengthwise facet carries through the wood, under the grooves and wrap.
    p.poly([(l+.92,top+1.47),(l+1.66,top+.93),(r-2.73,top+.93),
            (r-4.27,top+1.22),(l+4.1,top+1.22),(l+2.48,top+1.58)],
           ("#b88960","#ab7950","#a46f51","#b88960")[v],None)
    p.line([(l+1.44,bottom-1.51),(l+5.6,bottom-1.51)],RED)
    p.line([(r-6.6,bottom-.57),(r-2.1,bottom-.57),(r-1.38,bottom-.93)],WOOD)
    if v==0:
        for y in (8.38,10.03):
            p.poly([(l+2.25,y+.42),(l+2.78,y),(r-2.21,y),(r-1.96,y+.25),
                    (r-2.48,y+.74),(l+2.28,y+.74)],LOW,WOOD)
            p.line([(l+2.74,y+.84),(r-2.65,y+.84)],light)
            p.poly([(l+2.61,y+.46),(l+3.0,y+.22),(r-2.58,y+.22),
                    (r-3.18,y+.43),(l+5.66,y+.43)],"#553f36",None)
        p.path((l+1.19,11.94),[(l+3.63,11.3,l+7.04,11.84,l+9.41,11.48),
               (l+11.62,11.39),(l+9.36,11.81),(l+3.21,11.93)],RED)
        p.line([(r-5,7.64),(r-2.14,7.64),(r-1.48,8.12)],RED)
    elif v in (1,2):
        for i in range(3 if v==1 else 5):
            x=l+2.42+i*(3.55 if v==1 else 3.15)
            p.poly([(x,top+1.31),(x+.38,top+1.03),(x+1.3,top+1.03),
                    (x+1.44,top+1.35),(x+1.16,bottom-1.84),(x+.84,bottom-1.55),
                    (x+.13,bottom-1.55)],RED,LOW)
            p.line([(x+1.48,top+1.44),(x+1.21,bottom-1.82)],light)
            p.poly([(x+.19,top+1.61),(x+.55,top+1.22),(x+1.1,top+1.22),
                    (x+.66,top+1.68),(x+.46,bottom-2.11),(x+.23,bottom-1.95)],LOW,None)
    else:
        wound_band(p,[
            ((43.5,6.58),(53.45,6.57)), ((43.15,7.51),(53.85,7.50)),
            ((43.91,11.22),(54.74,10.85)), ((44.25,12.86),(54.78,12.45)),
            ((44.57,13.55),(54.35,13.52))],
            ("#a4a48a","#8b8e73","#787e66","#626a57","#5e6252"),(.31,.65))
        p.poly([(52.45,7.68),(53.83,7.47),(54.20,9.32),(53.84,9.67),
                (53.57,8.32)],"#797f69",None)
        p.line([(45.02,11.47),(45.76,11.40),(46.38,11.19)],"#95977b")
    for x in (l+.09,r-.89):
        p.poly([(x,top+.85),(x+.32,top+.55),(x+.72,top+.75),
                (x+.72,bottom-1.27),(x+.36,bottom-.95),(x,bottom-1.26)],SHADE,DARK)
        p.line([(x+.18,top+1.05),(x+.49,top+.88)],EDGE)
        p.line([(x+.20,top+1.44),(x+.20,top+2.42)],STEEL)
        if p.scale[0]>=4:
            p.bolt(x+.36,bottom-2.36,.24)



def stock(p,v):
    x=(0,3,-2,-1.7)[v]
    heel=(19.85,17.9,20.55,19.5)[v]
    mid=(CHEST,"#b38761","#8f604a",STEEL)[v]
    top=(HONEY,"#cca47a","#b68763",EDGE)[v]
    if v==3:
        p.path((x,6.86),[(x+.7,6.02),(12.5,6.02),(15.28,6.16,16.65,7.8,18.8,7.98),
               (23.6,7.59),(25.14,9.24),(24.74,13.25),(22.2,16.97),(19.0,17.01),
               (17.43,15.55),(17.1,13.98),(14.74,13.98),(x+1.7,heel),(x,heel-.45)],SHADE,INK)
        p.path((x+2.0,8.07),[(10.9,8.07),(12.91,8.21,14.46,9.21,15.36,10.5),
               (15.63,11.44),(14.55,12.16),(x+2.0,16.73)],CLEAR,INK)
        p.path((x+.8,6.59),[(12.02,6.58),(14.82,6.66,16.14,8.53,18.71,8.66),
               (22.76,8.23),(22.55,8.99),(18.38,9.31),(15.43,9.01,14.27,7.55,11.9,7.45),
               (x+.8,7.48)],STEEL)
        # Translate the cutout's edge by one row to keep the rim even.
        rim=[p.point(*pt) for pt in [(x+2.0,16.73),(14.55,12.16),(15.63,11.44)]]
        p.draw.line([(px,py+1) for px,py in rim],fill=STEEL)
        p.poly([(17.95,9.63),(21.89,9.08),(23.11,10.28),(22.47,12.44),(20.77,15.59),
                (19.54,15.69),(18.73,14.72)],DARK,INK)
        p.bolt(20.32,11.13,.53)
        p.line([(x+2.32,17.87),(9.57,14.75),(11.04,14.2)],DARK)
        p.poly([(16.02,11.51),(17.09,11.81),(17.61,13.41),(16.74,13.41),
                (15.44,12.61)],STEEL,None)
        p.line([(18.62,10.12),(19.02,13.32),(19.63,14.48)],SHADE)
        p.line([(x+2.61,6.9),(7.35,6.9)],EDGE)
    else:
        comb=[(x+1.12,5.97),(11.95,5.97),(14.26,6.59),(16.73,7.76),
              (18.26,7.94),(22.21,7.48),(24.25,8.16),(25.35,9.85)]
        profile=comb+[(24.85,13.65),
               (22.3,16.9),(19.88,17.35),(18.55,17.12),(17.39,15.09),
               (16.76,14.04,15.18,13.86,13.88,14.48),(x+2.61,heel-.16),
               (x+.38,heel),(x,heel-.42),(x,7.07)]
        p.path((x,7.07),profile,LOW,WOOD)
        # The flat side stops at the shadow. One continuous dark face
        # reaches the toe, without a sliver of base colour along the slope.
        face=[(24.5,12.15),(22.32,14.98),(20.36,15.65),(19.57,15.29),(18.45,13.83),
              (17.36,12.72,15.86,12.49,13.73,13.13),(11.32,14.01),
              (x+3.19,heel-2.2),(x+.78,heel-1.67)]
        p.path((x,7.07),comb+face,mid)
        p.path((x,7.07),profile,edge=WOOD)
        p.poly([(x+.55,7.27),(x+1.47,6.24),(11.82,6.24),(14.07,6.85),
                (16.58,8.02),(18.15,8.27),(21.88,7.89),(21.46,8.26),
                (17.93,8.71),(16.38,8.46),(13.86,7.29),(11.62,6.88),(x+1.92,6.88)],top,None)
        grain=("#895a40","#996e50","#714c3c")[v]
        honey=("#c59160","#cda077","#ae7c59")[v]
        # Two interlocking grain ribbons follow the taper from heel to wrist.
        p.path((x+1.66,9.51),[(x+4.28,8.87,9.53,9.18,11.86,8.50),
               (13.28,8.09),(12.57,8.76,10.18,9.37,8.49,9.43),
               (x+4.02,9.7),(x+1.66,9.98)],honey)
        p.path((x+2.35,12.72),[(x+4.26,12.08,9.02,10.76,10.92,10.65),
               (12.94,10.59),(11.52,10.86),(10.04,10.98,6.42,11.97,x+4.08,12.53)],grain)
        p.path((x+3.08,13.51),[(x+4.48,12.96,9.72,11.12,13.15,11.47),
               (11.62,11.55,9.56,11.95,8.18,12.43),(x+3.08,13.51)],grain)
        p.path((x+2.35,14.29),[(x+4.27,13.24,7.89,12.37,10.42,12.11),
               (12.32,11.87),(11.38,12.12,10.32,12.32,9.23,12.55),
               (7.23,13.0,5.99,13.93,x+3.09,14.2)],honey)
        p.path((x+3.27,15.15),[(x+5.40,13.86,9.13,13.04,11.25,12.79),
               (9.31,13.42,7.22,13.75,x+5.01,14.72)],grain)
        p.path((x+2.24,8.82),[(x+4.20,8.07,9.94,7.96,11.84,8.48),
               (10.04,8.22,6.04,8.51,x+3.05,9.06)],"#b68860" if v!=2 else "#a77958")
        p.path((x+2.38,15.63),[(7.02,14.11,11.74,12.35,14.51,12.17)],edge="#896247")
        p.path((x+2.19,heel-2.0),[(x+3.38,heel-2.56),(11.86,13.14),
               (14.36,12.55,15.87,12.24,17.04,12.46),(16.04,12.48),
               (14.7,12.53,13.24,13.09,12.0,13.56),(x+3.2,heel-2.14)],grain)
        p.path((14.31,10.33),[(16.47,10.39,18.08,9.38,19.12,8.83),
               (20.31,8.67),(19.24,9.11),(17.61,10.29,16.14,10.66,14.31,10.61)],honey)
        p.path((18.95,12.31),[(20.3,10.74,21.79,10.45,23.03,10.55),
               (23.15,11.53),(21.68,12.19,20.58,13.77,19.95,14.68)],RED,LOW)
        p.line([(19.42,12.43),(20.47,11.49),(21.38,11.04)],honey)
        p.line([(19.93,13.38),(20.55,12.42),(21.53,11.63)],grain)
        p.path((17.22,14.0),[(18.21,14.58,18.65,15.87,19.65,16.43),
               (21.31,16.18)],edge=WOOD)
        if v!=2:
            p.bolt(x+2.36,8.01,.43,True)
        p.bolt(x+2.35,heel-1.47,.37,True)
        if v==1:
            p.line([(x+2.09,14.46),(x+4.0,13.71),(8.81,13.09)],honey)
        if v==2:
            p.path((x+1.64,heel-1.07),[(6.58,16.94,11.2,13.07,15.49,12.97)],edge=top,width=2)
            p.bolt(x+2.4,8.72,.43,True)
    pad_top=6.19 if v==3 else 5.97
    p.poly([(x-.15,pad_top+.85),(x+.55,pad_top),(x+1.19,pad_top),
            (x+1.32,heel-.49),(x+.76,heel+.03),(x-.11,heel-.16)],DARK,INK)
    p.line([(x+.27,pad_top+1.01),(x+.27,heel-1.0)],STEEL)
    p.box(x+.49,pad_top+1.19,x+.91,heel-3.46,SHADE)
    for y in (pad_top+2.56,heel-2.05):
        p.line([(x+.32,y),(x+.87,y)],DARK)
    p.poly([(21.51,7.59),(22.69,6.96),(24.65,8.19),(25.28,9.95),(24.81,11.72),
            (23.78,12.44),(22.01,11.22)],SHADE,DARK)
    p.line([(21.95,7.97),(22.68,7.54),(23.46,8.13)],EDGE)


def optic(p,v):
    if v in (0,1):
        x=69.85
        c="#a39781" if v==0 else "#c9bc98"
        p.path((x-.94,3.22),[(x-.79,2.79),(x-.21,2.46),(x+.59,2.46),(x+1.12,2.87),
               (x+1.16,3.24),(x+.82,3.43),(x-.68,3.43)],SHADE,INK)
        p.line([(x-.64,2.95),(x-.18,2.68),(x+.56,2.69)],EDGE)
        top=1.93 if v==0 else 1.65
        p.draw.ellipse((p.point(x-.43,top),p.point(x+.73,2.83)),fill=c,outline=DARK)
        p.path((x-.23,top+.40),[(x-.17,top+.16,x+.05,top+.12,x+.21,top+.14),
               (x+.37,top+.24),(x+.13,top+.29),(x-.13,top+.50)],"#e4dbbd")
        p.line([(x+.10,2.62),(x+.48,2.53)],"#a6997b")
        if v==1:
            p.line([(x-.37,3.08),(x+.65,3.08)],BRASS)
        return
    if v==2:
        p.path((28.76,1.14),[(28.91,-.96),(29.66,-2.27,30.4,-2.71,31.53,-2.76),
               (33.18,-2.72,34.14,-1.55,34.19,-.19),(34.18,1.35)],STEEL,INK)
        p.draw.ellipse((p.point(30.15,-1.76),p.point(33.18,.69)),fill=CLEAR,outline=DARK)
        p.line([(29.38,-.73),(29.99,-1.73),(30.95,-2.27),(31.98,-2.31)],EDGE,2)
        p.line([(32.76,-2.03),(33.46,-1.52),(33.81,-.72)],SHADE)
        for x in (28.56,33.8):
            p.poly([(x,.88),(x+.1,-1.31),(x+.62,-1.47),(x+.94,-.85),(x+.99,1.43)],SHADE,INK)
    else:
        p.poly([(28.02,1.06),(28.02,-3.1),(29.15,-4.28),(35.46,-4.28),
                (36.37,-3.37),(36.37,1.34)],SHADE,INK)
        p.poly([(29.14,-.71),(29.14,-2.66),(29.96,-3.36),(34.96,-3.36),
                (35.31,-2.93),(35.31,-.71)],"#ac8052",DARK)
        p.poly([(29.47,-1.08),(29.47,-2.48),(30.11,-3.03),(32.2,-3.03),
                (30.69,-1.08)],"#d8b77a",None)
        p.line([(28.45,-2.93),(29.35,-3.88),(32.13,-3.88)],EDGE,2)
        p.poly([(33.35,-1.01),(34.44,-2.38),(34.99,-2.65),(34.99,-1.01)],
               "#906947",None)
        p.line([(29.68,-.40),(35.11,-.40)],STEEL)
        p.line([(30.11,.17),(35.28,.14)],DARK,2)
    right=34.96 if v==2 else 36.76
    p.poly([(28.14,1.05),(right-.44,1.02),(right,1.47),(right-.12,2.57),
            (right-.69,2.84),(28.42,2.82),(27.88,2.38)],SHADE,INK)
    p.line([(28.49,1.48),(right-.61,1.43)],EDGE,2)
    p.bolt(29.22,2.04,.37)
    p.bolt(right-1,2.04,.37)
    p.line([(30.11,2.29),(right-1.85,2.29)],DARK)


def side(p,v,state=2,taken=False):
    if v==0:
        p.bolt(31.45,8.33,.38)
        return
    if v==3:
        p.path((31.25,6.99),[(31.87,6.48),(36.43,6.43),(37.08,7.04),(36.98,9.3),
               (36.37,9.79),(31.78,9.8),(31.2,9.21)],"#8e7457",INK)
        p.line([(31.71,7.18),(32.03,6.88),(36.27,6.84)],GOLD)
        p.poly([(32.19,7.5),(35.87,7.46),(36.13,7.74),(36,8.88),(32.15,8.94)],DARK,INK)
        p.line([(32.28,9.13),(35.79,9.13)],BRASS)
        for x in (32.55,34.04,35.52):
            p.line([(x,7.08),(x,7.25)],"#695845")
        if state < 2:
            p.box(32.47,7.68,35.71,8.68,("#994a42",BRASS)[state])
            p.line([(32.64,7.85),(35.34,7.81)],("#c87a61",GOLD)[state])
        p.bolt(36.54,9.11,.23)
        return
    count=2 if v==1 else 3
    pitch=2.9 if v==1 else 2.29
    left=30.54 if v==1 else 30.06
    right=left+count*pitch+.22
    leather=v==1
    p.path((left-.58,5.57),[(left,5.15),(right-.24,5.01),(right+.31,5.55),(right+.42,9.48),
           (right-.12,10.39),(left+.06,10.53),(left-.56,9.92)],"#664c41" if leather else "#5f6455",INK)
    for i in range(count):
        x=left+i*pitch
        if leather and (i or not taken):
            p.poly([(x+.33,6.86),(x+.3,4.96),(x+.66,4.56),(x+1.75,4.54),
                    (x+2.07,4.93),(x+2.06,6.82)],"#a15849",DARK)
            p.box(x+.29,4.55,x+2.09,5.16,BRASS,DARK)
            p.line([(x+.53,4.64),(x+1.67,4.64)],GOLD)
        body,hi,low=("#96694f","#bd916a","#6e5141") if leather else ("#898b72","#b0ab89","#69715e")
        p.path((x,6.19),[(x+.51,5.86),(x+pitch-.57,5.79),(x+pitch-.21,6.04),
               (x+pitch-.07,9.36),(x+pitch-.51,10.03),(x+.48,10.09),(x+.06,9.67)],body,low)
        p.path((x+.18,6.43),[(x+.71,6.16,x+pitch-.63,6.13,x+pitch-.37,6.35),
               (x+pitch-.28,6.91),(x+.26,7.06)],hi)
        p.path((x+.27,8.98),[(x+.8,9.33,x+pitch-.65,9.2,x+pitch-.24,8.81),
               (x+pitch-.24,9.42),(x+pitch-.58,9.79),(x+.46,9.83)],low)
        p.line([(x+.42,7.67),(x+.58,8.46)],hi)
        if leather:
            p.line([(x+pitch-.55,7.24),(x+pitch-.52,8.93)],low)
            for y in (7.46,8.16,8.85):
                p.line([(x+pitch-.79,y),(x+pitch-.77,y+.18)],"#bb9270")
        else:
            p.poly([(x+.26,7.37),(x+.85,7.74),(x+pitch-.36,7.25),
                    (x+pitch-.36,7.54),(x+.86,8.09)],low,None)
            p.line([(x+.65,9.53),(x+pitch-.64,9.42)],"#91937b")
        if leather and taken and i==0:
            p.line([(x+.42,6.21),(x+1.82,6.13)],DARK,2)


def finish(p,v):
    mid,roof,hi,shade=[(STEEL,"#929e9e","#b9c0b9",SHADE),
                       ("#617084","#84929e","#b0b9b7","#4b5666"),
                       ("#7b887c","#97a497","#b6bcab","#56645b"),
                       ("#656a75","#889298","#b3b7af","#4c535d")][v]
    # Keep the large metal side planar; a narrow separate strip describes
    # the upper bevel, with a short highlight only on the lit part of its edge.
    p.poly([(21.6,3.54),(23.13,2.09),(38.94,2.09),(40.32,3.0),
            (40.32,8.76),(38.0,11.07),(37.33,11.38),(23.21,11.38),
            (21.6,10.47)],mid,INK)
    p.poly([(21.83,3.69),(23.27,2.33),(38.83,2.33),(40.03,3.1),
            (40.03,3.33),(23.41,3.33),(21.84,4.35)],roof,None)
    p.line([(22.22,3.58),(23.32,2.55),(31.16,2.55)],hi)
    p.poly([(23.82,3.65),(29.33,3.65),(28.56,4.36),(23.13,4.36)],roof,None)
    p.line([(34.9,3.46),(39.43,3.46)],shade)
    p.poly([(22.52,5.26),(23.51,4.48),(26.88,4.48),(26.56,4.74),
            (23.72,4.74),(22.52,5.55)],shade,None)
    for x in (24.88,25.91,26.94):
        p.poly([(x,5.83),(x+.61,4.87),(x+.91,4.87),(x+.32,5.83)],shade,None)
        p.line([(x+.48,5.83),(x+.99,4.99)],roof)
    p.path((37.86,4.78),[(38.21,4.38),(39.72,4.29),(39.96,4.67),(39.77,7.48),
           (39.25,8.16),(37.98,8.37)],mid,shade)
    p.bolt(38.99,5.44,.35)
    p.line([(38.33,7.99),(39.08,7.86)],roof)
    p.poly([(21.86,9.82),(23.33,10.55),(36.77,10.55),(37.94,10.32),(40.07,8.33),
            (40.07,8.64),(37.92,10.93),(36.57,11.15),(23.32,11.15),(21.86,10.31)],shade,None)
    p.poly([(29.48,5.4),(30.0,4.9),(36.82,4.9),(37.33,5.4),(37.33,6.07),
            (36.82,6.58),(30.0,6.58),(29.48,6.07)],DARK,INK)
    p.line([(30.12,6.76),(36.72,6.76)],roof)
    p.poly([(32.26,5.32),(36.62,5.32),(36.86,5.56),(36.86,5.92),(31.9,5.92)],shade,None)
    p.line([(32.42,5.29),(35.35,5.29)],roof)
    p.line([(30.15,6.24),(31.76,6.24)],shade)
    p.poly([(28.49,7.13),(29.22,6.41),(29.47,6.78),(37.17,6.78),
            (36.72,7.22),(29.52,7.22),(28.96,7.77),(27.1,7.77),
            (27.35,7.49),(28.2,7.49)],roof,None)
    # The lower facet belongs to the housing; the side pockets mask it as
    # they pass in front. Its top lip shares the cut of the rear shoulder.
    p.poly([(21.92,8.14),(23.42,8.14),(24.22,8.88),(27.84,8.88),
            (28.58,8.15),(30.13,8.15),(30.13,9.17),(36.45,9.17),
            (37.53,8.53),(38.57,8.53),(37.11,10.07),(23.38,10.07),
            (21.92,9.44)],shade,None)
    p.line([(22.19,8.38),(23.27,8.38),(24.08,9.1),(26.52,9.1)],roof)
    p.line([(29.48,9.95),(35.41,9.95),(36.4,9.66)],mid)
    p.path((30.9,8.81),[(31.19,8.27),(34.33,8.20),(34.62,8.47),(34.44,9.01),
           (31.24,9.09)],shade)
    p.line([(31.29,9.15),(34.29,9.06)],roof)
    p.bolt(23.56,7.25,.47)
    p.bolt(28.17,9.37,.35)
    p.line([(24.17,10.28),(27.04,10.29)],roof)
    if v==1:
        for x,y in ((23.91,4.0),(31.28,3.24),(27.26,8.16)):
            p.line([(x,y+.08),(x+.74,y-.06)],"#a4a69b")
        p.line([(23.52,6.34),(24.3,6.15),(25.31,6.15)],roof)
    elif v==2:
        p.line([(24.72,7.2),(25.48,7.16),(25.24,7.86)],hi)
        p.line([(26.04,7.15),(26.71,7.14),(26.69,7.88),(26.04,7.89)],hi)
    elif v==3:
        p.path((24.29,6.65),[(24.69,6.22),(28.14,6.15),(28.59,6.58),(28.54,8.5),
               (28.16,8.85),(24.63,8.89),(24.32,8.55)],"#72604e",shade)
        p.poly([(24.65,8.39),(25.94,6.69),(26.8,7.67),(27.27,7.1),(28.23,8.34),
                (27.29,7.69),(26.75,8.18),(25.96,7.38)],BRASS,None)
        p.line([(25.01,7.99),(25.95,6.89),(26.32,7.29)],GOLD)
        p.line([(24.82,8.55),(27.95,8.55)],BRASS)


PAINTERS=(tube,pump,stock,optic,side,finish)


def layers(surface):
    # Rows 25/26 are the one/zero-shell indicators; row 27 shows the empty leather loop.
    painters=[(fixed,())]
    painters.extend((fn,(v,)) for fn in PAINTERS for v in range(4))
    painters.extend([(side,(3,1)),(side,(3,0)),(side,(1,2,True))])
    images=[]
    for paint,args in painters:
        plate=Plate(*surface)
        paint(plate,*args)
        images.append(plate.image)
    return images


def gate():
    # Same left-up light as the receiver. The roll only exposes its underside,
    # leaving the chosen side carrier visible to the reaching hand.
    sheet=Image.new("RGBA",(28*4,12))
    for frame in range(4):
        p=Plate((28,12),(0,0),(2,2))
        p.path((.2,1.5),[(1.1,.58),(11.7,.35),(13.3,1.0),(13.45,3.71),
               (12.1,4.99),(1.83,5.2),(.34,4.04)],STEEL,INK)
        p.poly([(1.53,1.49),(11.68,1.21),(12.55,1.78),(12.05,3.81),(1.65,4)],DARK,INK)
        y=3.54-.57*frame
        p.poly([(1.78,1.63),(11.79,1.43),(11.8,y-.22),(1.79,y)],SHADE,None)
        p.line([(1.85,y),(11.75,y-.2)],EDGE)
        sheet.paste(p.image,(28*frame,0))
    sheet.save(OUT/"gate.png")


def export():
    lines=["# Generated by draw_parts.py, in native plate pixels.","extends RefCounted",""]
    for name,surface,width in (("preview",PREVIEW,640),("held",HELD,256)):
        pieces=[(im.getbbox(),im.crop(im.getbbox())) for im in layers(surface)]
        layout=pack_layers(pieces,width,OUT/(name+".png"))
        lines.extend(line.replace("PREVIEW",name.upper()) for line in layout)
    (OUT/"atlas_layout.gd").write_text("\n".join(lines)+"\n")
    icons=Image.new("RGBA",(64,48*18))
    for slot,paint in enumerate(PAINTERS):
        for v in range(1,4):
            master=Plate(*PREVIEW)
            paint(master,v)
            l,t,r,b=master.image.getbbox()
            # Keep capacity silhouettes in proportion and tiny sights jewel-sized.
            z=min(55/(r-l),38/(b-t))
            if paint==tube:
                z=min(z,55/(38*PREVIEW[2][0]))
            elif paint==optic and v==1:
                z=min(z,1.32)
            origin=(32+(PREVIEW[1][0]-(l+r)/2)*z,24+(PREVIEW[1][1]-(t+b)/2)*z)
            p=Plate((64,48),origin,tuple(n*z for n in PREVIEW[2]))
            paint(p,v)
            icons.paste(p.image,(0,48*(slot*3+v-1)))
    icons.save(OUT/"icons.png")
    gate()


if __name__=="__main__":
    export()
