"""Carbine components in factory sprite coordinates. Draw directly at each target resolution."""
from pathlib import Path
import sys
from PIL import Image

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from pixel_plate import Plate, pack_layers

O, DARK, STEEL, GLINT = "#494651", "#5a636d", "#84949a", "#b9c3bc"
WALNUT, OCHRE, HONEY = "#87634f", "#b28560", "#d7ab77"
DEEP = "#654e48"
BRASS = "#d8ad70"
CLEAR = (0, 0, 0, 0)
MAG, STOCK, FORE, OPTIC, BARREL, SKIN = range(6)


def mag(p, v):
    # Six upper rows move behind the receiver at the end of the animation.
    if v == 1:
        p.poly([(28,3),(34,3),(35,11),(35,12),(29,13),(28,12)],DARK,O)
        p.line([(29,4),(33,4)],GLINT)
        p.line([(30,8),(30,11)],STEEL)
        p.line([(29,12),(34,11)],STEEL)
        return
    end = (20, 13, 27, 20)[v]
    tip = (38, 35, 40, 38)[v]
    p.poly([(28,3),(34,3),(34,9),(tip-3,end-5),(tip,end-3),(tip,end-2),
            (tip-5,end),(tip-8,end-3),(28,11)], DARK, O)
    p.line([(29,4),(33,4)], GLINT)
    p.line([(30,9),(31,end-6),(tip-5,end-2)], STEEL)
    if v == 2:
        p.line([(32,10),(33,17),(tip-3,end-4)], STEEL)
    if v:
        p.line([(tip-6,end-1),(tip-1,end-3)], O)
    if v == 3:
        p.poly([(32,17),(34,17),(36,23),(35,25),(32,25),(30,19)], "#975348", O)
        p.line([(32,18),(33,22)],"#c07b64")
        p.dot(34,23,CLEAR)


def stock(p, v):
    heel = (0, 6, -4, -3)[v]
    if v == 3:
        p.poly([(heel,5),(8,5),(15,7),(22,6),(24,9),(20,17),(16,17),
                (15,12),(10,11),(heel+2,17),(heel,17)], STEEL, O)
        p.poly([(heel+3,8),(8,8),(10,9),(heel+3,14)], CLEAR, None)
        p.line([(heel+2,6),(8,6),(12,7)], GLINT)
        p.box(heel,6,heel+1,16,DARK)
        p.poly([(14,7),(20,7),(21,10),(18,15),(16,14),(17,10),(14,9)], WALNUT, DEEP)
        return
    base = (WALNUT, "#956e50", "#715245")[v]
    lit = (OCHRE, "#bb9267", "#966e50")[v]
    high = (HONEY,"#d9b482","#c19771")[v]
    bottom = (16,14,19)[v]
    p.poly([(heel,6),(heel+2,4),(11,4),(15,6),(21,6),(24,9),(20,17),
            (16,17),(15,15),(16,12),(13,11),(heel+4,bottom),(heel,bottom)],base,O)
    p.poly([(heel+2,6),(10,5),(15,7),(20,7),(18,10),(13,9),(heel+2,bottom-3)], lit,None)
    p.line([(heel+2,6),(10,6),(13,7)], high)
    p.line([(heel+1,7),(heel+1,bottom-1)], DARK)
    if v == 2:
        p.line([(0,15),(5,13),(9,11)], DEEP)
        p.dot(0,9,GLINT)


def fore(p, v):
    start, end = [(32,52),(32,45),(31,54),(32,52)][v]
    shade, base, light = [(WALNUT,OCHRE,HONEY),("#956b47","#c28e59","#dfb57f"),
                          ("#735549","#986e52","#b78a64"),(WALNUT,OCHRE,HONEY)][v]
    p.poly([(start,6),(end,6),(end,9),(end-3,11),(start+2,11),(start,10)],shade,O)
    p.box(start+2,7,end-2,8,base)
    p.line([(start+3,7),(end-5,7)],light)
    if v == 2:
        for x in (34,45):
            p.line([(x,9),(x+5,9)], DEEP)
    elif v == 3:
        for x in (35,44):
            p.poly([(x+2,6),(x+6,6),(x+4,11),(x,11)],"#b9a489","#887968")
            p.line([(x+3,7),(x+2,9)],"#d6bd99")
    else:
        p.line([(end-4,7),(end-4,10)],DARK)


def optic(p, v):
    if v == 0:
        p.box(19,2,23,4,O)
        p.line([(20,3),(22,3)],STEEL)
    elif v == 1:
        p.box(20,1,26,3,DARK,O)
        for x in (21,25):
            p.box(x,0,x+1,1,O)
            p.dot(x,0,"#e4dcca")
    elif v == 2:
        p.box(20,1,32,3,DARK,O)
        p.poly([(22,1),(22,-3),(24,-6),(29,-6),(31,-4),(31,1)],DARK,O)
        p.poly([(24,-1),(24,-3),(25,-5),(29,-5),(29,-1)],"#bf915b",None)
        p.line([(24,-3),(26,-5)],"#efd49a")
    else:
        for x in (22,30):
            p.poly([(x-.3,-4.4),(x+2.2,-4.4),(x+2.2,2.5),(x+2.7,3.5),
                    (x-.6,3.5),(x,2.2)],DARK,O)
        p.poly([(16,-6),(20,-6),(23,-5),(29,-5),(33,-7),(37,-7),(38,-6),
                (38,-2),(37,-1),(33,-1),(29,-3),(22,-3),(19,-2),(16,-2)],DARK,O)
        p.line([(17,-5),(20,-5),(23,-4),(28,-4)],STEEL)
        p.box(16,-6,18,-2,STEEL,O)
        p.line([(34,-6),(36,-6)],GLINT)
        p.line([(36,-6),(36,-2)],"#a98868")
        p.box(25,-6,27,-5,DARK,O)


