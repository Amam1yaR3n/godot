"""Native-pixel service-yard props. The service face of each model points south."""
from math import cos, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "bridge"))
from draw_props import glyphs
from draw_beach import Model, HEADINGS, STEEL, tube, chain, bevel_box, render, turn
from draw_traffic import ink_silhouette

WHITE = ("#b3b1a3", "#dddccd", "#f3f0df")
TRIM = ("#85897f", "#a5aba0", "#c9cabe")
TEAL = ("#3e5e59", "#567972", "#77988a")
RED = ("#934f42", "#bd6c58", "#d6876b")
GREEN = ("#415c4a", "#5c7961", "#78916f")
PLASTIC = ("#3d4542", "#555d56", "#737b70")
YELLOW = ("#bd8942", "#e0ad52", "#efd084")
RUBBER = ("#454945", "#595d55", "#6d7065")
INK = "#505952"
INKS = {"#64685e":WHITE+TRIM, "#4e5953":STEEL, "#394f49":TEAL+GREEN,
        "#764a3e":RED, "#78613e":YELLOW, "#3b433f":PLASTIC+RUBBER}


def freezer():
    m=Model()
    m.box(-21,-10,0,42,20,3.2,TRIM)
    bevel_box(m,0,0,3,44,22,34,.95,WHITE)
    # Two raised doors, separated by the gasket, below the white enamel sign band.
    for x in (-19.8,.6):
        m.part("#a6aa9b")
        m.box(x,11.05,4.8,19.2,.6,15.4,("#93978d","#b1b5a9","#d0d1bf"))
        m.box(x+.8,11.75,5.5,17.6,.4,13.6,WHITE)
    for x in (-6,3):
        chain(m,[(x,12.2,15),(x,13.7,15),(x+3,13.7,15),(x+3,12.2,15)],.72,STEEL)
    # The folded enamel cap has a narrow shaded return above the lettering.
    m.part()
    m.box(-22.5,-11.7,35,45,23.4,2.3,("#b4b4a6","#c6c6b7",WHITE[2]))
    m.part("#b0b2a3")
    bevel_box(m,0,-6.1,37,32,8,6.7,.8,WHITE)
    for y in (-10.3,-1.9):
        for z in (39.5,41.4):
            m.box(2.5,y-.2,z,10.5,.5,.65,TRIM)
    m.part("#a5aa9c")
    m.box(-16.5,-11.5,7,33,.55,22,TRIM)
    m.box(-15.9,-11.9,7.8,31.8,.45,20.7,WHITE)
    for z in (12,15,18,21):
        m.box(-11,-12.2,z,14,.4,.8,TRIM)
    return m


def vending():
    m=Model()
    for x in (-11,8):
        for y in (-8,6):m.box(x,y,0,3.5,3.5,3,RUBBER)
    bevel_box(m,0,0,2.5,28,23,52,1.2,TEAL)
    m.box(-14.15,-10.6,4,1.4,21,48,RED)
    m.box(12.75,-10.6,4,1.4,21,48,RED)
    m.box(-14,-11.4,53,28,22.8,2.3,RED)
    m.box(-12.5,-9.8,55.3,25,19.6,.45,TEAL)
    m.part("#784b42")
    bevel_box(m,0,11.3,3.5,27,2.2,48,1,RED)
    m.box(-11.3,12.55,5,22.6,.4,44.5,TEAL)
    m.part("#384e4b")
    m.box(-10,12.85,15,16,.45,31.4,"#344c4c")
    m.box(7,12.85,15,3.5,.55,30,WHITE)
    for z in (18,23,28,33):
        m.box(7.5,13.5,z,2.4,.5,1.65,RED)
    m.box(7.6,13.5,38,2,.5,4,PLASTIC)
    m.part("#66746c")
    m.box(-8.3,12.9,6.6,15,.6,5.5,TRIM)
    m.box(-7.3,13.55,7.7,13,.4,3.7,"#394644")
    m.part("#47645a")
    m.box(-10.2,-11.7,5.6,20.4,.6,18,TEAL)
    for z in (9,12,15,18):m.box(-8,-12.2,z,16,.55,.8,PLASTIC)
    return m


