"""Editable, integer-pixel treasure masters. Each drawing is independent of its concept image."""
import math
from pathlib import Path

from PIL import Image, ImageDraw

DEST = Path(__file__).parent
BRONZE, GOLD, AMBER, LIGHT = "#584032", "#af793f", "#e3ad5b", "#ffe09a"
IRON, STEEL, SILVER, PEARL = "#3e4855", "#77899a", "#b1c2cf", "#f2eee3"
RUBY, RED = "#843449", "#e25961"
CLEAR = (0, 0, 0, 0)


class Master:
    def __init__(self, width, height):
        self.image = Image.new("RGBA", (width, height))
        self.d = ImageDraw.Draw(self.image)
        self.poly = self.d.polygon
        self.line = self.d.line
        self.oval = self.d.ellipse
        self.arc = self.d.arc
        self.box = self.d.rectangle

    def link(self, x, y, w, h, gold=False):
        edge, mid, shine = (BRONZE, AMBER, LIGHT) if gold else (IRON, SILVER, PEARL)
        self.oval((x,y,x+w,y+h), mid, edge)
        self.oval((x+2,y+2,x+w-2,y+h-2), CLEAR, edge)
        self.arc((x+1,y+1,x+w-1,y+h-1),180,280,shine)

    def rose_cut(self, x, y, r, tones=(IRON, STEEL, SILVER, PEARL)):
        edge, dark, mid, pale = tones
        rim = [(x-r,y-1),(x-r+1,y-r+1),(x,y-r),(x+r-1,y-r+1),
               (x+r,y),(x+1,y+r),(x-1,y+r)]
        self.poly(rim,mid,edge)
        self.poly([(x-r+1,y),(x+1,y+1),(x,y+r-1)],dark)
        self.line([(x-r+2,y-1),(x-1,y-r+1),(x+1,y-r+1)],pale)
        self.d.point((x+1,y+1),pale)


def ocean_heart():
    a = Master(82, 71)
    for side in (-1,1):
        for n,(dx,y) in enumerate([(36,1),(32,5),(29,9),(25,12),(21,16),(17,19),(13,22),(9,24),(5,26)]):
            x=40+side*dx
            if n%2:
                a.rose_cut(x,y+2,3)
            else:
                a.link(x-3,y,6,7)
    a.poly([(36,24),(44,24),(42,34),(38,34)],SILVER,IRON)
    a.line([(38,25),(41,25),(40,29)],PEARL)
    a.oval((36,31,43,38),STEEL,IRON)
    edge=[(40,38),(45,34),(51,34),(56,38),(59,43),(59,48),(56,53),(40,69),
          (24,54),(20,48),(20,42),(24,36),(29,34),(35,34)]
    a.poly(edge,SILVER,IRON)
    for x,y in [(39,38),(34,35),(29,35),(25,37),(22,41),(21,46),(23,51),(26,55),
                (30,59),(34,63),(39,67),(44,63),(48,59),(52,55),(56,51),(58,46),
                (57,41),(54,37),(50,35),(45,35)]:
        a.rose_cut(x,y,2)
    a.poly([(40,41),(46,37),(51,38),(55,42),(55,47),(51,52),(40,63),(27,51),(24,46),
            (25,41),(29,38),(34,38)],"#193d80","#1d2d4b")
    a.poly([(26,44),(30,39),(34,39),(38,44),(32,46)],"#5193d3")
    a.poly([(32,46),(38,44),(43,46),(40,55)],"#265bb0")
    a.poly([(42,43),(47,38),(50,39),(53,43),(49,45)],"#3867b0")
    a.poly([(26,46),(32,47),(39,58),(40,62)],"#244578")
    a.poly([(42,48),(50,45),(53,46),(42,59)],"#112e69")
    a.line([(28,42),(31,40),(33,40)],"#a3c5e2")
    return a