def barrel(p,v):
    tip = (62,57,74,63)[v]
    p.box(32,3,53,9,DARK,O)
    p.line([(32,4),(51,4)],STEEL)
    p.box(51,4,tip,7,DARK,O)
    p.line([(51,5),(tip-1,5)],STEEL)
    if v == 2:
        p.line([(51,3),(tip-4,3)],GLINT)
        p.box(tip-4,3,tip,7,DARK,O)
        p.line([(tip-3,4),(tip-1,4)],STEEL)
    if v == 3:
        p.box(tip-6,2,tip-2,9,DARK,O)
        p.line([(tip-5,3),(tip-3,3)],GLINT)
        p.line([(tip-5,7),(tip-3,7)],STEEL)
    post = (50,52,65,53)[v]
    p.box(post-1,1,post+1,5,O)
    p.dot(post,2,GLINT)


def skin(p,v):
    base, upper, dark = [(STEEL,GLINT,DARK),("#697b87","#acb7b4","#515f6a"),
                         ("#818771","#b3b99b","#626959"),("#6b7180","#9da9ac","#555963")][v]
    p.poly([(19,4),(20,3),(33,3),(34,4),(34,8),(32,10),(28,10),(26,11),(19,10)],base,O)
    p.line([(20,4),(32,4)],upper)
    p.box(24,5,31,7,dark,O)
    p.line([(25,6),(29,6)],dark)
    p.line([(21,9),(30,9)],dark)
    p.line([(21,15),(26,15),(28,13),(28,10)],O,max(1,round(p.scale[1])))
    p.line([(23,11),(23,12),(24,13)],dark)
    if v == 3:
        p.line([(19,9),(21,6),(23,9)],BRASS)
        p.dot(23,8,"#ae875a")
    elif v == 1:
        p.line([(21,8),(22,8)],upper)
    else:
        p.dot(21,7,dark)


DRAW = [mag, stock, fore, optic, barrel, skin]
# Icon camera centers and native pixels per drawing unit.
ICONS = [(33.5,15,1,0.80),(10,11,1.00,1.12),(42,8.5,1.2,1.85),
         (26,-1.5,1.30,1.65),(53,5.5,0.67,1.80),(26.5,9,1.60,1.40)]


# Curved parts use stepped bands of solid colour. All coordinates are rasterized on
# the destination grid, including the narrow edge that separates adjacent materials.
class RiflePlate(Plate):
    def line(self, points, color, width=None):
        width = max(1, round(min(self.scale)*0.5)) if width is None else width
        super().line(points,color,width)

    def poly(self, points, fill, outline=O):
        super().poly(points,fill,None)
        if outline:
            self.line([*points,points[0]],outline)

    def pin(self,x,y,r=0.65):
        a,b = self.point(x-r,y-r),self.point(x+r,y+r)
        self.draw.ellipse([a,b],fill=DARK,outline=O)
        self.dot(x-r*0.3,y-r*0.4,GLINT)

    def seam(self, points, shadow, edge):
        self.line([(x,y+0.34) for x,y in points],edge)
        self.line(points,shadow)


def mag_detail(p,v):
    if v == 1:
        p.poly([(28.7,8.8),(30.6,8.8),(30.9,11.4),(29.2,11.8)],"#77848b",None)
        p.seam([(28.8,12),(34.3,11.1)],"#434954","#a7aaa0")
        return
    end, tip = [(20,38),(13,35),(27,40),(20,38)][v]
    p.poly([(29.2,8.3),(31,8.4),(32.3,end-7.0),(tip-4.3,end-2.1),
            (tip-5.9,end-2.4),(30.2,end-6)],"#78868b",None)
    p.seam([(32.0,9.5),(33.2,end-6.1),(tip-3.3,end-3.6)],"#535c68","#97a1a1")
    p.seam([(tip-6.0,end-1.6),(tip-0.9,end-3.1)],"#484c55","#98a1a0")
    if v == 3:
        p.poly([(30.9,18),(33.5,17.5),(36.5,23),(35.3,25.4),(32.6,25.3)],"#a25d51",O)
        p.poly([(32.6,19.6),(33.6,19.4),(35.2,23.5),(34.2,24.3)],CLEAR,None)
        p.line([(31.9,18.9),(33.5,23.8)],"#d08d73")
        p.line([(33.7,18.8),(35.8,23.2),(35,24.5)],"#784743")
        p.box(30.9,16.9,33.8,18.2,"#857369",O)
        p.line([(31.3,17.1),(32.8,17)],"#b7a38b")


def stock_detail(p,v):
    heel = [0,6,-4,-3][v]
    if v == 3:
        p.poly([(-2,6.3),(7.1,6.3),(11.7,8.1),(10.2,8.5),(-1.8,7.6)],"#b2b9b3",None)
        p.seam([(-0.6,14.3),(7.2,10.8),(10,9.6)],"#606978","#a3adaa")
        p.poly([(-3.2,5.8),(-2,5.4),(-1.4,6.2),(-1.4,15.3),(-2.7,16.5)],"#69737a",O)
        p.line([(-2.65,6.4),(-2.65,13.8)],"#a3aba9")
        p.poly([(12.9,7.6),(15.3,7.8),(18.1,9.1),(17.4,12),(15.2,11)],"#997257",DEEP)
        p.pin(14.4,9)
        p.pin(-1.5,7.4,.44)
        p.poly([(4.3,6.1),(8.1,6.1),(11.7,7.65),(10.1,8.0),(7.4,7.2),(4.3,7.1)],"#858e91",None)
        p.seam([(16.8,12.1),(18.1,10.2),(19.5,10.2)],DEEP,"#a77d59")
        return
    bottom = [16,14,19][v]
    low, mid, lit = [(DEEP,"#a17a56","#c3986a"),("#765343","#b48557","#d9a973"),
                     ("#614a40","#8a654d","#b38862")][v]
    p.poly([(heel+2.4,6.3),(10.2,5.3),(14.7,7.4),(19,7.5),(17.4,9.1),
            (13,8.2),(heel+2.1,bottom-4)],mid,None)
    p.line([(heel+2.6,6.3),(9.6,5.7),(13.3,7)],lit)
    # Individual grain contours follow the cheek and stop before the wrist.
    p.line([(heel+3.0,bottom-4.7),(heel+5.1,bottom-5.1),(10.1,9.7),(12,9.4)],low)
    if v != 1:
        p.line([(heel+3.5,9.3),(heel+6.0,8.4),(8.2,8.1)],lit)
        p.line([(heel+4.5,bottom-2.3),(heel+6.8,bottom-3.3),(10.2,10.7)],mid)
    p.poly([(heel,6.4),(heel+1.7,5.9),(heel+2.0,bottom-1.5),(heel+0.4,bottom-0.5)],DARK,O)
    p.line([(heel+0.7,7.5),(heel+0.9,bottom-2.3)],"#a2a49a")
    p.seam([(16.6,11.5),(15.9,14.5),(17.0,16.1)],low,mid)
    p.poly([(16.7,11.7),(19.1,9.75),(20.9,10.1),(20.3,12.6),(18.4,15.8),
            (16.8,15.6),(17.5,13.3)],mid,None)
    p.line([(18.3,12),(19.2,11.25),(18.85,13.45),(18,14.6)],low)
    if v == 2:
        p.poly([(-1.3,7.8),(7.2,6.8),(11,7.8),(10.2,9.1),(1.3,11.2),(-1.1,10.8)],mid,None)
        p.line([(-0.5,10.9),(3.3,10.5),(9.8,8.8)],low)
        p.pin(-0.8,14,0.6)