def bollard():
    m=Model()
    bevel_box(m,0,0,0,10.5,10.5,1.8,.45,YELLOW)
    for x in (-3.8,3.8):
        for y in (-3.8,3.8):m.cylinder((x,y,1.8),.85,.75,.7,"z",STEEL,6)
    for z,r,top,h,mat in [(1.8,3.7,3.7,15.2,YELLOW),(17,3.85,3.85,3,PLASTIC),
                            (20,3.7,3.7,2.5,YELLOW),(22.5,3.7,2.6,2,YELLOW),
                            (24.5,2.6,1.1,.9,YELLOW)]:
        m.cylinder((0,0,z),r,top,h,"z",mat,16)
    return m


def crate_stack():
    m=Model()
    for base,mat in [(0,RED),(12,GREEN)]:
        m.part("#875449" if base==0 else "#46634f")
        m.box(-13,-8,base,26,16,2,mat)
        for x in (-13,11.5):
            for y in (-8,6.5):
                m.box(x,y,base+1.8,1.5,1.5,10.3,mat)
        # Moulded rails, spaced slats and the handhold beneath each short-end lip.
        for y in (-8,7):
            for z,h in [(2,1.5),(6,1.5),(10,2.4)]:
                m.box(-13,y,base+z,26,1,h,mat)
            for x in (-8,-2,4,9):
                m.box(x,y,base+2,1.8,1,4.2,mat)
            for x in (-13,4):
                m.box(x,y,base+6.5,9,1,3.8,mat)
            m.box(-13.4,y-.3,base+11.2,26.8,1.6,1.5,mat)
        for x in (-13,12):
            for z,h in [(2,4.7),(10,2.4)]:m.box(x,-8,base+z,1,16,h,mat)
            for y in (-6,4):m.box(x,y,base+5.5,1,2.3,5,mat)
    m.part()
    for i,x in enumerate((-8,0,8)):
        for j,y in enumerate((-4,4)):
            mat=("#6c563d","#976d49","#ba8c5a") if (i+j)%3 else ("#436253","#62846b","#90a483")
            h=0.9*((i+2*j)%3)
            for z,r,top,length in [(17,2.3,2.3,6),(23,2.3,1.2,2.5),(25.5,1.2,1.2,3+h)]:
                m.cylinder((x,y,z),r,top,length,"z",mat,10)
            m.cylinder((x,y,28.5+h),1.5,1.5,.9,"z",mat,10)
    return m


def hand_truck():
    m=Model()
    for x in (-11.8,8.1):
        m.cylinder((x,-3.6,5),5.3,5.3,3.7,"x",RUBBER,16)
        m.cylinder((x-.25,-3.6,5),2.3,2.3,4.2,"x",STEEL,12)
    tube(m,(-10,-3.6,5),(10,-3.6,5),1.1,STEEL)
    chain(m,[(-7,2,2),(-7,-3.6,33),(-7,-5.6,40),(-5,-6,42),(5,-6,42),
             (7,-5.6,40),(7,-3.6,33),(7,2,2)],1.1,RED)
    tube(m,(-4.8,-6,42),(4.8,-6,42),1.35,PLASTIC)
    for z in (9,19,29):
        y=2-(z-2)*.181
        tube(m,(-7,y,z),(7,y,z),1,RED)
    for x in (-7,7):
        tube(m,(x,-3.6,5),(x,.1,10),.95,RED)
    base=[(-9,1,1.2),(9,1,1.2),(9,12,.5),(7,14,.5),(-7,14,.5),(-9,12,.5)]
    m.part("#636e65")
    m.solid(base,[(x,y,z+1.2) for x,y,z in base],STEEL)
    return m


