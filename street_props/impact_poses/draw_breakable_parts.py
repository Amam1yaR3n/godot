"""Separable native pixel layers for anchored street fixtures and branching plants.

Each column is an authored view. Each row is either the base, a numbered
breakable piece, or its detachable contents (a parked bicycle, for example).
"""
from pathlib import Path

from PIL import Image, ImageDraw
from draw_models import HERE, PROPS, source, Model, HEADINGS, render
from draw_parking import bike_rack
from draw_fittings import layers

ROOT = PROPS.parent
racks = source("hoop_racks","draw_racks.py")
fence = source("garden_fence","draw_fence.py")
rail = source("pedestrian_rail","draw_rail.py")

SEATS = {"StreetBench":2,"BackedBenchEast":2,"BackedBenchWest":2,"ShortBench":2,
         "PicnicTable":2,"PerforatedBench":2,"TreeArcBench":3}
PLANTS = ["Kumquat","Frangipani","Hibiscus","SawPalmetto","BroadSaltScrub","CompactSaltScrub",
          "CreepingSaltScrub","HalfDrySaltScrub","JoinedSaltScrub","WindsweptShrub"]
COUNTS = {**SEATS, **dict.fromkeys(PLANTS,2), "GardenGate":1,"CrossBraceRail":2,
          "WindbreakStraight":1,"WindbreakCorner":2,"WindbreakEnd":1,"DoubleSwing":2,
          "YardSlide":2,"DockWithBike":1,"EmptyCycleDock":1,"YardHammock":1,
          "BikeRack":3,"TripleHoopRack":3,"SingleOccupiedHoopRack":3,"DoubleOccupiedHoopRack":3,
          "PedestrianRail":4}


def clear(size):
    return Image.new("RGBA",size)