def fore_detail(p,v):
    start,end = [(32,52),(32,45),(31,54),(32,52)][v]
    p.seam([(start+1.4,9.7),(start+3.0,10.5),(end-3.0,10.5),(end-1.0,9.1)],"#735346","#ac805c")
    p.line([(start+2.0,6.7),(end-3.6,6.7)],"#d1a673")
    p.poly([(start+.45,6.7),(start+1.35,6.1),(start+2.3,6.3),(start+2.3,10.3),
            (start+1.4,10.6),(start+.45,9.7)],"#81705a",DEEP)
    p.line([(start+1.1,7.1),(start+1.8,6.8)],"#ceaa7d")
    if v == 2:
        for x in (33.5,45.5):
            p.poly([(x,8.2),(x+.8,7.8),(x+5,7.8),(x+5.5,8.3),(x+4.9,9.2),(x+.4,9.2)],"#614a43",None)
            p.line([(x+.8,9.4),(x+4.8,9.4)],"#b88a64")
    elif v == 3:
        for x in (35,44):
            p.poly([(x+1.8,6.0),(x+6,6.0),(x+4.3,10.8),(x-.1,10.8)],"#b19b7e","#817163")
            p.line([(x+2.25,6.6),(x+.85,9.9)],"#d9c3a1")
            p.line([(x+4.45,7.0),(x+3.35,9.7)],"#9d8b74")
            p.line([(x+.7,10.3),(x+3.6,10.3)],"#c1ab8b")
    else:
        p.line([(start+3,8.6),(start+5.3,8.4),(end-5.3,8.5)],"#ad8056")
        p.seam([(end-3.4,6.7),(end-3.4,9.6)],"#65524a","#bd976e")
        p.line([(start+4.1,9.4),(start+6.2,9.05),(start+9.0,9.15)],"#88654e")


def optic_detail(p,v):
    if v < 2:
        p.line([(20,2.5),(23 if v==0 else 25.4,2.5)],STEEL)
        if v == 1:
            for x in (21,25):
                p.poly([(x-.35,.2),(x+.05,-.6),(x+.83,-.6),(x+1.12,.2)],"#e2dac5",None)
        return
    if v == 2:
        p.poly([(23.6,-.8),(23.6,-3),(25.4,-5.1),(29.2,-5.1),(29.2,-.8)],"#b88a53",None)
        p.poly([(24,-1.9),(24,-3),(25.5,-4.7),(27.6,-4.7),(25,-1.9)],"#d8b374",None)
        p.line([(26.3,-4.7),(28.5,-4.7)],"#f1cf8d")
        p.line([(29.4,-4.3),(29.4,-.7),(24,-.7)],"#7c694f")
        p.pin(21.5,1.8,.5)
        p.line([(22.65,-2.2),(22.65,-3.25),(24.7,-5.5),(28.1,-5.5)],"#88928f")
        p.line([(24,.25),(29.9,.25)],"#555964")
    else:
        p.poly([(18.6,-5.4),(21,-5.1),(23.1,-4.55),(28.7,-4.55),(33.4,-6.5),
                (36.2,-6.5),(36.2,-5.5),(33.7,-5.5),(29,-3.6),(22.6,-3.6),(19,-4.4)],"#859298",None)
        p.box(16.4,-5.7,17.8,-2.4,"#6c777f",O)
        p.line([(17,-5.2),(17,-3.9)],"#afbab5")
        p.seam([(32.4,-5.8),(32.4,-2.2)],"#555e66","#939c98")
        p.line([(36.7,-5.8),(36.7,-2.25)],"#ba996f")
        p.poly([(22.1,-4.8),(23.3,-4.5),(23.3,-2.7),(22.1,-3.0)],"#56616a",O)
        p.poly([(29.5,-4.8),(30.6,-5.2),(30.6,-2.6),(29.5,-3.0)],"#65717b",O)
        p.box(25.4,-6.4,27.2,-5.2,"#7d868a",O)
        p.line([(25.65,-6.1),(26.75,-6.1)],"#b0b5a8")
        for x in (22.3,30.4):
            p.box(x-.8,.9,x+2.3,2.4,"#68737a",O)
            p.dot(x+.5,1.3,GLINT)