def dumpster(open_lid=False, worn=False):
    """Steel hopper with two moulded lids on one rear hinge line."""
    m = Model()
    charcoal = ("#3d4945", "#56615a", "#727b6c")
    enamel = ("#3f594c", "#55735c", "#789074")
    for x in (-19, 19):
        for y in (-8, 8):
            # Front casters show their hub; the rear pair have swivelled across the axle.
            if y > 0:
                m.cylinder((x, y - 1.6, 3.3), 3.3, 3.3, 3.2, "y", RUBBER, 14)
                m.cylinder((x, y + 1.7, 3.3), 1.45, 1.45, 0.6, "y", "#a0a18c", 10)
            else:
                m.cylinder((x - 1.6, y, 3.3), 3.3, 3.3, 3.2, "x", RUBBER, 14)
            m.box(x - 1.7, y - 0.9, 4.2, 3.4, 1.9, 4, STEEL)

    def corners(w, depth, z):
        return [(-w, -depth, z), (w, -depth, z), (w, depth, z), (-w, depth, z)]

    base, shoulder = corners(23.5, 11.5, 7), corners(26.5, 13.4, 34.5)
    m.face(base[::-1], enamel)
    for i in range(4):
        j = (i + 1) % 4
        m.face([base[i], base[j], shoulder[j], shoulder[i]], enamel)
    # The floor, inner walls and centre rail are visible under the lifted left lid.
    inner = corners(25, 12.1, 35)
    well = corners(21, 9.5, 16)
    m.face(well, "#33483d")
    for i in range(4):
        j = (i + 1) % 4
        m.face([well[i], well[j], inner[j], inner[i]], "#405648")
    if open_lid:
        # A tied liner sits below the loading lip. The near wall occludes its lower folds.
        outline = [(-23, -3), (-17, -6), (-9, -5), (-4, -1), (-5, 6), (-11, 9), (-21, 7)]
        sack_base = [(x, y, 20) for x, y in outline]
        folds = [(x, y, 26 + (i % 3)) for i, (x, y) in enumerate(outline)]
        m.solid(sack_base, folds, ("#35493e", "#495e4b", "#5b6d55"))
        knot = (-13, 1, 31)
        for i in range(len(folds)):
            m.face(
                [folds[i], folds[(i + 1) % len(folds)], knot], ("#586b55", "#50644f", "#65755c")[i % 3]
            )
        m.box(-14.3, 0.4, 30.7, 3, 1.7, 1.5, "#a29273")
    # Shallow stiffeners belong to the loading face; the rear has hinge straps.
    for x in (-17, 0, 17):
        m.face(
            [(x - 1.35, 11.8, 8), (x + 1, 11.8, 8), (x + 1, 13.8, 33), (x - 1.35, 13.8, 33)], "#758d70"
        )
        m.face(
            [(x + 1, 11.8, 8), (x + 1.9, 11.7, 8), (x + 1.9, 13.6, 33), (x + 1, 13.8, 33)], "#435e4d"
        )
    for x in (-18, 18):
        m.box(x - 2, -14.2, 26, 4, 0.9, 9, "#667d66")
        m.box(x - 3.6, -11.8, 7, 7.2, 1, 2, "#445b4e")
    # Side fork pockets remain open and follow the side wall at a constant height.
    for side in (-1, 1):
        x = side * 25
        for z in (18.5, 24):
            m.box(min(x, x + side * 4), -8.5, z, 4, 17, 1.2, enamel)
        m.box(x + side * 3.3 - 0.6, -8.5, 19, 1.2, 17, 5.2, enamel)
    if worn:
        marks = [
            ([(-12, 12.9, 22), (-9, 12.9, 20), (-5, 12.9, 21), (-9, 12.9, 18.8)], "#41594a"),
            ([(-9, 13.1, 18.8), (-5, 13.1, 21), (-7, 13.1, 19)], "#829077"),
            ([(20, -13.3, 28), (21.8, -13.3, 28), (20.8, -13.3, 23)], "#92765c"),
            ([(25.9, 2, 27), (26, 6, 29), (26, 4, 26)], "#748372"),
        ]
        for points, color in marks:
            m.face(points, color)
    m.part("#4a6150")
    for y in (-13.7, 12):
        m.box(-27, y, 33.3, 54, 1.7, 2.3, enamel)
    for x in (-27, 25.4):
        m.box(x, -13.7, 33.3, 1.6, 27.4, 2.3, enamel)
    m.box(-0.8, -13.5, 34, 1.6, 27, 1.4, enamel)
    for x in (-24, -7, 4, 21):
        m.box(x, -14.75, 33.0, 3, 2.1, 5.8, STEEL)

    hinge_y, hinge_z = -13.5, 38.3
    for left, right in [(-27.4, -0.6), (0.6, 27.4)]:
        m.part("#47564d")
        start = len(m.faces)

        def lid_z(y):
            return hinge_z - (y - hinge_y) * 0.084

        ring = [
            (left + 1, -14),
            (right - 1, -14),
            (right, -12.8),
            (right, 12.8),
            (right - 1, 14),
            (left + 1, 14),
            (left, 12.8),
            (left, -12.8),
        ]
        bottom = [(x, y, lid_z(y)) for x, y in ring]
        m.solid(bottom, [(x, y, z + 1.45) for x, y, z in bottom], charcoal)
        # Rib caps follow the inclined lid, including the level of both ends.
        for offset in (4, 10, 16, 22):
            x = left + offset
            ramp = [(x - 0.8, -10), (x + 0.8, -10), (x + 0.8, 10.2), (x - 0.8, 10.2)]
            m.solid(
                [(u, v, lid_z(v) + 1.4) for u, v in ramp],
                [(u, v, lid_z(v) + 2.05) for u, v in ramp],
                ("#536055", "#697568", "#7d8879"),
            )
        # Front pull and rear hinge knuckles give the player an orientation cue.
        m.box(left + 9.3, 12.2, lid_z(13) + 1.35, 8.2, 1.6, 1.3, "#909585")
        for x in (left + 3, right - 7):
            tube(m, (x, hinge_y, hinge_z + 0.8), (x + 4, hinge_y, hinge_z + 0.8), 1.75, charcoal)
        if open_lid and left < 0:
            angle = radians(50)
            c, s = cos(angle), sin(angle)
            for i in range(start, len(m.faces)):
                pts, color = m.faces[i]
                m.faces[i] = (
                    [
                        (
                            x,
                            hinge_y + (y - hinge_y) * c - (z - hinge_z) * s,
                            hinge_z + (y - hinge_y) * s + (z - hinge_z) * c,
                        )
                        for x, y, z in pts
                    ],
                    color,
                )
    return m