def millennium_puzzle():
    a = Master(72, 66)
    a.poly([(6,24),(16,16),(64,16),(55,25),(31,63)],AMBER,BRONZE)
    a.poly([(55,25),(64,16),(59,33),(31,63)],"#9c6937",BRONZE)
    a.poly([(6,24),(55,24),(31,63)],"#d49a48",BRONZE)
    a.line([(7,24),(54,24),(62,17)],LIGHT)
    for pts in [[(14,22),(17,20),(21,20),(23,17)],[(28,23),(32,20),(42,20),(44,17)],
                [(11,30),(19,30),(19,27),(24,27),(24,25)],[(44,25),(44,28),(50,28)],
                [(19,44),(23,44),(23,46),(27,46)],[(31,59),(31,54),(35,54),(35,50),(39,50)],
                [(58,24),(56,29),(58,29)],[(42,44),(45,40),(48,39)]]:
        a.line(pts,"#966737")
    a.poly([(16,34),(21,33),(27,29),(32,28),(37,30),(41,33),(46,33),(44,37),
            (39,37),(34,41),(31,42),(31,46),(28,48),(26,47),(28,44),(28,41),(23,39),(17,38)],LIGHT,BRONZE)
    a.poly([(20,35),(26,32),(31,30),(35,32),(40,35),(34,38),(29,39),(24,37)],GOLD,BRONZE)
    a.oval((27,31,34,38),AMBER,BRONZE)
    a.line([(33,41),(35,44),(38,44),(41,41),(40,39),(38,39),(37,41)],BRONZE,2)
    a.line([(34,41),(36,43),(38,43)],LIGHT)
    a.link(23,2,23,19,True)
    a.box((29,17,37,22),GOLD,BRONZE);a.line([(30,18),(36,18)],LIGHT)
    for x,y,w,h in [(40,12,8,5),(45,15,7,6),(50,18,8,6),(55,22,6,9),(58,29,5,9)]:
        a.link(x,y,w,h,True)
    return a


def arkenstone():
    a = Master(68, 46)
    rim=[(1,27),(5,18),(16,9),(30,4),(47,2),(54,6),(61,13),(65,24),
         (67,29),(58,38),(43,43),(21,43),(9,38)]
    a.poly(rim,"#b5aec2","#484652")
    facets=[
        ([(3,26),(7,18),(17,10),(14,20)],"#e8e1e2"),
        ([(17,10),(30,5),(40,4),(28,12),(17,15)],"#f2d9a7"),
        ([(16,18),(29,13),(39,5),(45,4),(42,13),(32,18)],"#d4d8e7"),
        ([(43,13),(47,4),(52,7),(58,13),(51,15)],"#aab9d1"),
        ([(16,20),(31,16),(42,13),(50,16),(48,23),(36,28),(20,29),(14,25)],"#f3f0e9"),
        ([(3,27),(14,21),(13,27),(9,33)],"#d6d1e5"),
        ([(10,33),(15,27),(20,30),(18,39)],"#a7cbd9"),
        ([(20,30),(36,29),(26,39),(19,41)],"#d2cddb"),
        ([(28,39),(37,30),(47,24),(52,29),(46,37)],"#e4e0e9"),
        ([(49,23),(51,15),(59,14),(64,25),(56,28)],"#c2afcd"),
        ([(53,30),(63,26),(65,29),(60,33)],"#ead8ad"),
        ([(47,38),(57,31),(60,33),(55,37),(42,42)],"#918d9e")]
    for pts,color in facets: a.poly(pts,color)
    a.line([(17,19),(27,14),(32,13)],"#fff7df",2)
    a.line([(22,29),(36,28),(46,24)],"#fff9e9")
    a.line([(9,35),(14,38),(18,40)],"#859da9")
    return a