def barrel_detail(p,v):
    tip = (62,57,74,63)[v]
    p.line([(33,4),(50,4)],"#a5afad")
    p.poly([(51.5,4.8),(tip-.9,4.8),(tip-.9,5.4),(52,5.7)],"#9ca6a6",None)
    p.line([(52,6.7),(tip-.5,6.7)],"#545c68")
    if v == 3:
        p.poly([(tip-6,3.2),(tip-5.2,2.5),(tip-2.5,2.5),(tip-2,3.4),(tip-2,7.9),
                (tip-2.7,8.6),(tip-5.4,8.6),(tip-6,8)],"#707a82",O)
        p.line([(tip-5.4,3.4),(tip-2.8,3.4)],GLINT)
        p.line([(tip-5.2,7.8),(tip-2.8,7.8)],"#4f5662")
        p.poly([(tip-5.65,4),(tip-4.35,4),(tip-4.35,7.2),(tip-5.3,7.7)],"#8b9597",None)
    else:
        band = tip-2.1
        p.box(band,4.1,tip,7.1,DARK,O)
        p.line([(band+.3,4.6),(tip-.4,4.6)],STEEL)
    x=(50,52,65,53)[v]
    p.line([(x-.55,3.6),(x-.55,2.2)],"#a3adab")


def skin_detail(p,v):
    mid,lit,low = [(STEEL,GLINT,DARK),("#738491","#afb9b6","#525d68"),
                   ("#888e75","#bdc2a6","#626955"),("#737b87","#acb4b3","#515964")][v]
    p.poly([(19.4,4.7),(20.5,3.6),(32.2,3.6),(33.5,4.3),(32.9,4.8),(20.0,4.85)],lit,None)
    p.poly([(20,5.2),(23.7,5.2),(23.7,8.1),(21.5,8.9),(19.8,8.7)],mid,None)
    p.poly([(23.5,5.5),(24.6,4.8),(31.2,4.8),(32.1,5.8),(31.2,7.6),(24.2,7.6)],"#444952",None)
    p.line([(24.5,7.4),(30.9,7.4),(31.65,6.4)],lit)
    p.line([(25.4,5.8),(30.2,5.8)],low)
    p.seam([(24.0,8.8),(26.0,8.1),(31.3,8.1)],low,mid)
    p.line([(31.5,9.7),(28.2,9.7),(26.4,10.7)],low)
    p.pin(32.7,8.4,.47)
    if v == 3:
        p.poly([(19.2,8.8),(21.3,5.8),(22.4,7.2),(23.2,6.5),(24.8,8.8),
                (22.7,8.0),(21.7,7.3),(20.4,8.7)],"#bc925f",None)
        p.line([(19.4,8.6),(21.3,6.2),(22.2,7.3)],"#efca87")
    else:
        p.pin(20.8,7.5,.55)
    p.line([(21.8,14.6),(25.6,14.6),(27.3,13)],"#87918f")


DETAIL = [mag_detail, stock_detail, fore_detail, optic_detail, barrel_detail, skin_detail]
ORDER = [STOCK,MAG,BARREL,SKIN,FORE,OPTIC]


# The counter drawing uses the same mounting coordinates as the held miniature.
# Bézier paths are stepped on the destination pixel grid, with no antialiasing.
class CounterPlate(RiflePlate):
    def poly(self, points, fill, outline=None):
        Plate.poly(self,points,fill,outline)

    def band(self, x, end, y, bottom, colors):
        ink,shadow,side,light = colors
        bevel = min(.36,(end-x)*.23)
        self.poly([(x,y+bevel),(x+bevel,y),(end-bevel,y),(end,y+bevel),
                   (end,bottom-bevel),(end-bevel,bottom),(x+bevel,bottom),(x,bottom-bevel)],shadow,ink)
        height = bottom-y
        self.box(x+.15,y+.35,end-.15,y+height*.57,side)
        self.line([(x+bevel,y+height*.38),(end-bevel,y+height*.38)],light,1)
        self.line([(x+.28,y+height*.59),(x+.28,bottom-.5)],side,1)
        self.line([(x+bevel,y+.28),(end-bevel,y+.28)],light,2)
        self.line([(x+bevel,bottom-.22),(end-bevel,bottom-.22)],ink,1)


WOOD_EDGE = "#443735"
WOOD = [
    ("#624237","#815036","#a26945","#c18a59","#e1af77"),
    ("#73503a","#91613e","#b27b4d","#c89964","#e2b883"),
    ("#593e36","#734c39","#905f42","#aa7a54","#c4986d"),
]
IRON = ("#38393f","#50525a","#767b7c","#b2b5ab")
BRONZE = ("#51423e","#756055","#938071","#c1aa8e")


