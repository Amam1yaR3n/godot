"""Lay out the loose parts of the single-view fittings on the original pixel grid."""
from math import sin, cos, pi
from pathlib import Path
import re
from PIL import Image, ImageDraw

from draw_models import HERE, PROPS, ORIGIN, SIZE, STEPS, save_grid

FITTINGS = {
    "nightlife": ["ChalkMenu"],
    "cycle_a_frame": ["CycleAFrame"], "litter_bin": ["StreetLitterBin"],
    "press": ["NewspaperBox","PeriodicalRack"],
    "service": ["BaggedIceFreezer", "DrinkVendingMachine"],
    "commercial": ["IslandWayfinder","DuplexLightbox","DeliveryScooterEast","DeliveryScooterSouth","DualStreamBin","DrinkDisplayRack","BeachDisplayRack","EmptyStockCage",
                   "LoadedStockCage","GelatoCart","QueuePost","QueueBelt","QueueReturn",
                   "ClayTerraceParasol","LinenTerraceParasol"],
    "beach": ["BeachUmbrella","TowelRail","LifebuoyStand"],
    "planting_containers": ["TimberFlowerBox"],
    "community_life": ["RainBarrel","LawnMower","CornholeBoard","CornholeReturn","SeahorseRider","CompostBays","BeanTrellis","BeanTrellisShort","HarborWindsock"],
}


def layers(path):
    scene=path.read_text()
    images={i: PROPS.parent / f.removeprefix("res://")
            for f,i in re.findall(r'path="([^"]+\.png)" id="([^"]+)"',scene)}
    result=[]
    for name,body in re.findall(r'\[node name="([^"]+)" type="Sprite2D"[^\]]*\]\n([^\[]*)',scene):
        if name in ("Shade","Glow") or name.startswith("SunShadow"):
            continue
        im=Image.open(images[re.search(r'texture = ExtResource\("([^"]+)"',body)[1]]).convert("RGBA")
        def frames(axis):
            match=re.search(axis+r'frames = (\d+)',body)
            return int(match[1]) if match else 1
        x,y=map(int,re.search(r'offset = Vector2\(([^,]+), ([^)]+)\)',body).groups())
        result.append((im,x,y,frames("h"),frames("v")))
    return result


