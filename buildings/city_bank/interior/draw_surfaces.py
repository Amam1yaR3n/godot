"""Native repeating tiles, dado, wall caps and junctions for City Bank."""
from pathlib import Path
from PIL import Image, ImageDraw

from build_room import HALL_ATLAS

HERE = Path(__file__).resolve().parent


def floor(name, base, grout, light, fleck, pitch):
    tile = Image.new("RGB", (64, 64), base)
    d = ImageDraw.Draw(tile)
    for p in range(0, 64, pitch):
        d.line((p, 0, p, 63), grout)
        d.line((0, p, 63, p), grout)
        d.line((p+1, 1, p+1, 63), light)
        d.line((1, p+1, 63, p+1), light)
    # A few short, low-contrast stone inclusions; leave broad areas of flat tone.
    for x,y in [(6,14),(21,9),(46,54),(38,36),(16,50),(55,18)]:
        d.line((x,y,x+2,y),fleck)
    if name == "public":
        for x in (0,32,64):
            for y in (0,32,64):
                d.polygon([(x-2,y),(x,y-2),(x+2,y),(x,y+2)], "#9c9b84")
    tile.save(HERE / f"floor_{name}.png")


def wall(vault):
    name = "strong" if vault else "hall"
    edge, cap, top, stone, joint, base, panel, trim = (
        ("#3c4949","#959b93","#b5b8aa","#8c9390","#7c8580","#45585a","#5a6e6d","#b7ad87")
        if vault else
        ("#574b41","#c4af91","#ead9b7","#dbc9a8","#c7b79c","#695142","#896a4e","#bda078"))
    w, h, depth = 96, 66 if vault else 53, 17 if vault else 9
    im = Image.new("RGB",(w,h),stone)
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,w-1,depth),cap)
    d.line((0,0,w-1,0),edge); d.line((0,2,w-1,2),top)
    d.line((0,depth,w-1,depth),edge); d.line((0,depth+1,w-1,depth+1),joint)
    if vault:
        d.line((0,depth+2,0,h-1),joint)
        d.rectangle((0,h-15,w-1,h-2),base)
        d.line((0,h-15,w-1,h-15),edge)
        d.line((0,h-13,w-1,h-13),panel)
        for x in (5,90):
            d.rectangle((x,h-8,x+1,h-7),edge);d.point((x,h-8),trim)
    else:
        for x,y in ((16,depth+1),(63,depth+1),(40,depth+12),(88,depth+12)):
            d.line((x,y,x,y+10),joint)
        d.line((0,depth+12,w-1,depth+12),joint)
        d.rectangle((0,h-21,w-1,h-1),base)
        d.line((0,h-21,w-1,h-21),edge);d.line((0,h-20,w-1,h-20),trim)
        d.line((0,h-3,w-1,h-3),panel)
    d.line((0,h-1,w-1,h-1),edge)
    if vault:
        im.save(HERE / "wall_strong.png")
    else:
        # An integer number of recessed timber panels fits each straight span.
        # Keep the two moulding widths constant even on the shortest bay.
        atlas = Image.new("RGB", (sum(HALL_ATLAS), h))
        for length, offset in HALL_ATLAS.items():
            strip = Image.new("RGB",(length,h))
            for x in range(0,length,w):
                strip.paste(im,(x,0))
            pen = ImageDraw.Draw(strip)
            pen.rectangle((0,h-18,length-1,h-4),base)
            count = max(1, round(length/48))
            for i in range(count):
                left = i*length//count+3
                right = (i+1)*length//count-4
                if right-left < 5:
                    continue
                pen.rectangle((left,h-17,right,h-5),panel,edge)
                pen.line((left+2,h-15,right-2,h-15),trim)
                pen.line((left+1,h-14,left+1,h-7),trim)
            atlas.paste(strip,(offset,0))
        atlas.save(HERE / "wall_hall.png")
    # Plan-view cap on lengthwise walls. A separate south return shows the wall face.
    width = 18 if vault else 10
    side = Image.new("RGB",(width,32),cap)
    s=ImageDraw.Draw(side)
    s.line((0,0,0,31),edge);s.line((1,0,1,31),top)
    s.line((width-2,0,width-2,31),joint);s.line((width-1,0,width-1,31),edge)
    s.line((2,0,width-3,0),joint)
    side.save(HERE / f"side_{name}.png")
    # Four bits describe the coplanar continuations of each wall cap, clockwise
    # from north. The face of a southbound cap is hidden by the continuing wall.
    atlas = Image.new("RGBA", (width * 4, h * 4))
    for mask in range(1, 16):
        north, east, south, west = (mask & bit for bit in (1, 2, 4, 8))
        patch = Image.new("RGBA", (width, h))
        if not south:
            # A plain stile carries the rail and skirting across the join.
            stripe = im.crop((47, depth, 48, h))
            patch.paste(stripe.resize((width, h-depth), Image.Resampling.NEAREST), (0,depth))
        pen = ImageDraw.Draw(patch)
        pen.rectangle((0,0,width-1,depth-1),cap)
        bottom = depth-1 if south else h-1
        if not west:
            pen.line((0,0,0,bottom),edge)
            pen.line((1,1,1,depth-1),top)
        if not east:
            pen.line((width-1,0,width-1,bottom),edge)
            pen.line((width-2,1,width-2,depth-1),joint)
        if not north:
            pen.line((0,0,width-1,0),edge)
            pen.line((0 if west else 1,2,width-1 if east else width-2,2),top)
        if not south:
            pen.line((0,depth,width-1,depth),edge)
        atlas.paste(patch, ((mask % 4)*width, (mask // 4)*h))
    atlas.save(HERE / f"junction_{name}.png")


if __name__ == "__main__":
    floor("public","#d9cbb3","#c7b8a0","#dfd2bc","#d3c4ac",32)
    floor("staff","#b8b9a5","#aaad99","#c1c1ad","#b3b49f",32)
    floor("vault","#96a3a5","#849396","#a0adae","#909ca0",64)
    wall(False)
    wall(True)