def counter_stock(p,v):
    # One continuous carved wrist; the grain turns up through its neck.
    heel = (0,6,-4,-3)[v]
    toe = (16,14,19,17)[v]
    deep,shade,wood,lit,shine = WOOD[v if v < 3 else 2]
    path = p.path
    if v == 3:
        path((heel,5.6),[(heel+.6,5),(8.2,5),(10,5,11.7,6.6,13.3,6.6),
             (17,6.8,19.2,5.5,21,6),(23,6.8),(21.5,10.6),(19.4,12.1,18.3,16.8,16.9,17),
             (15.9,16.9),(14.6,13.2,13.1,11.7,11.8,11.8),(9.7,11.5,3,15.7,heel+.7,17),
             (heel,16.7)],wood,WOOD_EDGE,2)
        for opening in (
            [(heel+2.2,7.2),(7.8,7.1),(8.5,7.6),(6.7,10.4),(heel+2.6,14.35),(heel+2.1,14)],
            [(9.9,7.75),(15.8,7.8),(16.4,8.3),(14.5,10.25),(8.15,11.45),(7.75,11.0)]):
            p.poly(opening,CLEAR,WOOD_EDGE)
            p.line(opening[:3],"#d3a077",2)
            p.line(opening[3:],"#654936",2)
        path((heel+1.9,6.05),[(3.1,5.5,7.6,5.55,8.3,5.85),(10,6.25,11,7,12.7,7)],edge=shine,width=2)
        p.bolt(heel+1.55,6.45,.48,True)
        p.bolt(heel+1.45,15.6,.52,True)
    else:
        span = 14-heel
        def xx(f):
            return heel+span*f
        path((heel,6),[(heel+.35,4.9,heel+1.2,4.5,heel+2.3,4.4),(xx(.70),4.05),
             (xx(.84),3.7,xx(.9),4.1,13.2,5.2),(15.2,6.7,16.8,6.7,18.6,4.85),
             (19.6,4.05,20.5,4.05,21.25,4.7),(23,7.2),(22.3,10.2),
             (20.5,10.9,19.45,13.75,18.8,15.2),(18.1,16.8,17.1,17.2,16.15,16.7),
             (15.1,15.8,15.2,14.05,13.8,13.45),(11.6,12.05,xx(.44),toe-1.6,heel+2.0,toe),
             (heel+.4,toe),(heel,toe-.6)],shade,WOOD_EDGE,2)
        path((heel+.95,6.05),[(xx(.24),5.3,xx(.58),5.35,xx(.74),4.75),
             (xx(.83),4.4,12.8,5.2,13.9,5.9),(16,7.25,17.35,6.85,19.15,5.35),
             (20,4.72,20.55,4.8,20.95,5.25),(20.85,8.85),
             (17.5,9.55,16.8,13.55,16.55,15.4),(15.25,12.75,13.15,11.8,11.7,12.15),
             (xx(.58),12.15,xx(.29),toe-1.9,heel+1.1,toe-1.35)],wood)
        path((heel+1.1,6.2),[(xx(.24),4.95,xx(.57),5.45,xx(.73),4.65),
             (xx(.86),4.08,12.25,5.04,13.1,5.65),(11.05,5.48,xx(.65),6.43,xx(.42),6.52),
             (xx(.28),6.66,xx(.16),7.13,heel+1.1,7.48)],lit)
        path((heel+1.6,5.8),[(xx(.32),5.13,xx(.57),5.44,xx(.7),4.91)],edge=shine,width=2)
        # Tapered, nested annual rings; broken bands leave room for the highlight.
        path((xx(.12),toe-2.2),[(xx(.35),toe-3.8,xx(.24),10.45,xx(.58),9.28),
             (xx(.74),8.85,xx(.9),8.85,13.9,7.15),(13.1,8.75,xx(.72),9.45,xx(.52),10.58),
             (xx(.38),11.6,xx(.35),toe-3.8,xx(.12),toe-2.2)],shade)
        path((xx(.22),10.5),[(xx(.30),9.1,xx(.52),8.56,xx(.63),8.6),
             (xx(.75),8.68,xx(.84),7.9,xx(.93),7.4)],edge=lit,width=2)
        path((xx(.29),10.85),[(xx(.39),9.67,xx(.49),9.12,xx(.55),9.19),
             (xx(.56),9.55,xx(.40),10.56,xx(.29),10.85)],deep)
        path((xx(.18),toe-.94),[(xx(.48),toe-2.2,xx(.78),11.25,13.3,11.86),
             (15.85,12.0,15.65,14.15,16.5,15.15)],edge=deep,width=2)
        path((14.1,10.65),[(16.2,10.6,16.85,7.78,19.5,6.6)],edge=lit,width=2)
        path((xx(.18),7.18),[(xx(.37),7.15,xx(.55),6.10,xx(.74),6.18),
             (xx(.83),6.2,xx(.9),6.55,13.05,6.65)],edge=lit)
        path((xx(.21),toe-2.1),[(xx(.4),toe-2.55,xx(.51),11.58,xx(.73),10.65),
             (xx(.81),10.43,xx(.91),10.13,13.45,9.68)],edge=deep)
        path((heel+1.64,5.64),[(xx(.30),5.22,xx(.40),5.37,xx(.49),5.24)],edge="#e5b987",width=2)
        path((15.4,8.17),[(17.36,7.94,18.75,5.49,19.62,5.41)],edge=shine)
        p.bolt(heel+2.02,7.65,.53)
        p.bolt(heel+2.0,toe-1.62,.56)
    # A shallow carved thumb panel follows the narrowing wrist. A few short
    # diagonal lozenges indicate pressed wood without stippling the whole stock.
    p.path((16.02,12.28),[(16.16,11.23,18.2,9.0,19.68,8.83),(20.2,8.9),
           (19.84,10.22,18.14,12.03,17.25,14.19),(16.67,14.99),
           (16.12,14.47,16.04,13.11,16.02,12.28)],shade,deep)
    p.path((16.27,12.35),[(16.58,11.12,18.6,9.33,19.63,9.20)],edge=lit,width=2)
    for x,y in ((18.63,10.05),(18.02,10.63),(18.48,10.65),(17.52,11.28),
                (17.98,11.25),(17.08,11.95),(17.52,11.88),(16.92,12.63),(17.24,12.52)):
        p.line([(x-.12,y+.26),(x+.13,y-.1)],deep,1)
    p.band(heel,heel+1.18,6.05,toe-.07,IRON)
    p.line([(heel+.32,6.8),(heel+.32,toe-1.3)],"#9c9c92",1)


def wood_groove(p,x,end,y,h):
    p.path((x,y+h*.54),[(x,y+.1,x+.35,y,x+.65,y),(end-.5,y),
           (end+.1,y,end+.15,y+h,end-.55,y+h),(x+.58,y+h),
           (x+.28,y+h,x,y+h*.8,x,y+h*.54)],"#493c37","#694d3e")
    p.line([(x+.5,y+h+.18),(end-.6,y+h+.18)],"#c28d61",2)
    p.line([(x+.58,y+.2),(end-.62,y+.2)],"#3f3735",1)