def five_gem_crown():
    a = Master(87, 51)
    a.oval((5,26,82,48),GOLD,BRONZE); a.oval((10,28,77,43),"#594436",BRONZE)
    a.arc((8,27,79,45),180,352,LIGHT,2)
    # Open scrolls grow out of the front circlet; the centre fleur rises highest.
    for x,y,h in [(7,19,11),(23,11,16),(43,3,21),(64,11,16),(79,19,11)]:
        a.poly([(x-1,y+h+3),(x-3,y+h-2),(x-8,y+h-5),(x-9,y+h-8),(x-7,y+h-10),
                (x-4,y+h-10),(x-2,y+h-7),(x-3,y+6),(x,y+1),(x+3,y+6),
                (x+2,y+h-7),(x+5,y+h-10),(x+8,y+h-9),(x+9,y+h-6),
                (x+6,y+h-7),(x+3,y+h-3),(x+2,y+h+3)],AMBER,BRONZE)
        a.line([(x-2,y+6),(x,y+4),(x,y+h-2)],LIGHT)
        a.oval((x-2,y-2,x+2,y+2),AMBER,BRONZE)
    for x in (12,30,49,68):
        a.arc((x-1,18,x+13,31),10,184,BRONZE,3)
        a.arc((x,18,x+12,30),15,170,AMBER,2)
    a.poly([(4,27),(14,25),(30,24),(43,22),(59,24),(73,25),(81,27),
            (79,39),(65,42),(44,43),(21,42),(7,39)],GOLD,BRONZE)
    a.line([(7,28),(24,26),(43,24),(64,26),(79,28)],LIGHT)
    a.line([(8,38),(22,40),(43,41),(64,40),(78,38)],LIGHT,2)
    for x,y,r,tones in [(12,33,4,(BRONZE,"#8e3249",RED,"#ffaaa1")),
            (27,32,4,(BRONZE,"#a06325","#f1be43","#fff19b")),
            (43,32,6,(BRONZE,"#285785","#418fc4","#b3e4ef")),
            (59,32,4,(BRONZE,"#22695b","#4aa176","#b5e3a6")),
            (74,33,4,(BRONZE,"#65366f","#985fb0","#e7b7ea"))]:
        if x in (27,59):
            a.box((x-r-1,y-r-1,x+r+1,y+r+1),AMBER,BRONZE)
            a.box((x-r,y-r,x+r,y+r),tones[2],tones[1])
            a.line([(x-r+1,y+1),(x-r+1,y-r+1),(x+1,y-r+1)],tones[3])
        else:
            a.oval((x-r-2,y-r-2,x+r+2,y+r+2),AMBER,BRONZE)
            a.rose_cut(x,y,r,tones)
    return a


# Seven fitted recesses remain in the cabinet after the set is lifted.
EMERALD_SEATS = [(34,10),(60,8),(86,10),(20,28),(47,27),(74,27),(101,28)]


def emerald_tray():
    a = Master(122, 46)
    a.poly([(7,1),(114,1),(121,37),(118,44),(3,44),(0,38)],"#4a3943","#352c35")
    a.poly([(9,3),(112,3),(118,38),(4,38)],"#59424e","#b89973")
    a.line([(4,40),(118,40)],"#9a7a5e")
    for x,y in EMERALD_SEATS:
        a.oval((x-12,y-6,x+12,y+10),"#332d39","#755860")
        a.arc((x-12,y-6,x+12,y+10),15,158,"#8a6a73")
    return a


def chaos_emeralds():
    emerald_tray().image.save(DEST / "emerald_tray.png")
    a = Master(122, 46)
    tones=[("#243964","#3d66a8","#80a8e4","#c5e0ff"),
           ("#535467","#9895aa","#d4d2db","#faf5ee"),
           ("#6a2b40","#b44251","#e46c6b","#ffb4a1"),
           ("#795527","#cf9438","#f6c766","#ffedb1"),
           ("#29523d","#47834c","#82b966","#c8e69d"),
           ("#285761","#3b8994","#78c4c5","#cbebe1"),
           ("#543162","#84549a","#b881c4","#e4b7eb")]
    for (x,y),(edge,dark,body,shine) in zip(EMERALD_SEATS,tones):
        a.poly([(x-8,y-6),(x+7,y-6),(x+12,y),(x,y+12),(x-12,y)],body,edge)
        a.poly([(x-10,y),(x-4,y+1),(x,y+10)],dark)
        a.poly([(x+5,y),(x+10,y),(x+1,y+10)],dark)
        a.poly([(x-4,y+1),(x+4,y+1),(x,y+9)],body)
        a.line([(x-9,y-1),(x-5,y-4),(x+4,y-4)],shine)
        a.line([(x-9,y),(x+9,y)],dark)
        a.line([(x-4,y),(x+4,y)],shine)
    return a


