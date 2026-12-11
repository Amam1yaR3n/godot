"""Gull Burger's Citrus Road frontage and its restaurant entrance, drawn at map scale."""
from math import cos, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'art_tools'))
from commercial_pixel import Building, Facade, ORIGIN
from surface_wear import burger_wall, worn_step
from urban_pixel import lettering

WALL = (-102, -55, 102, 48)
RED, RED_EDGE, CREAM = '#b96553', '#834b41', '#eddbc0'
GOLD, METAL, GLASS = '#e9bb67', '#646e67', '#758b88'


def awning(b, left, right, z):
    for i,x in enumerate(range(left,right,6)):
        end=min(x+6,right)
        tone=(RED,CREAM)[i%2]
        b.face([(x,48,z),(end,48,z),(end,60,z-4),(x,60,z-4)],tone)
        b.face([(x,60,z-4),(end,60,z-4),(end,60,z-8),(x,60,z-8)],tone)
    b.line([(left,60,z-8),(right,60,z-8)],RED_EDGE)
    for x in (left,right):
        b.line([(x,48,z),(x,60,z-4),(x,60,z-8)],RED_EDGE)


def seating(f, left, right):
    f.rect(left,11,right,51,'#bca485','#736a5d')
    f.rect(left+2,14,right-2,48,GLASS,'#4c625e')
    f.line(left+5,37,left+12,45,'#a9b9a8',2)
    mid=(left+right)//2
    f.line(mid,49,mid,41,'#565a51')
    f.poly([(mid-4,36),(mid-3,40),(mid+2,42),(mid+5,36)],RED,RED_EDGE)
    f.line(mid-4,35,mid+5,35,GOLD)
    f.rect(left+3,24,right-3,27,'#c59a6f','#8f7156')
    for x in range(left+9,right-3,14):
        f.line(x,14,x,19,METAL,2)
        f.rect(x-4,19,x+4,22,'#bf7964',RED_EDGE)
    f.rect(mid+5,28,mid+7,32,RED)
    f.rect(mid+9,28,mid+11,31,GOLD)


def enamel_sign(b, f):
    cx,cy=b.project(0,49,83)
    outline=[(-56,10),(-56,-4),(-47,-4),(-43,-11),(43,-11),(47,-4),(56,-4),(56,10)]
    b.pen.polygon([(cx+x,cy+y) for x,y in outline],RED,RED_EDGE)
    b.pen.polygon([(cx+round(x*.94),cy+round(y*.75)) for x,y in outline],GOLD,'#a5744d')
    lettering(f,60,87,'GULL BURGER','#794532',scale=2)
    for x in (-11,8):
        b.pen.rectangle((cx+x,cy-16,cx+x+2,cy-11),'#cf9958','#8c704e')
    bird=[(-22,-36),(-14,-33),(-4,-25),(1,-23),(8,-28),(15,-29),(20,-26),
          (12,-26),(6,-20),(11,-20),(14,-17),(8,-18),(1,-14),(-9,-15),
          (-18,-14),(-13,-18),(-9,-20),(-16,-25)]
    b.pen.polygon([(cx+x,cy+y) for x,y in bird], '#e9bb67','#936a43')
    b.pen.line([(cx-19,cy-34),(cx-12,cy-30),(cx-5,cy-24)],'#f7d992',2)



def draw_front():
    b=Building('Front')
    b.ground((-110,-62,116,79))
    worn_step(b.layers[-1][1], ORIGIN, 26, 33)
    b.shadow(WALL)
    b.layer('Restaurant',WALL,solid=True)
    b.box(WALL,0,65,'#dcc6a4',CREAM,'#796757')
    f=Facade(b,WALL)
    for z in range(7,59,9):
        f.line(1,z,203,z,'#d6c1a2')
        for x in range(5+(z%2)*12,200,29):
            f.line(x,z,x,z+7,'#dec8aa')
    for x in range(2,202,10):
        f.rect(x,14,x+4,18,RED)
        f.rect(x+5,10,x+9,14,RED)
    seating(f,46,105)
    seating(f,153,198)
    f.rect(7,16,40,44,METAL,'#645f56')
    f.rect(10,18,37,40,'#675f54')
    f.rect(12,20,19,29,'#899185','#555d58')
    f.rect(25,20,34,26,'#cbab7c')
    f.rect(6,14,42,18,'#c8976b','#8e684d')
    f.rect(113,0,147,53,'#aaa79a',METAL)
    f.rect(115,2,145,51,'#4e5852','#424c48')
    f.window(115,125,2,49,1,GLASS)
    f.rect(127,10,144,14,'#8c7e68')
    f.line(113,1,147,1,'#f1dfbc')
    for x in (108,150):
        f.rect(x-1,38,x+1,47,METAL)
        f.rect(x-2,35,x+2,39,'#f8d694','#8a7255')
    b.face([(-107,-58,83),(107,-58,83),(107,51,62),(-107,51,62)],RED,RED_EDGE)
    for x in range(-99,105,17):
        b.line([(x,-55,83),(x,49,62)],'#995749')
        b.line([(x+1,-55,83),(x+1,49,62)],'#ce8470')
    b.box((-106,48,106,51),56,62,'#ce8873',RED,RED_EDGE)
    b.unit((-82,-43,-55,-27),83)
    b.box((69,-38,77,-30),82,92,'#ded0b7','#aa9c8b',METAL)
    awning(b,-97,-61,45)
    awning(b,7,49,58)
    enamel_sign(b,f)
    burger_wall(b.layers[-1][1], ORIGIN)
    b.layer('Menu', (87,56,105,71),solid=True)
    mx,my=b.project(96,69)
    b.pen.polygon([(mx-9,my-25),(mx+8,my-25),(mx+11,my),(mx+6,my),
                   (mx+5,my-4),(mx-5,my-4),(mx-7,my),(mx-11,my)], RED,RED_EDGE)
    b.pen.rectangle((mx-7,my-23,mx+6,my-7),'#565d50')
    b.pen.pieslice((mx-5,my-21,mx+4,my-13),180,360,GOLD)
    b.pen.line((mx-5,my-15,mx+4,my-15),'#829667',2)
    b.pen.line((mx-4,my-13,mx+4,my-13),'#dca670',2)
    b.pen.line((mx-4,my-9,mx+2,my-9),CREAM)
    b.instance('Entrance','res://buildings/gull_burger/entrance/BurgerDoor.tscn',34,50)
    b.save(HERE,'GullBurger','')


def door():
    atlas=Image.new('RGBA',(24*7,45))
    for i in range(7):
        im=Image.new('RGBA',(24,45))
        pen=ImageDraw.Draw(im)
        angle=radians(77*i/6)
        def pt(x,y):
            return 1+round(x*cos(angle)),4+y-round(.38*x*sin(angle))
        def panel(l,t,r,b,color,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],color,edge)
        panel(0,0,19,38,'#a8a396',METAL)
        panel(2,2,17,34,GLASS,'#526561')
        pen.line([pt(4,12),pt(11,5)],'#b2c1b0',2)
        panel(2,23,17,25,'#c7b9a4','#8e8a7e')
        panel(14,17,16,29,GOLD,'#9d754b')
        atlas.paste(im,(24*i,0))
    atlas.save(HERE/'entrance/glass_pull.png')


if __name__=='__main__':
    draw_front()
    door()