def counter_fore(p,v):
    start,end = ((32,52),(32,45),(31,54),(32,52))[v]
    deep,shade,wood,lit,shine = WOOD[(0,1,2,0)[v]]
    p.path((start,6.25),[(start+.25,5.12,start+.9,4.88,start+1.7,4.85),(end-1.25,4.85),
           (end-.45,4.85,end,5.3,end,6.25),(end,9.25),(end-.18,10.45,end-1.25,10.95,end-2.35,11),
           (start+2.2,11),(start+.85,10.95,start,10.45,start,9.6)],shade,WOOD_EDGE,2)
    p.path((start+.4,6.35),[(start+.5,5.7,start+.7,5.3,start+1.6,5.25),(end-1.3,5.25),
           (end-.75,5.38,end-.47,5.7,end-.47,6.35),(end-.55,9.15),
           (end-1.3,10.15),(start+1.8,10.15),(start+.55,9.65)],wood)
    p.poly([(start+.6,6.3),(start+1.4,5.47),(end-1.1,5.47),(end-.6,6.0),
            (end-2.4,6.24),(start+3.0,6.12)],lit)
    p.line([(start+1.6,5.35),(start+4.5,5.35),(end-3.1,5.5)],shine,2)
    p.line([(start+1.5,10.32),(start+5.35,10.46),(end-2.45,10.36)],deep,2)
    if v == 2:
        for y in (6.65,8.52):
            wood_groove(p,start+3.1,end-2.4,y,.94)
    elif v in (0,1):
        middle=(start+end)*.5
        wood_groove(p,start+2.4,middle+.25,7.14,1.12)
        wood_groove(p,middle+1.6,end-1.7,7.14,1.12)
        p.path((start+2.1,9.45),[(middle,8.82,middle+1.15,9.76,end-2.1,9.04)],edge=lit)
    else:
        # Alternating overlaps and a tucked tail make the material read as cloth.
        for i,(x,slant) in enumerate(((34.7,1.65),(38.0,-1.4),(41,-1.5),(43.9,1.55),(47,1.75))):
            a,b = x+slant,x+slant+3.25
            base = ("#a59278","#b4a087","#ac977c","#bdab90","#c8b89b")[i]
            p.poly([(a,5.05),(b,5.1),(x+3.25,10.91),(x+2.7,11.18),(x,10.94)],base,"#756456")
            p.poly([(a+.1,5.38),(b-.18,5.4),(b-.46,6.39),(a-.18,6.4)],"#d4c5ab")
            p.line([(a+.3,5.62),(x+.32,10.7)],"#ddd0b7",2)
            p.line([(b-.48,6.6),(x+2.88,10.59)],"#8e7a65",2)
            for y in (7.55,9.3):
                q=(y-5)/6
                lx=a+(x-a)*q
                p.line([(lx+.7,y),(lx+1.75,y+.35)],"#c8b69b",1)
    if v != 3:
        p.path((start+1.12,6.55),[(start+2.3,6.28,start+3.8,6.68,start+5.0,6.45),
               (start+6.38,6.21,start+7.6,6.37,start+8.25,6.37)],edge=shine)
        p.path((end-7,9.78),[(end-5.4,9.59,end-2.8,9.9,end-.65,8.82)],edge=shade,width=2)
        p.line([(end-1.28,5.7),(end-.7,6.18),(end-.7,8.54)],lit,2)
    p.band(start,start+.85,5.62,10.05,BRONZE)
    p.bolt(start+.43,7.96,.29)


def counter_skin(p,v):
    ink,lo,mid,hi = [
        ("#45474a","#636769","#818784","#b8bcb0"),
        ("#3c434b","#505d66","#697981","#a6b2b0"),
        ("#494b40","#62674f","#84886b","#b0b695"),
        ("#45454a","#626570","#7b8086","#afb2ad")
    ][v]
    p.path((19,4.42),[(19.45,3.45,19.82,3.03,20.45,3),(32.55,3),
           (33.46,3,33.87,3.67,34,4.44),(34,8.67),(32.8,9.8),(28.35,10.18),
           (26.55,11),(24.75,10.5),(20.35,10.4),(19,9.7)],mid,ink,2)
    p.poly([(19.42,4.7),(20.17,3.55),(32.5,3.42),(33.36,4.11),(32.97,4.44),
            (20.78,4.49)],hi)
    p.line([(20.42,3.65),(27.15,3.65)],"#d0cfc0",1)
    # Shadow and shiny lower lip meet at the inset opening, above the side plate.
    p.path((24.95,4.82),[(25.0,4.52,25.35,4.4,25.66,4.4),(31.76,4.4),(32.35,4.55,32.5,4.9,32.48,5.38),
           (32.38,6.24),(31.88,6.68),(25.15,6.68),(24.79,6.24)],"#494b4c",ink)
    p.poly([(25.15,5.48),(25.6,5.12),(31.84,5.12),(32.06,5.5),(31.78,6.05),(25.15,6.05)],lo)
    p.line([(25.25,6.77),(31.78,6.77),(32.36,6.29)],hi,2)
    p.path((20,7.95),[(22.25,7.93),(23,7.6,23.2,7.13,23.75,7.14),(31.95,7.14),
           (32.83,7.43),(32.5,9.07),(27.52,10.04),(26.36,10.71),(23.13,10.1),(22.78,9.17),(20,9.17)],lo,ink)
    p.poly([(23.36,7.77),(23.98,7.49),(31.92,7.49),(32.44,7.69),(32.14,8.24),
            (27.23,8.62),(26.4,9.47),(23.82,9.33)],mid)
    p.line([(23.55,7.64),(24.05,7.39),(31.69,7.39)],hi,2)
    p.bolt(31.28,8.58,.53,v==3)
    p.bolt(24.12,9.3,.48,True)
    if v==3:
        p.poly([(19.58,7.65),(21.15,5.33),(22.13,6.54),(22.83,5.8),(24.1,7.45),
                (22.9,6.85),(22.15,7.5),(21.22,6.36),(20.48,7.45)],"#b58b59","#806b51")
        p.line([(19.9,7.32),(21.16,5.6),(21.81,6.48)],"#edcc91",2)
    else:
        p.bolt(20.35,5.65,.59,v==2)
        # The rear inset has an upper bevel and a recessed row of short cuts.
        p.poly([(21.21,5.16),(21.54,4.92),(24.22,4.92),(23.90,6.53),
                (23.54,6.87),(20.92,6.87)],lo)
        for x in (21.50,22.23,22.96,23.69):
            p.line([(x+.24,5.20),(x-.23,6.45)],ink,2)
            p.line([(x+.4,5.21),(x-.05,6.46)],mid,1)
        p.line([(21.08,6.84),(23.41,6.84)],hi,1)
    # A continuous rounded guard with a genuine opening to the mat.
    p.path((20.35,10.1),[(21.2,10.2),(21.05,12.75,21.51,14.55,23.25,14.55),(25.25,14.55),
           (26.9,14.55,27.72,12.98,27.36,10.13),(28.27,10.02),
           (28.91,13.58,27.55,15.52,25.34,15.52),(22.9,15.52),
           (20.35,15.42,20.02,12.9,20.35,10.1)],lo,ink)
    p.path((20.74,11.48),[(20.72,14.06,21.64,15.13,23.32,15.14),(25.03,15.14),
           (26.03,15.14,26.75,14.68,27.04,14.19)],edge=hi,width=2)
    p.path((22.95,10.35),[(23.72,10.38),(23.43,11.63,23.5,12.46,24.59,12.92),
           (24.29,13.31),(22.87,12.98,22.48,11.63,22.95,10.35)],"#938d7d",ink)
    p.line([(23.12,10.95),(23.16,12.0),(23.68,12.65)],"#d3c2a1",1)
    p.path((23.5,9.69),[(23.95,9.90),(24.55,9.81),(25.58,9.81)],edge=hi)
    p.line([(26.6,8.06),(28.16,8.02)],hi,1)
    p.band(33.05,34.13,4.65,8.85,IRON)


