"""Native replacement pixels and loose fittings, in the original sprite coordinate system.

Three rows per contact zone: changed-pixel mask, exposed structure, detached part.
The runtime can accumulate several independently damaged doors, branches or boards.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from draw_models import HEADINGS, PROPS, dock
from parked_vehicles import trailer_winch

HERE = Path(__file__).resolve().parent
# The market signal's controller owns the two display states. The side arrival
# screen inherits the front screen. They use the same replacement art.
SOURCES = {
    "Hydrant": ("traffic/hydrant",4), "FootRinse": ("beach/rinse",4),
    "DrinkingFountain": ("park_furniture/fountain",1), "MastArmSignal": ("traffic/signal",4),
    "WalkSignal": ("commercial/WalkSignal_Art",1), "StopHandSignal": ("commercial/StopHandSignal_Art",1),
    "StreetPayphone": ("community_life/StreetPayphone",1), "ParkingPayStation": ("commercial/ParkingPayStation_Art",1),
    "CycleHireTerminal": ("commercial/CycleHireTerminal_Art",1), "VehicleCharger": ("commercial/VehicleCharger_Art",1),
    "ArrivalScreenFront": ("commercial/ArrivalScreenFront_Art",1), "ArcadePhotoBooth": ("community_life/ArcadePhotoBooth",1),
    "ViewingScope": ("community_life/ViewingScope",1), "ParcelLockers": ("commercial/ParcelLockers_Art",1),
    "TelecomCabinet": ("neighborhood_utilities/telecom",1), "LeanRail": ("bus_stop_flag/lean_rail",1),
    "SafetyBollard": ("service/bollard",4), "BinEnclosure": ("front_yard/bin_enclosure",1),
    "TrailerWinch": ("working_dock/winch",4), "PelicanPerch": ("working_dock/pile",4),
    "CatchScale": ("community_life/CatchScale",1), "DockDavit": ("community_life/DockDavit",1),
    "ParkTableTennis": ("community_life/ParkTableTennis",1), "BocceLane": ("community_life/BocceLane",1),
    "MangroveSeedling": ("../vegetation/red_mangrove/mangrove_seedling",1),
    "ItalianCypress": ("../vegetation/italian_cypress/sprite",1), "SeaGrape": ("../vegetation/sea_grape/sprite",1),
    "SilkTree": ("../vegetation/silk_tree/sprite",1),
}
PARTS = {"ParcelLockers":5, "BinEnclosure":3, "BocceLane":10, "SeaGrape":2,
         "ItalianCypress":2,"SilkTree":2,"LeanRail":2}


def pose(name, original, part, facing):
    base=original.copy()
    w,h=base.size
    bits=Image.new("RGBA",base.size)
    pen=ImageDraw.Draw(base)

    def take(points):
        mask=Image.new("1",base.size)
        ImageDraw.Draw(mask).polygon(points,fill=1)
        bits.paste(original,(0,0),mask)
        base.paste((0,0,0,0),(0,0),mask)

    def rect(l,t,r,b):
        take([(l,t),(r,t),(r,b),(l,b)])

    def recess(bounds, dark="#4b5854"):
        pen.rectangle(bounds,fill=dark,outline="#4b504a")
        l,t,r,b=bounds
        pen.line((l+1,b-1,r-1,b-1),fill="#81918a")

    def fractured_glass(bounds):
        l,t,r,b=bounds
        pen.rectangle(bounds,fill="#455656",outline="#51605b")
        cx,cy=(l+r)//2,(t+b)//2
        for line in [[(l+1,t+1),(cx-2,cy),(cx,cy),(cx-1,b-1)],
                     [(cx,cy),(cx+2,cy+1),(r-1,t+1)]]:
            pen.line(line,fill="#91a59c")

    if name in ("Hydrant","FootRinse","DrinkingFountain"):
        cut={"Hydrant":22,"FootRinse":30,"DrinkingFountain":14}[name]
        take([(0,0),(w,0),(w,cut),(w//2+2,cut),(w//2,cut+2),(w//2-2,cut),(0,cut)])
        x={"Hydrant":17,"FootRinse":22,"DrinkingFountain":10}[name]
        pen.line((x-2,cut+1,x+2,cut+1),fill="#66675a")
        pen.line((x-1,cut+1,x,cut+1),fill="#aaa68b")
    elif name=="MastArmSignal":
        # Cut only the shaft at the bolted foot. In the receding view the
        # traffic head projects BELOW the foot, so a horizontal crop is wrong.
        mount=Image.new("L",base.size)
        ImageDraw.Draw(mount).polygon([(137,162),(141,161),(148,161),(151,164),(153,174),
                                      (135,175),(135,165)],fill=255)
        bits=original.copy()
        bits.paste((0,0,0,0),(0,0),mount)
        base=Image.new("RGBA",base.size)
        base.paste(original,(0,0),mount)
        for y in range(h):
            for x in range(w):
                r,g,b,a=bits.getpixel((x,y))
                if a and (r>1.48*g or g>1.18*r or (r>167 and g>132 and b<g*.67)):
                    bits.putpixel((x,y),(79,84,70,255))
    elif name in ("WalkSignal","StopHandSignal"):
        rect(5,0,22,19)
        d=ImageDraw.Draw(bits)
        d.rectangle((8,4,20,16), fill="#4d5b56")
        d.line([(9,6),(13,10),(15,9),(19,14)],fill="#889b91")
    elif name=="StreetPayphone":
        take([(6,11),(10,11),(10,22),(9,23),(10,26),(13,26),(15,23),
              (16,23),(14,28),(10,28),(8,26),(8,23),(6,23)])
        pen.rectangle((6,11,10,23),fill="#b7ad93")
        pen.rectangle((7,12,9,14),fill="#6a7165")
    elif name=="ParkingPayStation":
        take([(4,20),(14,20),(14,23),(13,25),(3,25)])
        recess((4,20,14,25))
    elif name=="CycleHireTerminal":
        fractured_glass((3,7,13,12))
        rect(3,25,13,32)
        recess((3,25,13,32))
    elif name=="VehicleCharger":
        # Native artwork cropped at (4,3) in the manufacturer's drawing.
        take([(17,9),(23,11),(26,17),(26,36),(23,40),(17,40),
              (10,33),(9,29),(10,25),(15,25),(16,31),(14,34),(19,37),
              (22,36),(23,32),(23,19),(20,13),(17,12)])
        recess((9,25,14,33))
        fractured_glass((4,14,15,20))
    elif name=="ArrivalScreenFront":
        fractured_glass((2,7,36,18))
        take([(31,17),(35,15),(35,18),(32,19)])
    elif name=="ArcadePhotoBooth":
        rect(6,31,14,45)
        recess((6,32,14,36))
        pen.rectangle((6,37,14,45),fill="#d8cdb2")
        fractured_glass((7,21,13,25))
    elif name=="ViewingScope":
        take([(2,8),(23,1),(29,2),(31,7),(29,12),(12,17),(5,17),(2,14)])
        pen.line([(8,15),(11,20),(17,21),(21,17),(21,12)],fill="#8d7856",width=2)
    elif name=="ParcelLockers":
        # Bumper-height doors of four separate stacks, with a reader between them.
        boxes=[(4,25,17,34),(19,23,28,34),(30,9,41,35),(43,26,54,34),(56,27,65,34)]
        box=boxes[part]
        if part==2:
            fractured_glass((32,12,39,18))
        else:
            rect(*box)
            recess(box)
    elif name=="TelecomCabinet":
        rect(2,6,14,24)
        recess((2,6,14,24))
        for y in [9,12,15]:
            pen.line((4,y,11,y),fill="#869289")
    elif name=="LeanRail":
        # Bend one anchored leg down. The rail remains fastened to the other.
        for y in range(1,20):
            for x in range(w):
                if original.getpixel((x,y))[3]:
                    pen.point((x,y),fill=(0,0,0,0))
        for y in range(1,20):
            for x in range(w):
                color=original.getpixel((x,y))
                if not color[3]: continue
                u=x/(w-1) if part else 1-x/(w-1)
                bend=round(7*u*min(1,(20-y)/12))
                dx=round((1 if part else -1)*u*min(1,(20-y)/12))
                pen.point((x+dx,y+bend),fill=color)
    elif name=="SafetyBollard":
        rect(0,0,w-1,18)
        pen.line((10,19,15,19),fill="#b79459")
    elif name=="BinEnclosure":
        if part<2:
            x=1 if part==0 else 31
            rect(x,14,x+4,41)
        else:
            # Subtract the enclosed bin from the slatted back panel.
            bin_im=Image.open(PROPS/"residential/bin.png").convert("RGBA")
            bin_im=bin_im.crop((0,0,bin_im.width//4,bin_im.height))
            rect(3,1,34,31)
            bits.paste((0,0,0,0),(0,0),bin_im.getchannel("A"))
            base.alpha_composite(bin_im)
            for x in (1,31):
                base.paste(original.crop((x,14,x+5,42)),(x,14))
                bits.paste((0,0,0,0),(x,14,x+5,42))
    elif name=="TrailerWinch":
        from draw_traffic import Model
        frame=trailer_winch(with_crank=False)
        full=trailer_winch()
        crank=Model()
        crank.faces=full.faces[len(frame.faces):]
        base=dock.render(frame,HEADINGS[facing],original.size,(17,30),ink=dock.INK,materials=dock.INKS)[0]
        bits=dock.render(crank,HEADINGS[facing],original.size,(17,30),ink=dock.INK,materials=dock.INKS)[0]
    elif name=="PelicanPerch":
        take([(5,0),(22,0),(22,10),(18,12),(17,10),(15,12),(13,10),(11,11),(8,9),(5,10)])
        pen.line([(8,11),(11,12),(13,11),(16,12),(18,11)],fill="#ad8865")
    elif name=="CatchScale":
        rect(18,15,38,48)
    elif name=="DockDavit":
        rect(62,22,75,52)
    elif name=="ParkTableTennis":
        rect(37,5,42,29)
        pen.rectangle((37,9,42,26),fill="#7fa29a")
        for y,c in [(9,"#4f7069"),(11,"#e6e0c7"),(17,"#d4d8bc"),(24,"#e6e0c7"),(27,"#567c79"),(28,"#678984"),(29,"#567c79")]:
            pen.line((37,y,42,y),fill=c)
    elif name=="BocceLane":
        if part<8:
            x=[4,54,104,154][part%4]
            y1,y2=(2,5) if part<4 else (41,45)
            rect(x,y1,min(x+46,197),y2)
        else:
            x=1 if part==8 else 198
            rect(x,6,x+2,40)
    elif name=="MangroveSeedling":
        take([(0,0),(28,0),(28,26),(16,26),(14,24),(12,27),(0,26)])
    elif name=="ItalianCypress":
        pts=[(2,50),(7,49),(12,53),(15,61),(17,67),(13,70),(5,68),(1,59)]
        take(pts if not part else [(34-x,y-2) for x,y in pts])
    elif name=="SilkTree":
        pts=([(2,25),(20,22),(37,25),(43,33),(38,36),(45,47),(39,46),(24,43),(12,40),(2,40)]
             if not part else [(61,28),(73,24),(89,22),(104,27),(103,41),(83,40),(68,39),(52,48),(54,43)])
        take(pts)
    elif name=="SeaGrape":
        pts=([(1,10),(8,9),(13,12),(18,16),(19,22),(14,25),(1,21)]
             if not part else [(29,10),(37,10),(46,17),(47,24),(37,25),(27,22),(25,20)])
        take(pts)
    return base,bits


def bake(name):
    path,cols=SOURCES[name]
    atlas=Image.open(PROPS/(path+".png")).convert("RGBA")
    rows=3 if name=="PelicanPerch" else 1
    if name=="MastArmSignal":
        atlas.alpha_composite(Image.open(PROPS/"traffic/signal_overhead.png").convert("RGBA"))
    w,h=atlas.width//cols,atlas.height//rows
    count=PARTS.get(name,1)
    output=Image.new("RGBA",(w*cols*rows,h*3*count))
    for view in range(cols*rows):
        x,y=view%cols*w,view//cols*h
        intact=atlas.crop((x,y,x+w,y+h))
        for part in range(count):
            damaged,debris=pose(name,intact,part,view%cols)
            mask=Image.new("RGBA",(w,h))
            mask.putdata([(255,255,255,255) if a!=b else (0,0,0,0)
                          for a,b in zip(intact.getdata(),damaged.getdata())])
            assert mask.getbbox(),(name,view,part)
            output.paste(mask,(view*w,h*part*3))
            output.paste(damaged,(view*w,h*(part*3+1)))
            output.paste(debris,(view*w,h*(part*3+2)))
    output.save(HERE/(name+".png"),optimize=True)


if __name__=="__main__":
    for asset in sys.argv[1:] or SOURCES: bake(asset)