def golden_cup():
    a = Master(86, 68)
    # The rear elephant foot falls between the two nearer ones.
    a.poly([(37,49),(49,49),(47,58),(43,61),(38,60),(41,57)],GOLD,BRONZE)
    for mirror in (False,True):
        def side(pts):
            return [(85-x if mirror else x,y) for x,y in pts]
        a.poly(side([(20,17),(15,14),(14,9),(11,13),(8,13),(4,15),(1,16),(3,20),(8,20),
                   (8,23),(12,22),(9,27),(6,29),(6,33),(11,37),(14,38),(13,41),
                   (10,40),(11,43),(15,44),(19,40),(17,36),(12,32),(13,29),(19,24)]),AMBER,BRONZE)
        a.line(side([(3,17),(8,15),(11,16),(14,14)]),LIGHT)
        a.line(side([(10,31),(11,28),(16,22)]),GOLD,2)
        a.d.point(side([(9,16)])[0],BRONZE)
    a.poly([(16,15),(70,15),(69,33),(65,45),(58,52),(49,55),(35,55),(25,51),
            (19,43),(16,32)],GOLD,BRONZE)
    a.oval((16,5,70,23),AMBER,BRONZE)
    a.oval((19,8,67,19),"#9e693c",BRONZE)
    a.arc((17,6,69,21),183,336,LIGHT,2)
    a.arc((17,12,69,24),5,173,LIGHT)
    a.arc((16,12,70,29),8,172,"#85552e")
    for x,y in [(25,21),(42,24),(61,21),(21,33),(64,33)]:
        a.rose_cut(x,y,2,(BRONZE,"#775a79",RED if x==42 else "#5390a5",PEARL))
    for x,y in [(28,32),(56,32),(29,41),(55,41)]:
        a.arc((x-5,y-4,x+5,y+4),130,405,LIGHT,2)
        a.d.point((x+1,y),BRONZE)
    for dx,dy in [(0,-6),(-6,-2),(6,-2),(-4,5),(4,5)]:
        a.oval((39+dx,33+dy,47+dx,40+dy),AMBER,BRONZE)
        a.d.point((41+dx,35+dy),LIGHT)
    a.oval((39,33,47,41),RUBY,BRONZE);a.oval((40,34,44,37),"#ef8681")
    for x in (26,58):
        a.oval((x-6,47,x+7,57),AMBER,BRONZE)
        a.oval((x-7,48,x-2,54),GOLD,BRONZE)
        a.poly([(x,53),(x+4,53),(x+3,61),(x,64),(x-6,64),(x-7,61),
                (x-5,59),(x-4,61),(x-1,60)],AMBER,BRONZE)
        a.line([(x+1,57),(x+2,57)],GOLD)
        a.oval((x-1,48,x+3,52),PEARL,BRONZE)
        a.d.point((x-2,53),BRONZE)
    return a