def counter_barrel(p,v):
    end = (62,57,74,63)[v]
    post = (50,52,65,53)[v]
    p.poly([(32,3.45),(33,3),(51.9,3),(53,3.65),(53,8.15),(52.3,8.85),(32,8.85)],"#55565b","#36383e")
    p.box(33.2,3.55,52.1,4.25,"#929793")
    p.line([(33.75,3.48),(48.3,3.48)],"#c1c2b5",1)
    p.box(33.1,4.55,52.65,5.25,"#787f7e")
    p.line([(34,5.85),(52.7,5.85)],"#45474d",2)
    p.band(50.9,end,4.15,7.05,IRON)
    p.line([(52,5.05),(end-1.2,5.05)],"#9aa19c",2)
    if v==2:
        p.band(52.85,post+.45,3.18,4.38,IRON)
    p.band(51.4,52.78,3.66,8.0,BRONZE if v==3 else IRON)
    p.band(53.0,53.74,4.27,6.95,IRON)
    p.line([(55,4.95),(min(end-2.6,58.3),4.95)],"#b8bab0",1)
    p.band(end-(3.3 if v==3 else 1.75),end-.2,3.88,7.32,BRONZE if v==3 else IRON)
    p.path((post-1.37,5.02),[(post-.96,3.54),(post-.88,1.83),(post-.57,1),(post+.56,1),
           (post+.96,1.6),(post+1.06,4.08),(post+1.38,4.54),(post+1.36,5.88),(post-1.37,5.88)],"#646768","#3b3d43")
    p.box(post-.33,1.94,post+.46,3.02,"#38393e")
    p.line([(post-.68,2.36),(post-.61,1.73),(post-.37,1.44),(post+.5,1.44)],"#b0b1a6",2)
    p.line([(post-.94,4.5),(post+.86,4.5)],"#a0a59e",2)
    if v==3:
        p.band(end-5.8,end-3.1,2.76,8.25,BRONZE)


def counter_mag(p,v):
    if v == 1:
        p.poly([(28,3),(34,3),(34.6,10.9),(34.86,11.8),(29.08,13.03),(28.48,12.65)],
               "#6e7373","#404149")
        p.poly([(28.76,8.6),(29.68,8.6),(30,12.04),(29.22,12.21)],"#a1a69f")
        for x in (30.7,32.5):
            p.line([(x,9.1),(x+.28,11.62)],"#4e555c",2)
            p.line([(x+.24,9.2),(x+.52,11.55)],"#9aa19c",1)
        p.poly([(28.65,12.0),(34.65,10.91),(34.99,11.67),(34.86,12.12),(29.03,13.07)],
               "#575d61","#414248")
        p.line([(29.12,12.14),(34.49,11.15)],"#b0b1a6",2)
        return
    end = (20,13,27,20)[v]
    tip = (38,35,40,38)[v]
    bend = tip-34
    # Inner and outer arcs run together around the curved steel face.
    p.path((28,3),[(34,3),(34,9),(34,12,tip-2.35,end-5.0,tip-.12,end-3.0),
           (tip,end-2.35),(tip-5.48,end),(tip-6.2,end-.45),
           (tip-7.7,end-3.3,28,13.5,28,9)],"#6a7072","#404149",2)
    p.path((28.55,9),[(29.56,9),(29.7,12.25,tip-5.82,end-4.55,tip-4.45,end-1.16),
           (tip-5.35,end-1.03),(tip-7.1,end-3.85,28.7,12.08,28.55,9)],"#a1a6a1")
    for x in (30.5,32.42):
        shift=x-30.5
        curve=[(x+.04,12, x+bend*.36,end-5.3,tip-4.06+shift,end-2.08-shift*.34)]
        p.path((x,9),curve,edge="#4d5359",width=3)
        p.path((x+.24,9.2),[(x+.25,12.25,x+bend*.36+.23,end-5.3,tip-3.85+shift,end-2.1-shift*.34)],edge="#969d99")
    p.poly([(tip-5.92,end-1.2),(tip-.7,end-3.36),(tip,end-2.7),(tip,end-2.2),
            (tip-5.5,end),(tip-6.18,end-.38)],"#575c62","#404046")
    p.line([(tip-5.75,end-1.17),(tip-.74,end-3.14)],"#b1b3a7",2)
    p.line([(29.1,9.48),(32.87,9.48),(33.71,9.85)],"#4b5056",2)
    if v==3:
        p.path((30.6,17.4),[(33.3,17.15),(33.55,20.2,35.2,22.42,35.93,23.28),
               (36.4,24.15,35.65,25.18,34.9,25.31),(32.92,25.26),
               (32.04,25.25,31.7,24.6,31.92,23.8),(32.47,21.69,30.7,19.47,30.6,17.4)],"#ac6756","#644640")
        p.path((32.67,19.7),[(33.2,21.35,34.8,22.95,34.98,23.7),
               (35,24.31,34.38,24.66,33.76,24.43),(33.07,24.3,33.3,23.75,33.38,23.33),
               (33.56,22.5,32.72,21.02,32.67,19.7)],CLEAR,"#70463e")
        p.band(30.55,33.73,16.88,18.23,BRONZE)
        p.line([(31.35,18.64),(32.57,21.67)],"#de9b7c",2)