def native_details(key, im, anchor):
    d = ImageDraw.Draw(im)
    x,y=anchor
    if key=="ice":
        # At this scale both doors share one gasket. The catches stand out
        # against the enamel, while the top and side returns catch soft light.
        d.rectangle((x-20,y-9,x+20,y+3), fill="#b4b7a9")
        d.rectangle((x-19,y-8,x+19,y+2), fill="#e5e1d1")
        d.line((x,y-8,x,y+3), fill="#979d90")
        for left,right in ((-18,-2),(2,18)):
            d.line((x+left,y-8,x+right,y-8),fill="#efecdc")
        for dx in (-6,3):
            d.line((x+dx,y-4,x+dx,y-2,x+dx+3,y-2,x+dx+3,y-4),fill="#7d877a")
        d.line((x-19,y+5,x+19,y+5),fill="#a8ad9e")
        glyphs(d,"ICE",x,y-20,2,"#ac4036")
        for dy in (-36,-34):
            d.line((x+2,y+dy,x+11,y+dy),fill="#959b8e")
    elif key=="vending":
        colors=[("#b76d51","#deb286"),("#bb945b","#e4d19a"),("#648c76","#b8caa3")]
        for row,top in enumerate((-28,-20,-12)):
            for col,dx in enumerate((-8,-3,2)):
                body,label=colors[(row+col)%3]
                d.rectangle((x+dx,y+top+1,x+dx+2,y+top+4),fill=body)
                d.line((x+dx,y+top+2,x+dx+2,y+top+2),fill=label)
                d.point((x+dx+1,y+top),fill="#d8d3b8")
            d.line((x-9,y+top+5,x+5,y+top+5),fill="#819187")
        d.line((x-9,y-30,x-5,y-33),fill="#879f98")


