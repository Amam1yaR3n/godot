"""Native counter, hand and reload pixels based on characters/items/art/revolver_concept.png."""
from math import cos, sin, tau
from pathlib import Path
from PIL import Image, ImageDraw

from counter_art import export as export_counter

OUT = Path(__file__).resolve().parent
ITEMS = OUT.parents[3] / "characters/items"
EDGE, DEEP, BLUE, COOL = "#554e51", "#545762", "#8997a4", "#657380"
SILVER, SHINE, SOFT = "#aaa39f", "#e9ded0", "#c0cbd0"
WOOD, GRAIN, LIT = "#a56c50", "#835b4c", "#cb946e"
AMBER, BRASS = "#ba925a", "#d8b984"
BARREL, CYLINDER, SIGHT, TRIGGER, GRIP, LOADER = range(6)
COUNTS = (3,3,2,2,3,2)
FIRST = (0,3,6,8,10,13)
ORDER = (GRIP, TRIGGER, BARREL, CYLINDER, SIGHT)


def blank(size):
    return Image.new("RGBA", size)


def shape(d, points, color):
    d.polygon(points, fill=color, outline=EDGE)


def hand_layers():
    # Partition factory pixels into replaceable silhouettes, retaining the shared frame.
    src=Image.open(ITEMS/"revolver.png").convert("RGBA")
    base=blank((40,28))
    factory=[blank(base.size) for _ in ORDER]
    for y in range(src.height):
        for x in range(src.width):
            c=src.getpixel((x,y))
            if not c[3]: continue
            layer=base
            if x>=16 and y<=5: layer=factory[BARREL]
            elif 7<=x<=15 and y<=8: layer=factory[CYLINDER]
            elif x<=7 and y>=7: layer=factory[GRIP]
            elif 9<=x<=11 and 9<=y<=10: layer=factory[TRIGGER]
            layer.putpixel((5+x,6+y),c)
    variants=[[im] for im in factory]
    for slot in range(5):
        for v in range(1,COUNTS[slot]+1):
            im=blank(base.size); d=ImageDraw.Draw(im)
            if slot == BARREL:
                end=[0,24,36,30][v]
                h=14 if v==3 else 11
                shape(d,[(20,8),(end-4,8),(end-3,6),(end-1,6),(end,8),(end,h),(20,h)],SILVER)
                d.line((21,9,end-1,9),fill=SHINE)
                if v==2: d.line((20,7,end-4,7),fill=SOFT)
                if v==3: d.line((21,12,end-1,12),fill=COOL)
            elif slot == CYLINDER:
                x1,y1,x2,y2=[(),(12,6,22,15),(13,7,20,14),(12,6,20,14)][v]
                d.rounded_rectangle((x1,y1,x2,y2),radius=2,fill=BLUE,outline=EDGE)
                d.line((x1+2,y1+1,x2-2,y1+1),fill=SOFT)
                d.line((x1+2,y1+4,x2-1,y1+4),fill=DEEP)
                if v==3: d.line((x1+2,y1+6,x2-1,y1+6),fill=COOL)
            elif slot == SIGHT:
                if v==1:
                    d.rectangle((12,4,16,6),fill=EDGE)
                    for x in (12,15): d.point((x,4),fill=SHINE)
                else:
                    shape(d,[(12,6),(12,3),(14,1),(18,1),(20,3),(20,6)],COOL)
                    d.line((14,3,17,3),fill=AMBER);d.point((15,2),fill=BRASS)
            elif slot == TRIGGER:
                d.line([(15,14),(14,16),(16,17)],fill=EDGE,width=2 if v==2 else 1)
                d.point((15,15),fill=SOFT if v==2 else SHINE)
            elif slot == GRIP:
                end=19 if v==3 else 22
                shape(d,[(10,13),(13,14),(12,16),(10,end-1),(8,end),(5,end if v==1 else end-1),(5,19),(7,15)], [None,GRAIN,DEEP,WOOD][v])
                d.line((9,14,6,end-2),fill=COOL if v==2 else LIT)
                if v==2: d.line((7,18,10,18),fill=BLUE)
                else: d.point((8,end-2),fill=SILVER)
            variants[slot].append(im)
    return base,variants


def reload_art():
    # Each face shows precisely its chamber count and current seated rounds.
    faces=blank((8*19,3*19))
    for row,n in enumerate((5,6,7)):
        for rounds in range(n+1):
            im=blank((19,19));d=ImageDraw.Draw(im)
            d.ellipse((1,1,17,17),fill=COOL,outline=EDGE)
            d.ellipse((2,1,16,15),fill=BLUE,outline=EDGE)
            for i in range(n):
                a=tau*i/n-tau/4
                x=9+round(5.4*cos(a));y=8+round(5.2*sin(a))
                d.ellipse((x-1,y-1,x+2,y+2),fill=BRASS if i<rounds else DEEP,outline=EDGE)
                if i<rounds: d.point((x,y),fill=SHINE)
            d.point((9,8),fill=SILVER)
            faces.paste(im,(rounds*19,row*19))
    faces.save(OUT/"faces.png")
    tools=blank((8*24,2*16))
    for row in range(2):
        for n in range(8):
            im=blank((24,16));d=ImageDraw.Draw(im)
            if row==0:
                d.ellipse((3,3,19,14),fill=COOL,outline=EDGE)
                for i in range(n):
                    a=tau*i/max(n,1)
                    x=11+round(6*cos(a)); y=7+round(4*sin(a))
                    d.ellipse((x-1,y-2,x+1,y+1),fill=BRASS,outline=EDGE)
                d.rectangle((9,6,12,8),fill=SILVER,outline=EDGE)
            else:
                for i in range(n):
                    x=1+3*i
                    d.rectangle((x,4,x+2,10),fill=BRASS,outline=EDGE)
                    d.line((x+1,5,x+1,9),fill=BRASS)
                d.rectangle((0,10,22,12),fill=COOL,outline=EDGE)
            tools.paste(im,(24*n,16*row))
    tools.save(OUT/"loaders.png")


def main():
    export_counter()
    base,layers=hand_layers()
    sheet=blank((40, 28*22))
    sheet.paste(base, (0,0))
    for slot in ORDER:
        sheet.paste(layers[slot][0], (0,(16+slot)*28))
        for v in range(1,COUNTS[slot]+1):
            sheet.paste(layers[slot][v], (0,(FIRST[slot]+v)*28))
    sheet.save(OUT/"held.png")
    reload_art()


if __name__ == "__main__":
    main()
