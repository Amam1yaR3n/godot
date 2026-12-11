"""Native loose tools for the five shop benches. Their fixture studies live in each shop's art/furnishings."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent / "worktops"
INK, JOIN = "#594d46", "#816d57"
BRASS, GOLD, SHINE = "#b99764", "#d3b47b", "#eddaa3"
WOOD, HONEY = "#a98362", "#c49d74"
STEEL, SILVER = "#849590", "#bec8b9"
IVORY, PAPER = "#dfcfb4", "#f2e1c3"
GREEN, JADE = "#66897c", "#97af96"
WINE, ROSE = "#a16a67", "#c39494"


def canvas(w, h):
    im = Image.new("RGBA", (w,h))
    return im, ImageDraw.Draw(im)


def mat(w,h):
    im,d=canvas(w,h)
    d.polygon([(0,h-2),(4,0),(w-6,0),(w-1,h-3),(w-2,h-1),(1,h-1)],GREEN,"#506e61")
    d.line((4,h-3,w-5,h-3),"#839d84")
    return im


def vial(colour):
    im,d=canvas(5,7)
    d.rectangle((1,0,3,2),BRASS,JOIN)
    d.rounded_rectangle((0,2,4,6),1,colour,INK)
    d.line((1,3,1,4),IVORY)
    return im


def mirror(w,h):
    im,d=canvas(w,h)
    cx=w//2
    d.ellipse((2,h-6,w-3,h-1),BRASS,JOIN)
    d.arc((3,h-6,w-4,h-2),180,340,SHINE)
    d.rectangle((cx-1,h-13,cx+1,h-4),GOLD,JOIN)
    d.ellipse((0,0,w-1,h-9),BRASS,INK)
    d.ellipse((2,2,w-3,h-11),"#a8c1b7",JOIN)
    d.arc((2,2,w-3,h-11),190,280,SHINE)
    d.line((4,h-15,w//2+2,4),"#dde0c8",2)
    for x in (0,w-3):
        d.rounded_rectangle((x,(h-9)//2,x+2,(h-9)//2+3),1,GOLD,JOIN)
    return im


def lamp(magnifying):
    w,h=(44,26) if magnifying else (35,34)
    im,d=canvas(w,h)
    pivot=[(6,22),(7,15),(19,3),(31,7)] if magnifying else [(27,30),(26,18),(22,10),(14,4),(9,6)]
    x,y=pivot[0]
    d.ellipse((x-6,y-1,x+6,y+3),BRASS,JOIN)
    d.arc((x-5,y-1,x+5,y+2),185,340,SHINE)
    d.line(pivot,INK,4)
    d.line(pivot,GOLD,2)
    for a,b in pivot[1:-1]:
        d.ellipse((a-2,b-2,a+2,b+2),BRASS,JOIN)
        d.point((a,b),SHINE)
    if magnifying:
        d.ellipse((25,4,43,15),BRASS,INK)
        d.ellipse((27,6,41,13),"#acc7b7",JOIN)
        d.line((30,11,34,7),"#edecd1",2)
        d.point((38,9),PAPER)
    else:
        d.polygon([(0,14),(2,9),(5,6),(12,6),(16,9),(18,14)],GREEN,INK)
        d.line((4,10,7,7),JADE)
        d.ellipse((0,12,18,16),GOLD,JOIN)
        d.line((3,14,14,14),PAPER)
    return im


def clockwork(w,h):
    im,d=canvas(w,h)
    d.ellipse((0,0,w-1,h-1),BRASS,INK)
    d.ellipse((2,1,w-3,h-3),SILVER,JOIN)
    for x,y,r in ((int(w*.35),h//2,2),(int(w*.64),h//2-1,2),(w//2,h//2+2,1)):
        d.ellipse((x-r,y-r,x+r,y+r),GOLD,JOIN)
        d.point((x,y),INK)
    return im


def saucer(w,h):
    im,d=canvas(w,h)
    d.ellipse((0,1,w-1,h-1),STEEL,INK)
    d.ellipse((1,0,w-2,h-3),SILVER,JOIN)
    d.arc((3,1,w-4,h-3),170,340,PAPER)
    return im


def tweezers():
    im,d=canvas(10,9)
    d.line([(0,7),(8,0),(9,1),(4,8)],"#71847d")
    d.line((2,6,7,2),SILVER)
    return im


def press():
    im,d=canvas(20,24)
    d.rounded_rectangle((0,18,19,23),2,STEEL,INK)
    d.line((2,20,17,20),SILVER)
    d.polygon([(2,19),(2,5),(5,2),(14,2),(16,4),(16,10),(13,10),
               (13,6),(7,6),(6,19)],"#708b94",INK)
    d.line([(3,16),(4,6),(6,4),(12,4)],SILVER)
    d.rectangle((13,8,15,14),STEEL,JOIN)
    d.rectangle((9,16,18,19),"#78929a",INK)
    d.line((10,16,17,16),SILVER)
    d.line((10,1,18,1),JOIN,2)
    return im


def tool_cup():
    im,d=canvas(9,8)
    d.polygon([(0,1),(8,1),(7,7),(2,7)],WOOD,JOIN)
    d.ellipse((0,0,8,3),HONEY,JOIN)
    d.line((3,4,3,6),HONEY)
    return im


def screwdriver():
    im,d=canvas(3,12)
    d.line((1,6,1,11),STEEL)
    d.rounded_rectangle((0,0,2,7),1,BRASS,JOIN)
    d.line((1,1,1,5),GOLD)
    return im


def stool():
    im,d=canvas(21,18)
    for x,side in ((4,-2),(15,2)):
        d.line((x,6,x+side,17),JOIN,3)
        d.line((x,7,x+side,15),HONEY)
    d.line((4,12,15,12),JOIN)
    d.ellipse((0,0,20,8),"#647a8a",INK)
    d.arc((2,1,18,6),180,340,"#9fadb1")
    return im


def parcel(w,h,pink):
    im,d=canvas(w,h)
    bow,lit = (ROSE,"#d7b1ac") if pink else ("#ae645a","#d99175")
    c=w//2
    d.rounded_rectangle((1,5,w-2,h-1),1,IVORY,JOIN)
    d.rectangle((0,4,w-1,8),PAPER,JOIN)
    d.line((c,5,c,h-2),bow,2)
    for points in ([(c,5),(c-5,4),(c-6,1),(c-3,0),(c,3)],
                   [(c,4),(c+3,0),(c+5,0),(c+6,3),(c+1,5)]):
        d.polygon(points,bow,JOIN)
    d.point((c-4,2),lit)
    d.point((c+3,2),lit)
    return im


def reel(rose):
    im,d=canvas(19,22)
    c,lit=(ROSE,"#d6aeac") if rose else ("#b77965","#d8a188")
    d.polygon([(7,7),(11,7),(8,13),(7,20),(3,19),(0,21),(2,13)],c,JOIN)
    d.line([(8,9),(5,13),(4,17)],lit)
    d.rounded_rectangle((5,2,17,9),2,c,JOIN)
    d.ellipse((4,0,18,5),GOLD,JOIN)
    d.ellipse((9,1,13,3),JOIN)
    d.arc((5,3,17,9),10,170,lit)
    return im


def seal():
    im,d=canvas(10,15)
    d.ellipse((0,10,9,14),BRASS,JOIN)
    d.line((4,7,5,11),JOIN,3)
    d.ellipse((2,0,7,8),WOOD,INK)
    d.line((3,2,3,5),HONEY)
    d.line((2,12,7,12),GOLD)
    return im


def flowers():
    im,d=canvas(15,19)
    for x,y in ((3,5),(8,2),(12,6)):
        d.line((7,13,x,y),GREEN)
        for a,b in ((-2,0),(1,-2),(2,1),(0,2)):
            d.ellipse((x+a-1,y+b-1,x+a+1,y+b+1),PAPER,"#b1a18b")
        d.point((x,y),GOLD)
    d.ellipse((2,10,12,18),IVORY,JOIN)
    d.arc((3,11,10,17),110,200,PAPER)
    return im


def cloth_roll(cream):
    im,d=canvas(20,8)
    fabric=IVORY if cream else ROSE
    d.rounded_rectangle((0,0,19,7),3,fabric,JOIN)
    d.ellipse((0,0,6,7),fabric,JOIN)
    d.arc((2,2,5,5),50,340,JOIN)
    d.line((7,1,16,1),PAPER if cream else "#d8aaa0")
    return im


def scissors():
    im,d=canvas(17,7)
    d.line((6,3,16,0),STEEL)
    d.line((6,3,16,5),STEEL)
    d.ellipse((0,1,5,4),outline=INK)
    d.ellipse((2,3,7,6),outline=INK)
    d.point((7,3),BRASS)
    return im


def book(colour):
    im,d=canvas(6,15)
    d.polygon([(0,2),(2,0),(5,0),(5,13),(4,14),(0,14)],colour,INK)
    d.line((1,2,4,1),IVORY)
    for y in (5,11): d.line((1,y,3,y),GOLD)
    return im


def tin():
    im,d=canvas(20,12)
    d.rounded_rectangle((0,4,19,11),2,STEEL,INK)
    d.ellipse((0,0,19,8),SILVER,JOIN)
    d.ellipse((3,1,16,6),"#a2ada0",JOIN)
    d.line((7,4,11,2),PAPER)
    d.line((3,9,16,9),SILVER)
    return im


def movement_cabinet():
    im,d=canvas(78,32)
    d.rectangle((2,2,75,31),"#816447",INK)
    d.rectangle((4,4,73,29),"#705540",JOIN)
    d.rounded_rectangle((0,0,77,4),1,WOOD,INK)
    d.line((3,1,74,1),HONEY)
    for i in range(3):
        for j in range(4):
            x,y=6+13*j,12+6*i
            d.rectangle((x,y,x+11,y+5),WOOD,JOIN)
            d.line((x+1,y+1,x+9,y+1),HONEY)
            d.line((x+4,y+3,x+7,y+3),BRASS)
    return im


def parts_cubby():
    im,d=canvas(22,22)
    d.rectangle((0,1,21,21),WOOD,INK)
    d.rectangle((2,4,19,15),"#735f50",JOIN)
    d.line((1,16,20,16),HONEY)
    d.rectangle((2,17,19,20),WOOD,JOIN)
    d.line((8,18,13,18),BRASS)
    d.line((1,1,20,1),HONEY)
    return im


def table_runner():
    im,d=canvas(31,12)
    d.polygon([(2,0),(30,0),(28,10),(26,11),(0,11)],IVORY,JOIN)
    for x in range(2,28,3): d.point((x,10),BRASS)
    d.ellipse((12,2,17,7),GOLD,JOIN)
    return im


def build():
    HERE.mkdir(exist_ok=True)
    sprites = {
        "MovementCabinet": movement_cabinet(), "PartsCubby": parts_cubby(),
        "BlueVial": vial("#76929d"), "WineVial": vial(WINE), "AmberVial": vial(GOLD),
        "WatchMat": mat(47,12), "LensMat": mat(44,9), "Press": press(), "TaskLamp": lamp(False),
        "BenchMagnifier": lamp(True), "Movement": clockwork(20,10), "WatchCase": clockwork(13,8),
        "PartsDish": saucer(10,6), "Tweezers": tweezers(), "ToolCup": tool_cup(),
        "Driver": screwdriver(), "Stool": stool(), "SlimMirror": mirror(19,29),
        "VanityMirror": mirror(31,29), "ValuerMirror": mirror(19,24),
        "BridalBox": parcel(20,15,False), "SilkBox": parcel(19,16,True),
        "RibbonSpool": reel(False), "SilkSpool": reel(True), "WaxSeal": seal(),
        "FlowerVase": flowers(), "IvoryRoll": cloth_roll(True), "BlushRoll": cloth_roll(False),
        "TableRunner": table_runner(), "SilkScissors": scissors(),
        "GreenLedger": book(GREEN), "PlumLedger": book("#997987"), "BrownLedger": book(WOOD),
        "SilverTin": tin(),
    }
    # Top-left coordinates in each fixture's existing native canvas. Back pieces go first.
    layouts = {
        "Taven": ((-52,-74), [
            ("MovementCabinet",9,2), ("WineVial",18,7), ("AmberVial",25,7), ("BlueVial",38,7),
            ("AmberVial",54,7), ("WatchMat",28,34), ("Press",5,21), ("Driver",25,22),
            ("Driver",29,22), ("ToolCup",24,30), ("Movement",41,34), ("Tweezers",62,34), ("TaskLamp",62,10)]),
        "Morrow": ((-44,-57), [
            ("Stool",55,38), ("LensMat",36,21), ("PartsCubby",4,3), ("BlueVial",7,11),
            ("WineVial",13,11), ("AmberVial",19,11), ("BenchMagnifier",26,2), ("WatchCase",49,21),
            ("PartsDish",65,20), ("PartsDish",71,25), ("Tweezers",38,20)]),
        "Orla": ((-44,-55), [
            ("IvoryRoll",12,38), ("BlushRoll",34,38), ("IvoryRoll",55,38), ("TableRunner",32,26),
            ("BridalBox",5,11), ("RibbonSpool",23,16), ("WaxSeal",41,12), ("SlimMirror",55,0), ("FlowerVase",71,10)]),
        "Nacre": ((-41,-56), [
            ("SilkBox",5,13), ("SilkBox",10,6), ("VanityMirror",28,0), ("SilkSpool",54,16),
            ("SilkScissors",29,24)]),
        "Magpie": ((-33,-58), [
            ("GreenLedger",5,7), ("PlumLedger",10,5), ("BrownLedger",15,8),
            ("SilverTin",21,11), ("ValuerMirror",43,0)]),
    }

    atlas=Image.new("RGBA",(250,180))
    regions={}
    x=y=1
    row=0
    for name,im in sprites.items():
        w,h=im.size
        if x+w>=atlas.width:
            x,y,row=1,y+row+2,0
        regions[name]=(x,y,w,h)
        atlas.paste(im,(x,y))
        row=max(row,h)
        x+=w+2
    assert y+row < atlas.height
    atlas.crop((0,0,atlas.width,y+row+1)).save(HERE/"bench_tools.png")
    for shop, (origin, placements) in layouts.items():
        lines=['[gd_scene format=3]', '',
               '[ext_resource type="Texture2D" path="res://buildings/jewelry/worktops/bench_tools.png" id="tools"]',
               '', f'[node name="{shop}Tools" type="Node2D"]', 'texture_filter = 1']
        counts={}
        for name,x,y in placements:
            counts[name]=counts.get(name,0)+1
            label=name if counts[name]==1 else name+str(counts[name])
            ax,ay,w,h=regions[name]
            lines.extend(['', f'[node name="{label}" type="Sprite2D" parent="."]',
                          f'position = Vector2({origin[0]+x}, {origin[1]+y})', 'centered = false',
                          'texture = ExtResource("tools")', 'region_enabled = true',
                          f'region_rect = Rect2({ax}, {ay}, {w}, {h})'])
        (HERE/(shop+"Tools.tscn")).write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    build()