def coronation_egg():
    a = Master(85, 78)
    a.poly([(9,40),(8,31),(12,18),(21,8),(32,2),(43,1),(54,5),(62,13),(66,24),
            (64,30),(52,40),(31,48),(17,48)],"#e7af53",BRONZE)
    # Incised crossing bands are clipped to the enamel dome.
    shell = a.image.getchannel("A")
    enamel = Master(85,78)
    for x in range(-42,96,14):
        enamel.line([(x,0),(x+28,45)],"#9a662f",2)
        enamel.line([(x+1,0),(x+29,45)],LIGHT)
        enamel.line([(x+32,0),(x-6,46)],GOLD,2)
    a.image.paste(Image.composite(enamel.image,a.image,enamel.image.getchannel("A")),(0,0),shell)
    a.poly([(10,40),(16,31),(29,24),(48,18),(59,18),(64,21),(62,29),(51,38),
            (30,46),(18,47),(12,45)],"#842f3d",BRONZE)
    a.line([(12,40),(18,32),(30,26),(49,20),(59,20)],LIGHT,2)
    a.poly([(29,10),(33,12),(36,10),(33,7),(36,8),(38,7),(40,10),(43,9),(44,7),(45,10),
            (43,13),(46,12),(49,9),(48,14),(44,16),(42,15),(40,18),(36,16),(34,17),(35,14),(31,15)],"#493c38")
    a.poly([(9,54),(16,46),(35,41),(57,40),(71,44),(78,50),(76,59),(66,69),(52,75),
            (31,75),(18,68),(12,61)],AMBER,BRONZE)
    a.oval((10,41,78,63),GOLD,BRONZE);a.oval((13,43,75,60),"#943d46",BRONZE)
    for x in (18,30,42,54,66):
        a.line([(x,63),(x+9,71),(x+13,66)],GOLD)
        a.oval((x,62,x+3,65),PEARL,BRONZE)
    a.arc((10,41,78,63),0,175,LIGHT,2)
    # Coach, its glazed doors, lanterns and the spoked front wheels.
    a.line([(23,52),(32,47),(53,49),(62,43),(71,43)],BRONZE,4)
    a.line([(22,51),(32,46),(52,48),(61,42),(71,42)],AMBER,2)
    a.poly([(32,32),(35,29),(53,28),(57,32),(54,47),(47,52),(38,50),(34,44)],GOLD,BRONZE)
    a.poly([(35,33),(53,32),(52,40),(36,42)],"#714849",BRONZE)
    a.poly([(37,33),(42,33),(40,38),(37,40)],"#e4cbae")
    a.poly([(47,33),(52,32),(51,38)],"#f3d7ac")
    a.line([(44,32),(44,49)],AMBER,2)
    a.box((38,42,50,48),RUBY,AMBER);a.line([(41,45),(44,46),(47,43)],LIGHT)
    a.oval((33,26,55,32),AMBER,BRONZE);a.oval((40,23,49,29),RUBY,BRONZE)
    a.line([(44,22),(44,26)],LIGHT);a.line([(42,23),(46,23)],AMBER)
    for x in (30,58):
        a.box((x,31,x+3,36),LIGHT,BRONZE)
    for x,y,r in [(28,51,9),(62,54,7)]:
        a.arc((x-r,y-r,x+r,y+r),0,360,BRONZE,3)
        a.arc((x-r+1,y-r+1,x+r-1,y+r-1),0,360,AMBER,2)
        for degree in range(0,360,45):
            ang=math.radians(degree)
            a.line([(x,y),(x+round((r-2)*math.cos(ang)),y+round((r-2)*math.sin(ang)))],AMBER)
        a.oval((x-2,y-2,x+2,y+2),LIGHT,BRONZE)
    return a