def part_layers(name, im, view, origin):
    w,h=im.size
    base=im.copy()
    count=COUNTS[name]
    parts=[clear(im.size) for _ in range(count)]
    cargo=[clear(im.size) for _ in range(count)]
    bounds=im.getbbox()
    left,top,right,bottom=bounds
    ox,oy=origin

    def move(pixel, i):
        parts[i].putpixel(pixel,im.getpixel(pixel))
        base.putpixel(pixel,(0,0,0,0))

    if name=="PedestrianRail":
        base=clear(im.size)
        ports=rail.PORTS[view]
        rail.draw_post(ImageDraw.Draw(base),ports)
        # Shift from the 24px row-slice canvas into a canvas spanning all depths.
        shifted=clear(im.size)
        shifted.alpha_composite(base,(0,8))
        base=shifted
        for i,direction in enumerate("WENS"):
            if direction not in ports: continue
            pen=ImageDraw.Draw(parts[i])
            for z,col in [(15,rail.LIGHT),(8,rail.PAINT)]:
                a,b=(2,16) if direction=="W" else (16,29)
                if direction in "WE":
                    pen.line((a,oy-z,b,oy-z),fill=rail.EDGE,width=3 if z==15 else 2)
                    pen.line((a,oy-z,b,oy-z),fill=col)
                else:
                    y=oy+(-8 if direction=="N" else 7)
                    pen.line((18,oy-z,18,y-z),fill=rail.EDGE,width=3)
                    pen.line((18,oy-z,18,y-z),fill=col)
    elif name in ("SingleOccupiedHoopRack","DoubleOccupiedHoopRack","TripleHoopRack"):
        base=clear(im.size);pen=ImageDraw.Draw(base)
        for x in (16,38):
            pen.rectangle((x-3,17,x+3,44),fill="#959c8e",outline=racks.EDGE)
            pen.line((x-2,18,x-2,43),fill="#c8c7b4")
        for i,y in enumerate((1,12,23)):
            racks.hoop(ImageDraw.Draw(parts[i]),16,y)
            if i==0 and name.startswith("Double"):
                racks.bicycle(ImageDraw.Draw(cargo[i]),3,y-4,"#60918a","#adbc9d")
            if i==2 and not name.startswith("Triple"):
                racks.bicycle(ImageDraw.Draw(cargo[i]),7,y-3,"#ae7060","#d89a7a")
    elif name=="BikeRack":
        model=bike_rack()
        # The original builder emits two runners, then three complete matching arches.
        models=[Model() for _ in range(4)]
        per=(len(model.faces)-12)//3
        for i,(face,material) in enumerate(model.faces):
            models[0 if i<12 else 1+min(2,(i-12)//per)].face(face,material)
        base,*parts=[render(m,HEADINGS[view],im.size,origin)[0] for m in models]
    elif name=="GardenGate":
        base=clear(im.size)
        for x in (0,48): fence.wood_post(ImageDraw.Draw(base),x,30)
        parts[0]=im.copy()
        parts[0].paste((0,0,0,0),(0,0),base)
    else:
        for y in range(top,bottom):
            for x in range(left,right):
                rgb=im.getpixel((x,y))
                if not rgb[3]: continue
                u=(x-left)/(right-left); v=(y-top)/(bottom-top)
                if name in PLANTS:
                    # Leave the stump and a jagged fork. Natural clumps part along
                    # an oblique break, with separate roots for the joined scrub.
                    if y>=oy-2 and abs(x-ox)<=4: continue
                    if name in ("Frangipani","Kumquat") and v>.63 and abs(x-ox)<3+(v-.63)*8: continue
                    split=(left+right)/2 + ((y//3)%3-1)*2 + (v-.5)*5
                    move((x,y),int(x>=split))
                elif name in SEATS:
                    if name=="PerforatedBench":
                        if y>20: continue
                    elif name=="StreetBench":
                        if v>.73: continue
                    elif name=="PicnicTable":
                        if not(y<=21 or 30<=y<=36): continue
                    elif rgb[0]<rgb[1]+8: continue  # Painted iron feet and armrests.
                    i=min(count-1,int(max(0,u + (1 if (y//3)%2 else -1)*.018)*count))
                    move((x,y),i)
                elif name=="CrossBraceRail":
                    if min(abs(x-post) for post in (4,37,70))>2 and y<18:
                        move((x,y),int(x>37))
                elif name.startswith("Windbreak"):
                    if name=="WindbreakEnd":
                        if y<bottom-3: move((x,y),0)
                    elif x>=left+5:
                        move((x,y),int(name=="WindbreakCorner" and x>=right-4))
                elif name=="DoubleSwing":
                    for i,(a,b,seat_y) in enumerate(((23,50,43),(60,87,49))):
                        if a<=x<=b and 13<=y<=seat_y+4:
                            if y<seat_y-2:
                                cargo[i].putpixel((x,y),rgb)
                                base.putpixel((x,y),(0,0,0,0))
                            else:
                                move((x,y),i)
                elif name=="YardSlide":
                    if x<29 and y>=28: move((x,y),0)
                    elif x>=38 and y>=15: move((x,y),1)
                elif name=="YardHammock":
                    if rgb[:3] not in ((171,128,91),(212,175,125),(84,70,61)) and y<28:
                        move((x,y),0)
                elif name in ("EmptyCycleDock","DockWithBike"):
                    if name=="DockWithBike" and (x>=12 or y<16):
                        cargo[0].putpixel((x,y),rgb);base.putpixel((x,y),(0,0,0,0))
                    elif y<bottom-4: move((x,y),0)
    return [base,*parts,*cargo]


def bake(name):
    p=next(d for d in (PROPS if name not in PLANTS else ROOT/"vegetation").rglob(name+".tscn"))
    if name=="StreetBench":
        frames=[Image.open(PROPS/"street_props.png").convert("RGBA").crop((0,0,64,32))]
        origin=(32,26)
    elif name=="PedestrianRail":
        frames=[Image.new("RGBA",(32,40),"white")]*10
        origin=(16,29)
    else:
        im,x,y,hf,vf=layers(p)[0]
        w,h=im.width//hf,im.height//vf
        frames=[im.crop((i*w,0,(i+1)*w,h)) for i in range(hf)]
        origin=(-x,-y)
    w,h=frames[0].size
    atlas=clear((w*len(frames),h*(1+2*COUNTS[name])))
    for i,im in enumerate(frames):
        for j,part in enumerate(part_layers(name,im,i,origin)):
            atlas.paste(part,(i*w,j*h))
    atlas.save(HERE/(name+"_parts.png"),optimize=True)


if __name__=="__main__":
    for name in COUNTS: bake(name)