def counter_optic(p,v):
    if v < 2:
        p.band(19.4,23.5 if v==0 else 26.3,2.3 if v==0 else 1.3,3.92,IRON)
        for x in ((20.8,) if v==0 else (21.0,24.7)):
            y = 1.85 if v==0 else .04
            p.path((x-.68,y+1.0),[(x-.79,y+.22,x-.43,y-.18,x+.02,y-.20),
                   (x+.65,y-.23,x+.86,y+.46,x+.68,y+1.0)],"#83807a","#46454a")
            p.line([(x-.45,y+.23),(x-.16,y+.02),(x+.24,y+.03)],"#ded5b9",2)
        return
    optic(p,v)
    optic_detail(p,v)
    if v==2:
        p.path((24,-1.0),[(24,-3),(25.25,-4.95),(28.85,-4.95),(29.3,-4.5),
               (29.25,-1.0)],"#916742","#63503f")
        p.poly([(24.2,-2.95),(25.6,-4.59),(28.0,-4.59),(25.65,-1.33),(24.22,-1.33)],"#dbab66")
        p.line([(26.45,-1.53),(28.52,-4.21)],"#edcd8e",2)
        p.bolt(21.45,1.93,.59)
    else:
        for x in (16.25,33.25,36.50):
            p.band(x,x+1.18,-5.87 if x<33 else -6.6,-2.15 if x<33 else -1.34,BRONZE if x>36 else IRON)
        p.band(24.95,27.5,-6.45,-5.03,BRONZE)
        for x in (25.54,26.13,26.74):
            p.line([(x,-6.14),(x,-5.43)],"#63564e",1)
        p.bolt(26.18,-3.98,1.13)
        for x in (22.33,30.37):
            p.bolt(x+.50,1.84,.45,True)


COUNTER_DRAW = [counter_mag,counter_stock,counter_fore,counter_optic,counter_barrel,counter_skin]


def render(slot, variant, size, origin, scale, seated=False, counter=False):
    plate = CounterPlate if counter else RiflePlate
    p = plate(size,origin,scale)
    if counter:
        COUNTER_DRAW[slot](p,variant)
    else:
        DRAW[slot](p,variant)
        DETAIL[slot](p,variant)
    if seated and slot == MAG:
        p.draw.rectangle((0,0,size[0]-1,p.point(0,9)[1]-1),fill=CLEAR)
    return p.image


def pack(name, size, origin, scale):
    # Crop each slot to the union of its four variants, then pack the six rows.
    from PIL import ImageChops
    rows = []
    for slot in range(6):
        variants = [render(slot,v,size,origin,scale,True) for v in range(4)]
        mask = variants[0].getchannel("A")
        for image in variants[1:]:
            mask = ImageChops.lighter(mask,image.getchannel("A"))
        bbox = mask.getbbox()
        rows.append((bbox,[image.crop(bbox) for image in variants]))
    w = max(images[0].width for _,images in rows)*4
    h = sum(images[0].height for _,images in rows)
    atlas = Image.new("RGBA",(w,h))
    cursor = 0
    meta = []
    for bbox,images in rows:
        width,height = images[0].size
        for v,image in enumerate(images):
            atlas.paste(image,(v*width,cursor))
        meta.append((bbox[0],bbox[1],width,height,cursor))
        cursor += height
    atlas.save(OUT/(name+".png"))
    return meta


def pack_preview():
    # Preserve each layer's position on the native master; trim transparent margins.
    size,origin,scale = (644,326),(42,116),(7.70,6.90)
    pieces = []
    for slot in range(6):
        for variant in range(4):
            image = render(slot,variant,size,origin,scale,seated=True,counter=True)
            bounds = image.getbbox()
            pieces.append((bounds,image.crop(bounds)))
    return pack_layers(pieces,768,OUT/"preview.png")


def export_factory():
    items = OUT.parents[3] / "characters/items"
    body = Image.new("RGBA",(63,21))
    layers = [render(slot,0,body.size,(0,0),(1,1),True) for slot in range(6)]
    for slot in ORDER:
        if slot != MAG:
            body.alpha_composite(layers[slot])
    body.save(items/"carbine_empty.png")
    body = Image.new("RGBA",body.size)
    for slot in ORDER:
        body.alpha_composite(layers[slot])
    body.save(items/"carbine.png")
    render(MAG,0,(11,18),(-28,-3),(1,1)).save(items/"carbine_magazine.png")


def export():
    size = (168,80)
    rows = pack("held",size,(10,18),(2,2))
    meta = ["# Generated by draw_parts.py. Rectangles are in native texture pixels.","extends RefCounted","",
            f"const HELD_SIZE := Vector2{size}", "const HELD_RECTS := ["]
    meta.extend(f"\tRect2({x},{y},{w},{h})," for x,y,w,h,_ in rows)
    meta.extend(["]", "const HELD_Y := " + str([row[4] for row in rows]), *pack_preview()])
    (OUT/"atlas_layout.gd").write_text("\n".join(meta)+"\n")
    icons = Image.new("RGBA",(64,48*18))
    for slot,(x,y,sx,sy) in enumerate(ICONS):
        for v in range(1,4):
            origin = ((16-x*sx)*2,(12-y*sy)*2)
            icon = render(slot,v,(64,48),origin,(2*sx,2*sy))
            icons.paste(icon,(0,(slot*3+v-1)*48))
    icons.save(OUT/"icons.png")
    for v,name in enumerate(("factory","short","long","tab")):
        bottom = (20,13,27,26)[v]
        render(MAG,v,(28,(bottom-2)*2),(-56,-6),(2,2)).save(OUT/(name+"_magazine.png"))
    export_factory()


if __name__ == "__main__":
    export()
