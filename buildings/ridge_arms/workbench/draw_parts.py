"""Ridge Arms sidearm art. Use the existing sidearm concept and grip palette.
Each view is inked on its own native canvas. Coordinates in the held atlas
place sidearm.png at (14, 8), matching the right-hand grip in the game.
"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
EDGE = "#423f43"
DEEP = "#4b5057"
SHADE = "#626970"
METAL = "#75838c"
STEEL = "#9aa7aa"
LIGHT = "#c0c7c4"
GLINT = "#d6d7ce"
GRIP = "#756b65"
GRIP_LIGHT = "#998c7d"
LENS = "#7fa4a3"
PARTS = ("optic", "magazine", "suppressor", "trigger", "slide",
         "wide_optic", "long_magazine", "quiet_muzzle", "flat_trigger", "heavy_slide")


# All vertices are rasterised directly into the selected native plate.
class Pen:
    def __init__(self, image, view):
        self.ink = ImageDraw.Draw(image)
        self.view = view

    def xy(self, x, y):
        if self.view == "held":
            # Anchor the slide, grip heel and muzzle to their street animation sockets.
            xx = 33.55 + (x-105) * (0.322 if x > 105 else 0.243)
            xx -= max(0, y-43)*0.064
            yy = 11.15 + (y-30)*0.304
            return round(xx*2), round(yy*2)
        density = 3 if self.view == "preview" else 2
        return round(x*density), round(y*density)

    def vertices(self, points):
        if isinstance(points[0], (int,float)):
            points = zip(points[::2],points[1::2])
        return [self.xy(x,y) for x,y in points]

    def polygon(self, points, fill, outline=None):
        self.ink.polygon(self.vertices(points), fill, outline)

    def line(self, points, fill, width=1):
        density = {"preview": 2.2, "icon": 1.5, "held": 0.68}[self.view]
        self.ink.line(self.vertices(points), fill, max(1, round(width*density)))

    def rectangle(self, points, fill, outline=None):
        x,y,r,b = points
        self.polygon([(x,y),(r,y),(r,b),(x,b)],fill,outline)

    def ellipse(self, points, fill, outline=None):
        self.ink.ellipse(self.vertices(points),fill,outline)

    def rounded_rectangle(self, points, radius, fill, outline=None):
        unit = {"preview":3, "icon":2, "held":0.5}[self.view]
        self.ink.rounded_rectangle(self.vertices(points),round(radius*unit),fill,outline)

    def point(self, points, fill):
        self.ink.point(self.xy(*points),fill)


def slide(d, upgraded):
    # Both finishes occupy exactly the same silhouette above the frame.
    d.polygon([(37,27),(40,24),(102,24),(105,26),(105,35),(102,37),
               (39,37),(36,35)], fill=STEEL if upgraded else METAL, outline=EDGE)
    d.line([(38,28),(41,25),(101,25),(103,26)], fill=LIGHT if upgraded else STEEL)
    d.line((40,35,102,35), fill=SHADE)
    d.line((40,36,101,36), fill=DEEP)


def preview(d, part):
    if part == "frame":
        # Broad grip, narrow backstrap and open guard form the family silhouette.
        d.polygon([(39,38),(58,39),(55,47),(49,63.5),(47,65),(33,63),
                   (30.5,62.5),(36,48),(38,43),(35,42)], fill=GRIP, outline=EDGE)
        d.line([(52,51),(64,52),(69,50),(72,46),(73,40)], fill=EDGE, width=3)
        d.line([(54,51),(64,51),(68,49),(70,46)], fill=METAL)
        d.polygon([(36,34),(104,34),(103,39),(99,40),(77,40),(73,44),
                   (54,43),(50,41),(41,42),(34,41),(33,39)], fill=SHADE, outline=EDGE)
        d.line([(38,38),(53,38),(57,40),(72,40),(75,38),(101,38)], fill=METAL)
        d.line((47,39,51,39), fill=STEEL)
    elif part == "factory_grip":
        d.polygon([(40,43),(52,45),(47,62),(34,61)], fill=GRIP_LIGHT, outline="#635d59")
    elif part == "factory_trigger":
        d.line([(61,41),(60,45),(61,47),(63,48)], fill=DEEP, width=2)
        d.line([(61,42),(60.5,45),(62,47)],fill=STEEL)
    elif part == "factory_mag":
        d.polygon([(30.8,62.5),(47.8,65),(47,67),(45.5,67.8),(30,65),(29.5,64)], fill=SHADE,outline=EDGE)
        d.line([(31,63.6),(46.3,66)],fill=METAL)
    elif part == "factory_slide":
        slide(d, False)
    elif part == "slide":
        slide(d, True)
    elif part == "optic":
        # Low rear housing with a single visible, glazed edge.
        d.polygon([(42,24),(42,19),(45,16),(51,16),(54,19),(55,22),
                   (60,22),(60,25),(42,25)], fill=SHADE, outline=EDGE)
        d.polygon([(44,20),(46,17),(50,17),(52,20),(52,21),(44,21)], fill=LENS)
        d.line((45,19,47,17), fill=LIGHT)
        d.line((45,23,57,23), fill=METAL)
        d.line((43,25,59,25), fill=SHADE)
    elif part == "magazine":
        d.polygon([(31,62),(48,65),(47,70),(45,72),(28,69),(28,67)],
                  fill=SHADE, outline=EDGE)
        d.line((31,64,46,67), fill=METAL)
        d.line((30,67,45,70), fill=DEEP)
    elif part == "suppressor":
        d.polygon([(104,28),(108,28),(110,26),(132,26),(134,28),(134,33),
                   (132,35),(110,35),(108,33),(104,33)], fill=SHADE, outline=EDGE)
        d.line((110,28,131,28), fill=STEEL)
        d.line((110,33,131,33), fill=DEEP)
        d.line((108,29,108,32), fill=METAL)
        d.line((131,29,131,32), fill=METAL)
    elif part == "trigger":
        d.polygon([(59,42),(64,42),(62,45),(62,46),(64,47),(63,48),
                   (60,47),(59,45)], fill=METAL, outline=EDGE)
        d.line([(61,43),(61,45),(62,46)], fill=LIGHT)
    elif part == "wide_optic":
        d.polygon([(40,23),(42,21),(44,21),(44,18),(63,18),(63,22),
                   (66,23),(66,25),(40,25)], fill=SHADE, outline=EDGE)
        d.rounded_rectangle((42,14,63,21), radius=3, fill=METAL, outline=EDGE)
        d.ellipse((43,14,50,21), fill=DEEP, outline=EDGE)
        d.ellipse((45,15,49,19), fill=LENS)
        d.point((46,16), fill=GLINT)
        d.line((52,15,59,15), fill=STEEL)
        d.line((59,17,59,19), fill=SHADE)
        d.line((44,23,62,23), fill=METAL)
    elif part == "long_magazine":
        d.polygon([(31,62),(48,65),(44,75),(42,77),(24,73),(25,69)],
                  fill=METAL, outline=EDGE)
        d.line((32,64,46,67), fill=SHADE)
        d.line((29,68,43,71), fill=SHADE)
        d.line((27,71,42,74), fill=STEEL)
        d.line((26,73,41,76), fill=DEEP)
    elif part == "quiet_muzzle":
        d.rectangle((104,28,111,33), fill=SHADE, outline=EDGE)
        d.polygon([(108,27),(112,24),(136,24),(142,27),(142,33),(138,36),
                   (112,36),(108,33)], fill=METAL, outline=EDGE)
        d.polygon([(110,28),(113,25),(136,25),(140,27),(136,28)], fill=STEEL)
        d.line((112,34,138,34), fill=SHADE)
        for x in (115,119,123):
            d.line((x,30,x-1,32), fill=DEEP)
        d.line((139,29,139,32), fill=DEEP)
    elif part == "flat_trigger":
        d.polygon([(59,42),(64,42),(63,47),(65,48),(64,49),(59,48)],
                  fill=SHADE, outline=EDGE)
        d.line((60,43,60,47), fill=LIGHT)
    elif part == "heavy_slide":
        slide(d, False)
        d.polygon([(37,28),(41,25),(101,25),(104,27),(104,34),(101,36),
                   (39,36),(37,34)], fill=SHADE, outline=EDGE)
        d.line([(39,28),(42,26),(99,26),(103,28)], fill=STEEL)
        d.rectangle((61,27,75,30), fill=DEEP)
        d.line((62,27,72,27), fill=METAL)
        d.line((77,32,99,32), fill=METAL)


def icon(d, part):
    if part == "optic":
        d.polygon([(5,16),(5,10),(9,6),(16,6),(20,10),(21,15),
                   (26,15),(27,18),(24,20),(5,20)], fill=SHADE, outline=EDGE)
        d.polygon([(7,11),(10,8),(15,8),(18,11),(18,14),(7,14)], fill=LENS)
        d.line((8,11,11,8), fill=GLINT)
        d.line((7,17,24,17), fill=STEEL)
    elif part == "magazine":
        d.polygon([(12,3),(22,5),(20,8),(17,17),(20,18),(19,21),(7,19),
                   (7,16),(9,15)], fill=METAL, outline=EDGE)
        d.line((13,5,19,6), fill=LIGHT)
        d.line((11,14,13,7), fill=STEEL)
        d.polygon([(8,15),(20,17),(20,20),(18,21),(6,19),(6,17)], fill=SHADE, outline=EDGE)
        d.line((8,17,18,19), fill=METAL)
    elif part == "suppressor":
        d.rectangle((2,10,6,14), fill=SHADE, outline=EDGE)
        d.rounded_rectangle((5,7,29,17), radius=3, fill=SHADE, outline=EDGE)
        d.line((8,9,25,9), fill=STEEL)
        d.line((8,15,25,15), fill=DEEP)
        d.line((26,10,26,14), fill=METAL)
    elif part == "trigger":
        d.polygon([(9,4),(20,4),(23,6),(22,10),(18,11),(15,15),
                   (15,17),(18,19),(17,20),(12,19),(10,16),(11,12),
                   (13,9),(9,8)], fill=METAL, outline=EDGE)
        d.line([(11,5),(19,5),(21,6)], fill=LIGHT)
        d.line([(15,10),(12,14),(12,17)], fill=STEEL)
        d.point((19,7), fill=DEEP)
    elif part == "slide":
        d.polygon([(2,11),(5,8),(26,8),(29,10),(29,15),(26,17),(2,17)], fill=STEEL, outline=EDGE)
        d.line((5,10,26,10), fill=LIGHT)
        d.line((3,15,26,15), fill=SHADE)
        d.rectangle((12,9,17,11), fill=SHADE)
        for x in (6,9,23,26):
            d.line((x,11,x-1,14), fill=METAL)
    elif part == "wide_optic":
        d.polygon([(4,18),(9,16),(10,13),(23,13),(24,16),(28,17),(28,20),(4,20)],
                  fill=SHADE, outline=EDGE)
        d.rounded_rectangle((4,5,27,15), radius=3, fill=METAL, outline=EDGE)
        d.ellipse((4,5,14,15), fill=DEEP, outline=EDGE)
        d.ellipse((6,7,12,13), fill=LENS)
        d.line((7,10,9,8), fill=GLINT)
        d.line((16,7,23,7), fill=STEEL)
        d.line((23,9,23,12), fill=SHADE)
        d.line((7,18,25,18), fill=METAL)
    elif part == "long_magazine":
        d.polygon([(13,1),(22,3),(22,6),(17,21),(14,23),(4,20),(5,17)],
                  fill=METAL, outline=EDGE)
        d.line((14,3,20,4), fill=LIGHT)
        d.line((9,13,18,15), fill=SHADE)
        d.line((8,16,17,18), fill=SHADE)
        d.line((6,19,15,21), fill=STEEL)
    elif part == "quiet_muzzle":
        d.rectangle((1,10,6,14), fill=SHADE, outline=EDGE)
        d.polygon([(4,9),(8,6),(25,6),(30,9),(30,15),(26,18),(8,18),(4,15)],
                  fill=METAL, outline=EDGE)
        d.line([(6,10),(9,7),(24,7),(28,9)], fill=STEEL)
        for x in (11,15,19):
            d.line((x,11,x-2,14), fill=DEEP)
        d.line((7,16,26,16), fill=SHADE)
    elif part == "flat_trigger":
        d.polygon([(10,4),(21,4),(23,6),(22,10),(17,11),(15,18),(18,18),
                   (18,21),(10,20),(12,9),(9,8)], fill=SHADE, outline=EDGE)
        d.line([(11,5),(19,5),(21,6)], fill=STEEL)
        d.line((14,10,12,18), fill=LIGHT)
        d.point((19,7), fill=DEEP)
    elif part == "heavy_slide":
        d.polygon([(2,11),(6,7),(25,7),(29,10),(29,16),(26,18),(3,18)],
                  fill=SHADE, outline=EDGE)
        d.line([(4,11),(7,8),(24,8),(27,10)], fill=STEEL)
        for x in (8,12,16):
            d.line((x,11,x-2,15), fill=METAL, width=2)
        d.line((18,14,26,14), fill=METAL)


# Each drawing uses its own native grid. Paired strokes define the lit face
# and its supporting edge; transparent pixels preserve the frame underneath.
SERIES = ("race_sight", "hooded_optic", "flush_mag", "finger_mag", "short_mag",
          "muzzle_ring", "pocket_muzzle", "paced_trigger", "angled_trigger",
          "light_slide", "ridge_slide", "service_slide", "rubber_grip", "slim_grip", "walnut_grip")
WALNUT, GRAIN, HONEY = "#85634f", "#6a5046", "#ac8561"
RUBBER, RIB = "#5c5b58", "#807e71"


def series_preview(d, part):
    def body(points, fill):
        d.polygon(points, fill=fill, outline=EDGE)
    def line(points, color):
        d.line(points, fill=color)
    if part == "race_sight":
        body([(40,24),(40,20),(42,18),(46,18),(47,21),(51,21),(52,18),
              (56,18),(57,21),(58,24)], METAL)
        line((42,19,45,19), GLINT)
        line((53,19,55,19), GLINT)
        line((42,23,55,23), SHADE)
    elif part == "hooded_optic":
        body([(40,24),(41,19),(46,14),(65,14),(70,18),(70,22),(73,23),(73,25),(41,25)], SHADE)
        body([(44,19),(48,15),(63,15),(66,18),(66,21),(44,21)], LENS)
        line([(46,19),(49,16),(60,16)], LIGHT)
        line([(48,14),(65,14),(69,17)], STEEL)
        line((44,23,69,23), METAL)
    elif part == "flush_mag":
        body([(31,62),(48,65),(47,67),(44,68),(31,66),(30,64)], SHADE)
        line((32,63,46,66), LIGHT)
    elif part == "finger_mag":
        body([(31,62),(48,65),(53,63),(54,65),(52,69),(49,71),(30,68),(29,66)], SHADE)
        line([(31,64),(47,67),(51,66)], STEEL)
        line([(32,67),(48,70),(51,68)], METAL)
    elif part == "short_mag":
        body([(32,62),(47,65),(46,67),(42,67),(32,65)], DEEP)
        line((35,64,43,65), METAL)
    elif part == "muzzle_ring":
        body([(103,27),(106,25),(111,25),(113,27),(113,34),(111,36),(106,36),(103,34)], METAL)
        line([(105,28),(107,26),(110,26)], LIGHT)
        line((110,29,110,33), DEEP)
        d.point((111,31), EDGE)
    elif part == "pocket_muzzle":
        body([(104,28),(107,28),(109,26),(119,26),(122,28),(122,33),(119,35),
              (109,35),(107,33),(104,33)], SHADE)
        line((110,27,118,27), STEEL)
        line((110,33,118,33), DEEP)
        line((108,29,108,32), METAL)
    elif part == "paced_trigger":
        body([(59,42),(65,42),(63,44),(62,46),(64,48),(62,49),(59,47),(58,44)], METAL)
        line([(60,43),(60,46),(62,47)], LIGHT)
    elif part == "angled_trigger":
        body([(60,42),(65,42),(62,45),(59,47),(64,47),(63,49),(57,49),(57,46)], SHADE)
        line([(61,43),(58,47),(60,48)], STEEL)
    elif part in ("light_slide", "ridge_slide", "service_slide"):
        slide(d, False)
        if part == "light_slide":
            body([(37,28),(41,25),(103,25),(105,27),(105,34),(101,36),(39,36),(37,34)], STEEL)
            line((42,26,100,26), GLINT)
            for x, width in [(45,11),(81,16)]:
                d.polygon([(x,28),(x+width,28),(x+width-3,32),(x-2,32)], fill=METAL)
                line((x,32,x+width-3,32), LIGHT)
            line((61,27,73,27), SHADE)
        elif part == "ridge_slide":
            body([(33,28),(39,23),(99,23),(105,26),(105,34),(102,37),(35,37),(33,34)], METAL)
            line([(36,27),(41,24),(99,24),(102,26)], LIGHT)
            line((40,27,100,27), SHADE)
            line((37,35,101,35), DEEP)
        else:
            body([(37,28),(40,25),(103,25),(105,27),(105,35),(102,36),(39,36),(37,34)], SHADE)
            line((41,26,101,26), STEEL)
            line((56,32,97,32), METAL)
            d.rectangle((61,27,72,29), fill=DEEP)
    elif part in ("rubber_grip", "slim_grip", "walnut_grip"):
        if part == "rubber_grip":
            body([(40,42),(53,44),(50,51),(48,53),(49,55),(46,63),(33,61),(35,56),
                  (37,54),(36,52),(38,48),(40,46)], RUBBER)
            for x,y in [(41,47),(39,52),(38,57)]:
                line((x,y,x+7,y+1), RIB)
                line((x,y+1,x+6,y+2), DEEP)
        elif part == "slim_grip":
            body([(42,43),(52,45),(47,62),(36,60),(37,55)], METAL)
            line([(42,45),(39,54),(37,59)], LIGHT)
            line((49,46,45,59), SHADE)
            d.point((40,58), DEEP)
        else:
            body([(40,42),(53,44),(52,48),(47,63),(33,61),(35,55)], WALNUT)
            line([(39,47),(37,54),(35,59)], HONEY)
            line([(48,46),(44,51),(43,55),(39,59)], GRAIN)
            line([(48,50),(46,54),(46,57)], HONEY)
            d.point((48,46), LIGHT)
            d.point((38,59), SHADE)


def series_icon(d, part):
    def body(points, fill):
        d.polygon(points, fill=fill, outline=EDGE)
    def line(points, color):
        d.line(points, fill=color)
    if part == "race_sight":
        body([(3,14),(5,14),(7,7),(12,7),(13,11),(19,11),(20,7),(25,7),
              (27,14),(29,15),(29,18),(3,18)], METAL)
        line((8,8,11,8), GLINT)
        line((21,8,24,8), GLINT)
        line((5,16,27,16), STEEL)
    elif part == "hooded_optic":
        body([(2,14),(6,8),(10,5),(23,5),(27,9),(27,14),(30,16),(29,19),(2,19)], SHADE)
        body([(5,13),(9,7),(22,7),(24,9),(24,14),(5,14)], LENS)
        line([(7,12),(10,8),(17,8)], LIGHT)
        line((5,17,26,17), METAL)
    elif part in ("flush_mag", "finger_mag", "short_mag"):
        if part == "flush_mag":
            body([(13,2),(23,3),(18,18),(19,19),(18,21),(6,20),(6,18),(8,17)], METAL)
            line((13,4,20,5), LIGHT)
            line((8,18,17,19), GLINT)
        elif part == "finger_mag":
            body([(12,3),(22,5),(18,17),(24,15),(24,18),(20,21),(6,19),(7,16)], METAL)
            line((13,5,20,6), LIGHT)
            line([(8,17),(18,19),(22,17)], STEEL)
        else:
            body([(12,6),(21,7),(18,17),(18,19),(9,18),(9,16)], SHADE)
            line((13,8,19,9), STEEL)
            line((10,16,17,17), METAL)
        for x,y in [(13,11),(12,14)]:
            line((x,y,x+4,y+1), DEEP)
    elif part == "muzzle_ring":
        body([(7,9),(11,6),(21,6),(25,9),(25,15),(21,18),(11,18),(7,15)], METAL)
        d.ellipse((6,6,15,18), fill=STEEL, outline=EDGE)
        d.ellipse((8,9,12,15), fill=DEEP, outline=EDGE)
        line((15,7,20,7), LIGHT)
        line((18,14,20,11), SHADE)
    elif part == "pocket_muzzle":
        d.rectangle((5,10,9,15), fill=DEEP, outline=EDGE)
        d.rounded_rectangle((8,7,26,17), radius=3, fill=SHADE, outline=EDGE)
        line((11,8,22,8), STEEL)
        line((11,15,22,15), DEEP)
        line((24,10,24,14), METAL)
    elif part == "paced_trigger":
        body([(6,5),(22,5),(25,8),(23,10),(18,11),(15,14),(15,16),
              (19,20),(17,21),(11,18),(10,14),(12,9),(6,9)], METAL)
        line([(8,6),(21,6),(23,8)], LIGHT)
        line([(14,11),(12,14),(13,17),(16,19)], STEEL)
    elif part == "angled_trigger":
        body([(8,4),(22,4),(24,7),(21,10),(17,10),(12,17),(19,17),
              (17,20),(7,20),(8,16),(14,8),(8,8)], SHADE)
        line((10,5,20,5), LIGHT)
        line([(15,10),(10,17),(15,18)], STEEL)
    elif part in ("light_slide","ridge_slide","service_slide"):
        metal = {"light_slide":STEEL, "ridge_slide":METAL, "service_slide":SHADE}[part]
        body([(2,11),(6,7),(27,7),(30,9),(30,15),(27,17),(2,17)], metal)
        line((6,8,26,8), LIGHT if part != "service_slide" else METAL)
        if part == "light_slide":
            for x in (7,20):
                d.polygon([(x,10),(x+6,10),(x+4,13),(x-1,13)], fill=METAL)
                line((x,14,x+4,14), LIGHT)
        elif part == "ridge_slide":
            body([(3,9),(7,5),(27,5),(29,8),(5,10)], METAL)
            line((8,6,26,6), LIGHT)
            for x in (8,12,16):
                line((x,11,x-2,14), SHADE)
        else:
            for x in (6,9,12):
                line((x,10,x-2,14), METAL)
            line((16,13,26,13), METAL)
    else:
        if part == "rubber_grip":
            body([(11,3),(22,4),(24,6),(21,12),(22,14),(18,21),(6,20),
                  (7,17),(9,15),(8,13),(11,9),(10,7)], RUBBER)
            for x,y in [(13,7),(12,11),(10,15)]:
                line((x,y,x+6,y+1), RIB)
                line((x,y+1,x+6,y+2), DEEP)
        elif part == "slim_grip":
            body([(13,2),(22,4),(17,21),(7,19),(9,13)], METAL)
            line([(14,4),(11,12),(9,18)], LIGHT)
            line((20,6,16,18), SHADE)
            d.point((17,6), DEEP)
        else:
            body([(12,2),(22,4),(24,6),(18,21),(6,19),(7,15)], WALNUT)
            line([(13,4),(11,10),(8,17)], HONEY)
            line([(20,6),(16,10),(15,14),(12,17)], GRAIN)
            line([(20,10),(18,14),(17,17)], HONEY)
            d.point((18,6), LIGHT)
            d.point((10,17), SHADE)



# The satin slide, warm frame and grip panel have separate contrast ranges.
INK = "#45474b"
RAIL = "#626972"
SATIN = "#919da2"
CHAMFER = "#b2bcbc"
FRAME = "#68645f"
BASE = ("frame","factory_slide","factory_grip","factory_mag","factory_trigger")
SLIDES = ("factory_slide","slide","heavy_slide","light_slide","ridge_slide","service_slide")
MAGS = ("factory_mag","magazine","long_magazine","flush_mag","finger_mag","short_mag")
FINISH = ("factory_grip","rubber_grip","slim_grip","walnut_grip")


def screw(p, x, y, dark=INK):
    p.ellipse((x-0.9,y-0.85,x+0.9,y+0.85),SHADE,dark)
    p.line((x-0.45,y+0.25,x+0.4,y-0.25),LIGHT,0.45)


def detail(p, part):
    line, face = p.line, p.polygon
    if part == "frame":
        face([(33.3,39),(36.4,37.2),(54.2,37.3),(59,39.1),(72,39.1),
              (76,37.2),(103.5,37.2),(102,39.1),(77.2,39.7),(73,43),
              (57.3,42.7),(52.2,40.8),(41,41.4),(36.3,42)],FRAME,EDGE)
        line([(35.4,39.2),(40,38.2),(53,38.2),(56,39.5)],"#948b80",0.65)
        line([(75,40),(78,38.9),(98,38.9)],"#8b8780",0.55)
        face([(49.4,37.5),(56.6,37.5),(58,38.5),(57.1,39.5),(50,39.4)],METAL,INK)
        line((50.1,38,55.8,38),CHAMFER,0.5)
        screw(p,44.5,39.8)
        face([(52,43.5),(55,43.8),(53.9,46.8),(51.8,47.2),(50.7,46)],METAL,EDGE)
        line([(54,50.5),(63.6,51.4),(67.7,49.6),(71.1,45)],CHAMFER,0.65)
        line([(36.5,48),(33,57.3),(31.9,60.9)],"#a49583",0.75)
        line([(50.3,59.7),(48.9,63),(46.7,64)],"#514c4c",0.75)
    elif part in SLIDES:
        # Distinct bevels separate the upper plane, the flat side and the bearing edge.
        if part != "light_slide":
            rim = STEEL if part in ("heavy_slide","service_slide") else CHAMFER
            face([(37.5,28.6),(41.4,25),(98.9,25),(103.3,26.6),
                  (102,27.5),(41.8,27.5)],rim)
            line([(40.7,26.4),(43,25.6),(80,25.6)],LIGHT,0.55)
            line((75.4,28,98.3,28),SATIN,0.55)
        face([(59.8,26.6),(72.9,26.6),(75.2,28),(74.4,30.8),
              (60.1,30.8),(59.2,29.7)],RAIL,INK)
        face([(61.1,27.3),(71.8,27.3),(73.9,28.4),(73.7,29.6),
              (61.2,29.6)],STEEL)
        line((62,27.8,70.1,27.8),LIGHT,0.5)
        line([(38.2,34.1),(40.4,35.2),(100.5,35.2),(103.2,33.9)],DEEP,0.65)
        if part == "light_slide":
            for x, wide in ((45,10),(81,16)):
                face([(x,28.8),(x+wide,28.8),(x+wide-2.6,32),(x-1.7,32)],RAIL,INK)
                line((x-0.4,32.4,x+wide-2.2,32.4),LIGHT,0.45)
        else:
            grooves = {
                "factory_slide": (43,46,49,52), "slide": (43,46,49,52,89,92,95,98),
                "heavy_slide": (46,51,56), "ridge_slide": (43,46.8,50.6,54.4),
                "service_slide": (43,46,49)
            }[part]
            for x in grooves:
                face([(x,28.8),(x+1.5,28.8),(x-0.7,33.4),(x-2.1,33.4)],RAIL if part == "slide" else DEEP)
                line((x+1.65,29.1,x-0.4,33.4),SATIN,0.48)
        if part in ("factory_slide","ridge_slide","service_slide","heavy_slide"):
            face([(76.6,28.8),(96.7,28.8),(99.7,30.1),(98.4,30.8),
                  (77.3,30.8),(75.8,30.1)],"#68727a")
            line([(76.9,30.8),(97.9,30.8),(99,30.3)],SATIN,0.48)
        # Small stamped ridge emblem, with the broad blank metal face around it.
        if part not in ("light_slide","slide"):
            line([(82.1,32.1),(84.4,30),(85.5,31.3),(86.7,30.4),(88.2,32.1)],"#737d82",0.5)
        face([(101.5,27.5),(104.4,27),(104.4,34.1),(101.5,35.4)],RAIL)
        line((103.2,28.6,103.2,32.9),DEEP,0.75)
        for x, w in ((39,4.6),(97,3.7)):
            face([(x,24.2),(x+0.8,22.2),(x+w,22.2),(x+w,24.2)],DEEP,INK)
            line((x+1.1,22.6,x+w-0.35,22.6),SATIN,0.45)
    elif part in FINISH:
        if part == "factory_grip":
            face([(40.9,44.1),(50.8,45.5),(46.6,60.8),(35.5,59.5)],"#817569","#6b625d")
            # Broken, staggered checkering follows the panel's rake.
            for row in range(5):
                for col in range(4):
                    x=41.2-row*0.68+col*1.95+(row%2)*0.48
                    y=48.1+row*1.95+col*0.23
                    line((x,y,x+0.6,y-0.4),"#6c635d",0.5)
            # A slightly raised thumb rest breaks the top of the textured field.
            face([(40.8,44.7),(47,45.6),(45.9,47.2),(40.3,46.5)],"#a59684")
            line([(40.4,46.8),(45.7,47.5),(46.9,46.6)],"#70645a",0.5)
            line([(39,45.1),(36.9,52.4),(34.9,59.3)],"#b19f88",0.6)
        elif part == "walnut_grip":
            line([(41.6,45.4),(40,50.1),(39.8,54.3),(37.7,58.8)],"#bd916b",0.6)
            line([(46.1,46.4),(42.4,50.8),(42.7,54.8),(39.7,58.4)],"#775541",0.68)
            line([(49.6,48.5),(46,55.2),(45.4,60.2)],"#a07757",0.6)
        elif part == "slim_grip":
            face([(42.1,46),(48.9,46.3),(45.5,58.9),(38.7,58.7)],"#818c91",RAIL)
            line((42.8,47.3,40.2,55),CHAMFER,0.55)
        else:
            for x,y in ((41,47),(39.6,52),(38.4,57)):
                for t in (1.0,3.1,5.2):
                    line((x+t,y+0.5,x+t+0.55,y-0.4),"#969184",0.45)
        screw(p,47.8,46.2)
        screw(p,38.8,59.2)
    elif part in ("optic","wide_optic","hooded_optic"):
        if part == "wide_optic":
            face([(45.1,17.1),(46.5,15.7),(48,16.2),(46.1,19)],"#a0cac3")
            for x in (54.1,56,60.4):
                line((x,16.5,x,19.3),RAIL,0.45)
            screw(p,59.8,22.9)
        else:
            x,y,w = (44.3,20.4,6.8) if part=="optic" else (45.8,20.4,17.7)
            face([(x,y),(x+2.6,y-2.8),(x+w,y-2.8),(x+w,y-1.7),(x+2.9,y-1.7)],
                 "#a8c6bd")
            face([(x+w-2,y-2.75),(x+w-0.5,y-2.75),(x+w-3.2,y-0.25),
                  (x+w-4.7,y-0.25)],"#93bab6")
            line((x+1.3,y,x+w-1,y),"#668a8c",0.6)
            screw(p,53.6 if part=="optic" else 66.4,23.2)
        line((43.4,24.6,57,24.6),DEEP,0.6)
    elif part == "race_sight":
        for x in (42,53):
            line([(x,20.7),(x+1,19.3),(x+2.2,19.3)],"#bdc8b0",0.7)
        line((42,23.6,56,23.6),DEEP,0.55)
    elif part in ("suppressor","quiet_muzzle","pocket_muzzle","muzzle_ring"):
        end={"suppressor":134,"quiet_muzzle":142,"pocket_muzzle":122,"muzzle_ring":113}[part]
        tall = part in ("quiet_muzzle","muzzle_ring")
        face([(end-3.1,27.3),(end-0.8,28.3),(end-0.8,32.7),(end-3.1,34)],RAIL,DEEP)
        line((end-1.6,29.1,end-1.6,32.1),INK,0.8)
        if part != "muzzle_ring":
            for x in (109.5,111.2):
                line((x,29,x,32.5),SATIN,0.55)
            if part == "suppressor":
                face([(112.5,26.7),(129.4,26.7),(131,28.3),(129.4,29.6),
                      (112.5,29.6),(111.1,28.4)],"#819098")
                face([(112,31.5),(130.2,31.5),(129,33.7),(113,33.7)],"#565f68")
                for x in (113.4,115,129.2):
                    line([(x,27.3),(x+0.7,28.6),(x+0.7,32.2),(x,33.4)],DEEP,0.62)
            elif part == "pocket_muzzle":
                line([(112,30.2),(116.7,30.2),(117.8,31.2)],METAL,0.65)
            line((113.7,28.5,end-5.5,28.5),CHAMFER,0.55)
        if tall:
            line((106,28.3,106,32.9),SATIN,0.55)
    elif part in MAGS:
        if part in ("magazine","long_magazine"):
            lip = 69.4 if part == "magazine" else 74
            face([(29,lip-1.7),(43.9,lip+0.9),(43.1,lip+1.9),(28.3,lip-0.7)],"#869099")
            y = 68.5 if part=="magazine" else 71.8
            face([(29.7,y-1.4),(44.8,y+1.2),(44,y+2.4),(29,y-0.3)],RAIL)
        line((32.6,63.4,46,65.7),SATIN,0.55)
    elif part in ("trigger","paced_trigger","angled_trigger","flat_trigger"):
        ends = {"trigger":(61.4,46.3),"paced_trigger":(60.7,46.3),
                "angled_trigger":(58.8,46.7),"flat_trigger":(60.5,47.5)}
        line([(62,42.6),ends[part]],CHAMFER,0.55)


def layer(part, view):
    size = (462,234) if view == "preview" else (92,60)
    image = Image.new("RGBA", size)
    p = Pen(image,view)
    (series_preview if part in SERIES else preview)(p,part)
    # A baseplate's bevel stops at its stepped profile, even on the shortest cut.
    silhouette = image.getchannel("A") if part in MAGS else None
    detail(p,part)
    if silhouette is not None:
        image.putalpha(silhouette)
    return image


def draw_icon(part):
    image = Image.new("RGBA",(64,48))
    p = Pen(image,"icon")
    (series_icon if part in SERIES else icon)(p,part)
    if part in MAGS:
        p.line((14,7.5,11.8,14.2),SATIN,0.6)
        for x,y in ((16.5,9.8),(15.6,12.3)):
            p.ellipse((x-0.65,y-0.65,x+0.65,y+0.65),DEEP)
    elif part in SLIDES:
        p.line([(3.1,15.8),(5.1,16.5),(24.8,16.5)],RAIL,0.6)
    elif part in ("trigger","flat_trigger","paced_trigger","angled_trigger"):
        screw(p,18.7,7)
    elif part in ("optic","hooded_optic"):
        x,y = (10,10) if part=="optic" else (8.5,11)
        p.polygon([(x,y),(x+2,y-2),(x+3.8,y-2),(x+1.8,y)],"#9bbeb8")
        screw(p,23 if part=="optic" else 25,17)
    elif part == "wide_optic":
        p.line((7.4,11.7,10.7,8.3),"#a5c8c2",0.7)
        p.line((19.5,8.2,19.5,12.4),SATIN,0.6)
    elif part == "race_sight":
        p.line((8.3,9.7,10.8,9.7),"#c3cbb4",0.7)
        p.line((21.4,9.7,23.8,9.7),"#c3cbb4",0.7)
    elif part in ("suppressor","pocket_muzzle","quiet_muzzle","muzzle_ring"):
        end = {"suppressor":27, "quiet_muzzle":28.5, "pocket_muzzle":25, "muzzle_ring":12}[part]
        p.line([(end-1,8.4),(end,10),(end,14),(end-1,15.5)],RAIL,0.65)
    elif part in FINISH:
        screw(p,17.8,6)
        screw(p,10.4,17.3)
    return image


def pack(view, images, filename):
    # There are large empty margins between the muzzle, the sights and the grip.
    # Store trimmed layers together and retain their original mounting positions.
    width = 512 if view == "preview" else 128
    regions, offsets = [], []
    x = y = row_height = 0
    for im in images:
        left,top,right,bottom = im.getbbox()
        w,h = right-left,bottom-top
        if x+w > width:
            x,y,row_height = 0,y+row_height,0
        regions.append((x,y,w,h))
        offsets.append((left,top))
        x += w+1
        row_height = max(row_height,h+1)
    atlas = Image.new("RGBA",(width,y+row_height))
    for im,(x,y,w,h) in zip(images,regions):
        atlas.paste(im.crop(im.getbbox()),(x,y))
    atlas.save(OUT/filename)
    name = view.upper()
    return (f"const {name}_REGIONS := [\n" +
            "".join(f"\tRect2({x}, {y}, {w}, {h}),\n" for x,y,w,h in regions) + "]\n" +
            f"const {name}_OFFSETS := [\n" +
            "".join(f"\tVector2({x}, {y}),\n" for x,y in offsets) + "]\n")


ITEMS = OUT.parents[2]/"characters/items"


def factory(empty=False):
    canvas = Image.new("RGBA",(92,60))
    for part in BASE:
        if part != "factory_mag" or not empty:
            canvas.alpha_composite(layer(part,"held"))
    return canvas.crop((28,16,68,46))


def draw_magazines():
    # Reuse the mounted baseplate exactly. The reload socket is (-4,-4)
    # relative to the grip at (18,16) in the held artwork.
    for part,name in zip(MAGS,("sidearm","extended","long","flush","finger","short")):
        mounted = layer(part,"held")
        _,_,right,bottom = mounted.getbbox()
        x0 = 24
        y0 = 24
        im = Image.new("RGBA",(max(right-x0,17), bottom-y0))
        d = ImageDraw.Draw(im)
        x = 28-x0
        d.polygon([(x+7,0),(x+15,1),(x+15,4),(x+10,20),(x+1,18)],METAL,INK)
        d.polygon([(x+8,2),(x+12,2),(x+8,16),(x+4,16)],SATIN)
        d.line([(x+8,2),(x+10,2),(x+6,14)],CHAMFER)
        d.line([(x+13,5),(x+10,15)],RAIL)
        for i in range(3):
            d.point((x+10-i,6+3*i),INK)
        # Only the floorplate projects below the nine logical rows hidden by the grip.
        im.paste((0,0,0,0), (0,18,im.width,im.height))
        im.alpha_composite(mounted.crop((x0,y0,x0+im.width,bottom)))
        im.save((ITEMS if part=="factory_mag" else OUT)/(name+"_magazine.png"))


def export_factory():
    factory().save(ITEMS/"sidearm.png")
    factory(True).save(ITEMS/"sidearm_empty.png")
    draw_magazines()


if __name__ == "__main__":
    parts = PARTS + SERIES
    names = BASE + parts
    layout = "# Generated by draw_parts.py in native texture pixels.\nextends RefCounted\n\n"
    for view,filename in (("preview","pistol_preview.png"),("held","pistol_held_parts.png")):
        layout += pack(view,[layer(name,view) for name in names],filename)+"\n"
    (OUT/"pistol_atlas.gd").write_text(layout)
    icons = Image.new("RGBA",(64,48*len(parts)))
    for i,part in enumerate(parts):
        icons.paste(draw_icon(part),(0,i*48))
    icons.save(OUT/"part_icons.png")
    export_factory()