def pose(name, original, side, t):
    if not t and abs(side)==1:
        return original
    result=Image.new("RGBA",original.size)
    shell=original.copy()
    box=shell.getbbox()
    l,top,r,b=box
    w,h=r-l,b-top

    def cut(region):
        part=Image.new("RGBA",original.size)
        part.paste(shell.crop(region),region[:2])
        shell.paste((0,0,0,0),region)
        return part

    def fly(part, dx, dy, angle, phase=t, hop=5):
        bounds=part.getbbox()
        if not bounds: return
        a,b,c,d=bounds
        x,y=(a+c)/2,(b+d)/2
        pix=part.crop(bounds).rotate(-angle*phase,resample=Image.Resampling.NEAREST,expand=True)
        x+=dx*phase
        y+=(ORIGIN+dy-y)*phase-hop*sin(phase*pi)
        result.alpha_composite(pix,(round(x-pix.width/2),round(y-pix.height/2)))

    def soil(x,y,scale,direction):
        pen=ImageDraw.Draw(result)
        for i in range(14):
            u=round(x+direction*(i*1.3)*scale)
            v=round(y+(i*7%9-3)*scale)
            sz=max(1,round((4-i*.15)*scale))
            pen.ellipse((u-sz,v-sz//2,u+sz,v+sz//2+1),fill=("#80634a","#9b7954","#6e5640")[i%3])

    if name in ("IslandWayfinder", "DuplexLightbox"):
        # Panel, broken mounting bracket and the foot separate at their own joints.
        base=cut((l,b-4,r,b))
        face=cut((l,top,r,b-max(6,h//5)))
        result.alpha_composite(base)
        fly(shell,side*5,1,side*85)
        fly(face,side*16,3,side*77)
    elif name in ("DeliveryScooterEast","DeliveryScooterSouth"):
        box_width=max(5,w//3)
        box=cut((l,top,l+box_width,top+h//3)) if name.endswith("East") else cut((l+w//4,top,r-w//4,top+h//4))
        fly(shell,side*5,0,side*78)
        fly(box,side*13,4,side*116)
    elif name=="RainBarrel":
        lid=cut((l,top,r,top+max(3,h//4)))
        pen=ImageDraw.Draw(result)
        for j in range(6):
            cx=ORIGIN+round(side*(8+2*j)*t)
            cy=ORIGIN+round((j%3)*3*t)
            rx=max(1,round((5+j*.8)*t))
            pen.ellipse((cx-rx,cy-2,cx+rx,cy+3),fill=(104,151,146,162),outline=(128,167,155,160))
        fly(shell,side*5,0,side*88)
        fly(lid,side*24,6,side*190)
    elif name=="LawnMower":
        fly(shell,side*9,0,side*105)
    elif name in ("CornholeBoard","CornholeReturn"):
        # Reveal the raw timber underside as the playing surface turns over.
        fly(shell,side*10,3,side*176,t,8)
        if t>=0.8:
            pen=ImageDraw.Draw(result)
            for y in range(SIZE):
                for x in range(SIZE):
                    rr,gg,bb,aa=result.getpixel((x,y))
                    if aa and gg>rr*1.03:
                        pen.point((x,y),fill="#aa8a66")
    elif name=="SeahorseRider":
        base=cut((l,b-9,r,b))
        result.alpha_composite(base)
        if t<=0.4:
            pivot=(ORIGIN,ORIGIN-6)
            result.alpha_composite(shell.rotate(-side*22*sin(t*pi*1.25),center=pivot))
        else:
            fly(shell,side*17,0,side*95,(t-.4)/.6)
    elif name in ("BaggedIceFreezer","DrinkVendingMachine"):
        # Preserve the baked lettering and graphics on the selected camera face.
        early=min(1,t/.4)
        late=max(0,(t-.4)/.6)
        if name=="BaggedIceFreezer":
            panel_box=(l+w//10 if side<0 else l+w//2,top+int(h*.58),
                       l+w//2 if side<0 else r-w//10,b-max(2,h//9))
        else:
            panel_box=(l+w//6,top+h//5,r-w//4,b-h//4)
        door=cut(panel_box)
        pen=ImageDraw.Draw(shell)
        pen.rectangle(panel_box,fill="#50615c",outline="#44534e")
        if name=="DrinkVendingMachine":
            a,b0,c,d=panel_box
            glass=ImageDraw.Draw(door)
            glass.line([(a+2,b0+2),((a+c)//2,b0+5),(a+4,(b0+d)//2),(c-2,d-2)],fill="#c0c8b7")
        fly(shell,side*5,1,side*78,late)
        fly(door,side*15,2,side*64,early)
    elif name in ("QueueBelt","QueueReturn"):
        # Only the struck end unwinds. The other end stays at the hook.
        vertical=name=="QueueReturn"
        start,end=((l+2,top),(r-2,b-1)) if vertical else ((l,top+1),(r-1,top+1))
        if side < 0: start,end=end,start
        ex,ey=end
        end=(ex+round(side*3*t),ey+round(20*t))
        mid=(round((start[0]+end[0])/2),round((start[1]+end[1])/2+3*t))
        pen=ImageDraw.Draw(result)
        pen.line([start,mid,end],fill="#405753",width=3)
        pen.line([start,mid,end],fill="#788b7b",width=1)
    elif name in ("ChalkMenu","CycleAFrame"):
        late=max(0,(t-.4)/.6)
        legs=cut((l,top+int(h*.85),r,b))
        fly(legs,side*(2+12*late),2+4*late,side*(68+48*late),min(1,t/.4))
        fly(shell,side*(2+8*late),-1,side*(71+13*late),min(1,t/.4))
    elif name in ("DualStreamBin","StreetLitterBin"):
        lid=cut((l,top,r,top+7)) if name=="DualStreamBin" else None
        end=min(1,t/.4)
        late=max(0,(t-.4)/.6)
        # Inner pail is exposed by the lid and clears the housing first.
        pail=Image.new("RGBA",original.size)
        px=(l+r)//2
        pen=ImageDraw.Draw(pail)
        pen.polygon([(px-5,top+5),(px+5,top+5),(px+4,top+15),(px-3,top+15)],fill="#979c87",outline="#546659")
        pen.ellipse((px-5,top+3,px+5,top+8),fill="#485b50",outline="#a2ac97")
        fly(shell,side*6,1,side*84,late)
        fly(pail,side*14,5,side*98,end)
        if lid: fly(lid,side*23,-4,side*147,end)
    elif name in ("NewspaperBox","PeriodicalRack"):
        panel=cut((l+w//6,top+h//3,l+5*w//6,top+2*h//3))
        ImageDraw.Draw(shell).rectangle((l+w//6,top+h//3,l+5*w//6-1,top+2*h//3-1),fill="#4c6259")
        fly(shell,side*4,0,side*83)
        fly(panel,side*13,1,-side*62)
        for j in range(4):
            paper=Image.new("RGBA",original.size)
            x,y=l+6+2*j,top+8
            pen=ImageDraw.Draw(paper)
            pen.rectangle((x,y,x+7,y+5),fill="#ded7b9",outline="#888c77")
            pen.line((x+1,y+2,x+6,y+2),fill=("#6f8b86","#aa7960")[j%2])
            fly(paper,side*(13+3*j),(j%2)*7-j,side*(17*j-19),t,6+j)
    elif name in ("DrinkDisplayRack","BeachDisplayRack"):
        pieces=[]
        for i in range(3):
            pieces.append(cut((l+i*w//3,top,l+(i+1)*w//3,top+int(h*.31))))
        fly(shell,side*4,0,side*74)
        for i,part in enumerate(pieces):
            fly(part,side*(12+5*i),i*5-5,side*(40+37*i))
    elif name in ("EmptyStockCage","LoadedStockCage"):
        if name=="LoadedStockCage":
            load=cut((l+5,top+int(h*.41),r-6,top+int(h*.79)))
        # Swing the wire gate about the near upright, then tip the hinged assembly.
        hinge = r-4 if side>0 else l+3
        far = round(hinge-side*(w-7)*cos(2.7*t))
        depth = round(9*sin(2.7*t))
        pen=ImageDraw.Draw(shell)
        vertices=[(hinge,top+2),(far,top+2+depth),(far,b-7+depth),(hinge,b-7)]
        pen.line(vertices+vertices[:1],fill="#526158",width=2)
        for j in range(1,4):
            x=round(hinge+(far-hinge)*j/4)
            y=round(depth*j/4)
            pen.line((x,top+2+y,x,b-7+y),fill="#79867a")
        for y in range(top+8,b-7,8):
            pen.line((hinge,y,far,y+depth),fill="#758179")
        fly(shell,side*5,0,side*68)
        if name=="LoadedStockCage": fly(load,side*25,7,-side*24)
    elif name=="GelatoCart":
        lid=cut((l+6,top,l+int(w*.72),top+int(h*.25)))
        fly(shell,side*5,0,side*81)
        fly(lid,side*19,-5,-side*50)
    elif name in ("TimberFlowerBox","CompostBays"):
        mid=(l+r)//2
        panels=[]
        for s in (-1,1):
            if s==side or abs(side)==2:
                x1,x2=(l+2,mid) if s<0 else (mid,r-2)
                if name=="CompostBays":
                    x1,x2=(l+4,l+24) if s<0 else (r-25,r-4)
                panels.append((s,cut((x1,b-(11 if name=="CompostBays" else 9),x2,b-2))))
                ImageDraw.Draw(shell).rectangle((x1,b-10,x2-1,b-4),fill="#715842")
        result.alpha_composite(shell)
        for s,part in panels:
            progress = 1 if abs(side)==2 and s*side<0 else t
            soil((l+r)//2+s*w//3,b,progress,s)
            fly(part,s*8,6,s*46,progress)
    elif name in ("ClayTerraceParasol","LinenTerraceParasol","BeachUmbrella"):
        foot=cut((l,b-5,r,b))
        fly(foot,side*8,1,side*11)
        fly(shell,side*17,-4,side*83,t,2)
    elif name=="HarborWindsock":
        foot=cut((l,b-7,r,b))
        result.alpha_composite(foot)
        fly(shell,side*18,0,side*86,t,2)
    elif name=="LifebuoyStand":
        # Reuse the original rope and annulus, revealing the solid post behind.
        ring=cut((l,top+4,r,top+26))
        ImageDraw.Draw(ring).rectangle((l+10,top+10,l+15,top+16),fill=(0,0,0,0))
        pen=ImageDraw.Draw(shell)
        pen.rectangle((l+10,top+4,l+15,top+26),fill="#746856")
        pen.rectangle((l+11,top+4,l+13,top+26),fill="#b8a788")
        fly(shell,side*4,0,side*81)
        fly(ring,side*22,5,side*215,t,7)
    elif name=="TowelRail":
        cloth=cut((l+12,top,l+25,top+14))
        ImageDraw.Draw(shell).line((l+10,top+3,l+26,top+3),fill="#75877d",width=3)
        fly(shell,side*6,0,side*73)
        fly(cloth,side*11,5,-side*50)
    else:  # Trellis vines stay on their broken crossbar; queue standards fall with their base.
        fly(shell,side*9,0,side*(77 if name=="QueuePost" else 62))
    return result


def bake(folder, name):
    parts=layers(PROPS/folder/(name+".tscn"))
    rows=[]
    for fabric in range(max(p[4] for p in parts)):
        for facing in range(max(p[3] for p in parts)):
            original=Image.new("RGBA",(SIZE,SIZE))
            for im,x,y,hf,vf in parts:
                w,h=im.width//hf,im.height//vf
                col,row=facing%hf,fabric%vf
                original.alpha_composite(im.crop((col*w,row*h,(col+1)*w,(row+1)*h)),(ORIGIN+x,ORIGIN+y))
            for side in ((-1,1,-2,2) if name in ("CompostBays","TimberFlowerBox") else (-1,1)):
                rows.append([pose(name,original,side,i/(STEPS-1)) for i in range(STEPS)])
    save_grid(name,rows)


if __name__=="__main__":
    for folder,names in FITTINGS.items():
        for name in names: bake(folder,name)
