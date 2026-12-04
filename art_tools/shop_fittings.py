"""Native-pixel fittings seen through the street windows of banks and jewellers."""
from math import cos, pi, sin

WOOD = "#866853"
BRASS = "#c29b62"
GILT = "#f1d59a"
INK = "#51483f"
WINE = "#754c52"
IVORY = "#e6d8bc"


def showcase(f, left, right, low, high, items, *, glass="#637779", trim=WOOD, velvet=WINE):
    f.rect(left,low,right,high,trim,INK)
    f.rect(left+2,low+2,right-2,high-2,glass,"#4c5554")
    f.rect(left+4,low+5,right-4,low+12,velvet,"#614e4a")
    f.line(left+3,low+3,right-3,low+3,"#c6ad88")
    for index, item in enumerate(items):
        x = left + round((index+.5)*(right-left)/len(items))
        specimen(f,x,low+14,item,velvet)
    f.line(left+4,high-11,left+10,high-3,"#9baea6")
    f.line(right-9,high-6,right-6,high-2,"#91a29a")


def specimen(f, x, height, kind, velvet):
    px, y = f.point(x,height)
    p = f.pen
    def box(l,t,r,b,color,edge=None):
        p.rectangle((px+l,y+t,px+r,y+b),color,edge)
    def oval(l,t,r,b,color,edge=None):
        p.ellipse((px+l,y+t,px+r,y+b),color,edge)
    def line(points,color,width=1):
        p.line([(px+i,y+j) for i,j in points], color,width)
    box(-7,0,7,2,velvet,INK)
    if kind in ("watch","pocket","clock"):
        if kind=="pocket":
            line([(-5,-18),(-3,-13),(0,-11),(3,-16)],BRASS)
        elif kind=="watch":
            box(-2,-16,2,0,"#aa805f",INK)
        else:
            box(-7,-13,7,-1,WOOD,INK)
            box(-8,-15,8,-13,BRASS,INK)
            box(-8,-2,8,0,BRASS,INK)
        oval(-5,-12,5,-2,BRASS,INK)
        oval(-3,-10,3,-4,IVORY)
        line([(-2,-8),(0,-6),(2,-9)],INK)
    elif kind in ("chain","pearl"):
        p.polygon([(px-7,y-2),(px-5,y-6),(px-7,y-14),(px-4,y-17),
                   (px+4,y-17),(px+7,y-14),(px+5,y-6),(px+7,y-2)],velvet,INK)
        for i in range(9):
            a=pi*i/8
            dx=round(6*cos(a)); dy=round(8*sin(a))
            color = IVORY if kind=="pearl" else BRASS
            box(dx,-13+dy,dx+1,-12+dy,color)
        box(-1,-6,1,-3,GILT)
    elif kind=="brooch":
        for dx,dy in ((0,-4),(-4,0),(4,0),(0,4)):
            oval(dx-2,-7+dy-2,dx+2,-7+dy+2,BRASS,INK)
        p.polygon([(px,y-12),(px+4,y-7),(px,y-3),(px-4,y-7)],"#77ac90",INK)
        box(-1,-9,0,-8,"#c5d9b3")
    elif kind=="bangles":
        for dx in (-4,1):
            p.arc((px+dx-4,y-10,px+dx+4,y),0,360,BRASS,2)
            line([(dx-3,-8),(dx-1,-9)],GILT)
    elif kind=="rings":
        for dx in (-4,3):
            oval(dx-2,-7,dx+2,-3,BRASS)
            box(dx,-5,dx,-5,velvet)
            box(dx-1,-8,dx,-7,IVORY)
    else:
        raise ValueError(kind)


def till(f,x,h):
    f.rect(x-9,h,x+9,h+6,"#ac977e",INK)
    f.rect(x-7,h+6,x+7,h+10,"#718780",INK)
    f.rect(x-3,h+10,x+6,h+19,"#536566",INK)
    f.rect(x-1,h+12,x+4,h+16,"#a9beb0")
    f.line(x-5,h+7,x+3,h+7,IVORY)


def vault(f,x,h):
    f.rect(x-10,h,x+10,h+30,"#687a79","#43504e")
    f.rect(x-8,h+3,x+8,h+27,"#83928b","#56645f")
    f.line(x+5,h+9,x+5,h+20,"#c3c4ae",2)
    px,y=f.point(x-2,h+16)
    f.pen.ellipse((px-3,y-3,px+3,y+3),"#526462","#a8afa0")
    f.pen.point((px,y-2),IVORY)


def clerestory(b, rect, base, height, glass="#819d99"):
    from commercial_pixel import Facade
    l,t,r,front=rect
    b.box(rect,base,base+height,"#abb3a2","#9b9b88")
    f=Facade(b,rect)
    for x in range(3,r-l-5,15):
        f.rect(x,base+2,min(x+12,r-l-2),base+height-2,glass,"#5d706c")
    b.box((l-2,t-2,r+2,front+2),base+height,base+height+3,"#c3c6b1","#83938a")


def street_entry(b,f,x,scene,wood,metal,glass):
    """A recessed 21-pixel opening with merchandise visible behind its leaf."""
    f.rect(x-14,0,x+14,53,metal,INK)
    f.rect(x-11,1,x+11,49,"#4e5954",INK)
    f.rect(x-10,6,x+9,32,glass)
    f.rect(x-8,7,x+8,14,wood,INK)
    f.line(x-7,14,x+7,14,metal)
    f.line(x-12,1,x+12,1,IVORY)
    b.instance("Entrance",scene,x + f.x - b.project(0,0)[0],2)


def glazed_leaf(s,wood,metal,glass):
    s.panel(0,0,20,36,wood,INK)
    s.panel(2,2,18,24,metal,INK)
    s.panel(3,3,17,23,glass,"#56675f")
    s.line([(4,13),(12,4)],"#bac4ad",2)
    s.panel(3,27,17,33,wood,INK)
    s.line([(16,20),(16,26)],metal,2)