def golden_mask():
    a = Master(82, 85)
    dark_blue, blue, turquoise = "#263f59", "#426581", "#719b9f"
    a.oval((3,50,78,83),AMBER,BRONZE)
    for x in range(0,13):
        ang=math.radians(15+12*x)
        p=(40+round(35*math.cos(ang)),61+round(19*math.sin(ang)))
        q=(40+round(28*math.cos(ang)),60+round(16*math.sin(ang)))
        a.line([p,q],(blue,RUBY,GOLD,turquoise)[x%4],3)
    a.arc((4,45,77,82),8,172,BRONZE,2)
    hood=Master(82,85)
    hood.poly([(2,47),(7,33),(11,19),(19,10),(29,4),(39,2),(48,3),(59,8),
               (68,18),(72,32),(79,47),(76,52),(70,56),(67,71),(60,76),
               (47,76),(43,63),(38,63),(35,76),(22,76),(16,72),(12,56),(6,52)],AMBER,BRONZE)
    mask=hood.image.getchannel("A")
    bands=Master(82,85)
    for y in [20,28,36,44,52,60,68]:
        bands.line([(0,y),(21,y),(29,y+2),(50,y+2),(59,y),(81,y)],blue,3)
        bands.line([(0,y+2),(19,y+2),(27,y+4),(52,y+4),(62,y+2),(81,y+2)],dark_blue)
    for x in (13,23,34,46,57,67):
        bands.line([(x,-1),(40+(x-40)//2,22)],blue,3)
    hood.image.paste(Image.composite(bands.image,hood.image,bands.image.getchannel("A")),(0,0),mask)
    a.image.alpha_composite(hood.image)
    a.line([(2,47),(7,32),(12,19),(20,10),(30,4),(39,2),(48,3),(59,8),
            (68,18),(72,32),(79,47),(76,52),(70,56),(67,71),(60,76),(48,76)],BRONZE)
    for x in (23,57):
        a.oval((x-4,32,x+3,44),GOLD,BRONZE)
        a.arc((x-3,34,x+2,42),135,363,LIGHT)
    a.poly([(22,28),(25,22),(34,20),(46,20),(54,22),(59,28),(56,42),
            (50,49),(45,54),(40,55),(34,53),(27,46),(24,39)],"#e5ad5f",BRONZE)
    a.poly([(24,32),(27,27),(34,25),(36,29),(32,32),(28,32),(29,40),(26,38)],"#f4cb7b")
    a.poly([(53,27),(57,30),(54,41),(50,47),(48,46),(51,42)],"#c18a48")
    for x in (0,18):
        a.line([(24+x,30),(28+x,27),(33+x,27),(36+x,29)],dark_blue,2)
        a.poly([(24+x,33),(28+x,31),(33+x,31),(36+x,34),(32+x,35),(28+x,35)],PEARL,dark_blue)
        a.oval((29+x,31,32+x,35),dark_blue)
    a.line([(39,32),(38,39),(37,41),(40,42),(43,41)],GOLD)
    a.line([(40,34),(40,39)],LIGHT)
    a.line([(35,46),(39,45),(41,45),(45,46),(40,47),(36,46)],"#965e37")
    a.line([(37,48),(42,48)],LIGHT)
    a.poly([(36,53),(44,53),(44,70),(42,75),(38,75),(36,72)],blue,BRONZE)
    for y in range(55,71,4):a.line([(37,y),(40,y+2),(43,y-1)],AMBER)
    a.oval((37,72,43,76),AMBER,BRONZE)
    a.poly([(35,21),(34,16),(32,12),(33,9),(36,8),(38,10),(36,12),(36,16),(39,19),
            (40,10),(39,7),(42,5),(45,7),(44,10),(42,12),(42,19),(45,14),(49,13),
            (51,15),(47,16),(44,22)],AMBER,BRONZE)
    a.d.point((42,7),RUBY)
    return a


def hope_diamond():
    a = Master(80, 74)
    for sign in (-1,1):
        for step,(dx,y) in enumerate([(33,2),(30,7),(26,12),(22,16),(17,19),(12,21),(6,23)]):
            x=39+sign*dx
            a.line([(x,y),(x-sign*5,y+4)],STEEL,2)
            a.rose_cut(x,y,3)
    a.rose_cut(39,25,4)
    a.link(36,28,6,8)
    a.poly([(25,36),(33,33),(47,33),(55,36),(60,42),(63,50),(62,60),(57,67),
            (49,71),(32,71),(24,68),(18,61),(16,50),(18,42)],STEEL,IRON)
    for n in range(16):
        ang = math.radians(-90 + n*22.5)
        x=39+round(21*math.cos(ang));y=52+round(17*math.sin(ang))
        if n%2:
            a.poly([(x-4,y-2),(x-2,y-4),(x+2,y-4),(x+4,y-1),(x+3,y+3),
                    (x,y+4),(x-4,y+2)],SILVER,IRON)
            a.poly([(x-2,y-2),(x+1,y-3),(x+2,y-1),(x-1,y+1)],PEARL)
            a.d.point((x+1,y+2),STEEL)
        else:
            a.rose_cut(x,y,4)
    a.poly([(25,42),(29,39),(48,39),(53,42),(55,47),(55,57),(52,62),(49,64),
            (29,64),(24,61),(23,57),(23,47)],"#52627c","#293448")
    a.poly([(26,46),(30,41),(37,41),(34,46)],"#99a5bb")
    a.poly([(26,47),(32,48),(30,55),(25,58)],"#657792")
    a.poly([(33,47),(37,42),(46,42),(50,46),(46,54),(34,54)],"#66758f")
    a.poly([(47,54),(51,47),(53,44),(54,54),(51,59)],"#8695aa")
    a.poly([(31,57),(36,54),(46,55),(48,61),(32,61)],"#3d4e6a")
    a.poly([(24,58),(30,54),(30,61),(28,61)],"#929cae")
    a.line([(31,41),(39,41)],"#afbbca")
    for pts in [[(24,43),(27,45)],[(51,41),(50,44)],[(24,60),(28,58)],[(52,61),(50,58)]]:
        a.line(pts,SILVER,2)
    return a


if __name__ == "__main__":
    for draw in (ocean_heart, millennium_puzzle, arkenstone, five_gem_crown,
                 chaos_emeralds, golden_cup, coronation_egg, golden_mask, hope_diamond):
        draw().image.save(DEST / (draw.__name__ + ".png"))