# Shape extents at foot level and the transparent rotation envelope are independent.
SPECS={
    "ice":("BaggedIceFreezer",freezer,(64,72),(32,48),(-21,-10,21,10)),
    "vending":("DrinkVendingMachine",vending,(46,76),(23,56),(-13,-10,13,11)),
    "bollard":("SafetyBollard",bollard,(24,37),(12,26),(-4,-4,4,4)),
    "crate":("DrinkCrates",crate_stack,(48,52),(24,37),(-13,-8,13,8)),
    "dolly":("HandTruck",hand_truck,(42,58),(21,43),(-9,-7,9,13)),
    "dumpster":("CommercialDumpster",dumpster,(76,96),(38,70),(-24,-13,24,13))}


def draw_props(keys=None):
    for key in SPECS if keys is None else keys:
        _,build,size,anchor,_ = SPECS[key]
        model=build()
        w,h=size
        art=Image.new("RGBA",(w*4,h))
        shades=Image.new("RGBA",art.size)
        ink = "#74786c" if key=="ice" else INK
        edges = {"#777b6e": WHITE+TRIM, "#637167": STEEL} if key=="ice" else INKS
        for i,heading in enumerate(HEADINGS):
            frame,shade,_=render(model,heading,size,anchor,ink=ink,materials=edges)
            if i==0:
                native_details(key,frame,anchor)
                if key != "ice":
                    ink_silhouette(frame,INK,INKS)
            art.paste(frame,(i*w,0))
            shades.paste(shade,(i*w,0))
        art.save(ROOT/(key+".png"))
        shades.save(ROOT/(key+"_shadow.png"))


def concrete(stem, width, depth, tile, edge, columns, rows):
    # The loading lane and the pump apron share the station's ground-plane projection.
    size=(252,156)
    atlas=Image.new("RGBA",(size[0]*4,size[1]))
    w,h=width//2,depth//2
    for i,heading in enumerate(HEADINGS):
        frame=Image.new("RGBA",size)
        d=ImageDraw.Draw(frame)
        def project(points):
            out=[]
            for x,y in points:
                a,b,_=turn((x,y,0),heading)
                out.append((round(126+a),round(78+.6*b)))
            return out
        outline=[(-w,-h+5),(-w+5,-h),(w-5,-h),(w,-h+5),(w,h-4),
                 (w-4,h),(-w+3,h),(-w,h-4)]
        d.polygon(project(outline),fill=tile,outline=edge)
        for x in columns:
            d.line(project([(x,-h+1),(x,h-1)]),fill=edge)
            d.line(project([(x+1,-h+2),(x+1,h-3)]),fill="#d4cbb9")
        for y in rows:
            d.line(project([(-w+1,y),(w-1,y)]),fill=edge)
        for x,y,n in [(-98,6,6),(-95,11,5),(42,-38,8),(41,-29,6),(87,4,3)]:
            d.line(project([(x,y),(x+n,y-2)]),fill="#b6af9f")
        atlas.paste(frame,(i*size[0],0))
    atlas.save(ROOT/(stem+".png"))


def bait_card():
    # A small companion to the existing GIFTS fascia at the coastal shop.
    im=Image.new("RGBA",(39,16))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,38,15),2,fill="#537a6c",outline="#4e6053")
    d.line((3,1,35,1),fill="#a9bc9e")
    glyphs(d,"BAIT",19,3,2,"#f9ebc9")
    im.save(ROOT/"bait_card.png")


if __name__=="__main__":
    draw_props()
    concrete("service_lane",238,118,"#c4baaa","#ada697",(-77,-25,27,79),(-18,23))
    concrete("fuel_apron",216,132,"#d1c6b3","#b6ad9b",(-74,-26,25,74),(-30,19))
    bait_card()
