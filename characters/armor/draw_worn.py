"""Independently drawn wearable cuts. Bake through the polo rig's existing pose maps."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from draw_counter import COLORS, HERE

sys.path.insert(0, str(HERE.parent/"polo_man"))
import draw_front as polo
import draw_actions as actions

# Shoulder half-width, upper armhole inset, chest width, hem width, hem height.
CUT = {
    "b01": (15,4,18,14,68), "s12": (13,4,16,12,65), "d24": (17,3,20,16,69),
    "p30": (17,3,19,16,67), "r16": (13,4,17,13,59), "c40": (17,3,19,17,68),
    "a55": (18,3,20,17,69), "x08": (14,4,18,13,63), "h90": (20,3,21,18,71),
}


def garment(model, view):
    image=Image.new("RGBA",(80,80))
    d=ImageDraw.Draw(image)
    p=COLORS[model]
    def poly(pts,face=3,edge=1):
        d.polygon(pts,fill=p[face],outline=p[edge])
    def line(pts,c):
        d.line(pts,fill=p[c])
    def box(x,y,r,b,c,edge=None):
        d.rectangle((x,y,r,b),fill=p[c],outline=p[edge] if edge is not None else None)
    def studs(xs,y):
        for x in xs:
            box(x,y,x+1,y+1,1); d.point((x,y),p[6])
    sh,inset,rib,waist,hem=CUT[model]
    if view=="side":
        width=8 if model in ("s12","r16","x08") else 11
        back,front=39-width,40+width
        poly([(back+3,29),(39,28),(front-1,31),(front,37),(front,hem-4),(front-3,hem),
              (back+4,hem),(back+2,hem-3),(back-1,42),(back,34)],3,0)
        poly([(32,32),(38,30),(42,32),(43,38),(41,43),(37,46),(31,43),(30,38)],2)
        # Shirt is actually visible through the arm opening.
        d.polygon([(33,34),(38,32),(40,34),(41,38),(39,42),(35,43),(32,40)],fill=(0,0,0,0))
        if model=="b01":
            line([(45,36),(47,43),(46,58)],4); line([(30,56),(36,58),(45,56)],2)
            poly([(43,44),(47,42),(48,47),(44,49)],6)
        elif model=="s12":
            line([(31,44),(35,48),(38,54),(37,59),(34,64)],6)
        elif model in ("p30","r16","x08","a55"):
            for y in (47,hem-7):
                box(back+1,y,front-3,y+3,2,1)
                box(36,y,38,y+3,4,1)
            if model in ("r16","x08"):
                d.rectangle((back+3,51,front-5,hem-8),fill=(0,0,0,0))
            line([(front-2,36),(front-1,43),(front-2,hem-4)],4)
            if model=="p30": box(30,33,33,34,5)
            if model=="x08": box(front-3,55,front,57,6)
        elif model=="d24":
            line([(30,41),(34,44),(48,41)],6)
            box(31,51,48,55,2,1); box(37,51,40,55,5,1)
            poly([(42,58),(48,57),(47,65),(42,65)],4)
        else:
            for y in (45,52,59):
                poly([(back,y),(36,y+3),(front,y),(front-1,y+6),(36,y+8),(back+1,y+5)],3)
                d.point((front-3,y+3),p[5])
            if model=="h90":
                poly([(32,29),(37,27),(46,28),(49,32),(45,35),(35,34)],4)
    else:
        depth=(39 if model in ("s12","b01") else 35) if view=="front" else 32
        half=[(40,depth),(34,depth-1),(30,28),(40-sh,30),(40-sh+inset,37),(40-sh+inset,41),
              (40-rib,45),(40-waist,hem-3),(43-waist,hem),(40,hem)]
        pts=half+[(79-x,y) for x,y in reversed(half[1:-1])]
        poly(pts,3,0)
        line([(41-sh,31),(42-sh,34),(41-sh+inset,38)],4)
        line([(38+rib,46),(38+waist,hem-3),(35+waist,hem-1)],2)
        if view=="back":
            if model in ("d24","p30"):
                poly([(24,35),(33,36),(46,36),(55,35),(54,40),(46,41),(32,41),(25,40)],6 if model=="d24" else 5)
            elif model=="s12":
                for x,s in ((24,1),(55,-1)):
                    line([(x,44),(x+4*s,48),(x+6*s,54),(x+5*s,59),(x+2*s,63)],6)
            elif model in ("r16","x08","a55","h90"):
                poly([(31,34),(48,34),(53,39),(52,hem-7),(47,hem-3),(32,hem-3),(27,hem-7),(26,40)],4)
                line([(28,40),(32,36),(44,36)],5)
            elif model=="b01":
                line([(25,39),(33,42),(45,42),(53,39)],2)
            if model=="c40":
                poly([(26,36),(32,34),(48,34),(54,36),(54,44),(48,49),(32,49),(26,44)],4)
            if model in ("c40","h90"):
                for y in (49,56,63):
                    poly([(23,y),(34,y+2),(46,y+2),(56,y),(54,y+4),(46,y+6),(32,y+6),(25,y+4)],3)
            elif model!="s12":
                y=hem-8
                poly([(40-waist,y),(32,y+1),(48,y+1),(39+waist,y),(38+waist,y+4),(31,y+5),(41-waist,y+4)],2)
                box(44,y+1,47,y+4,4,1)
        elif model=="b01":
            line([(27,31),(30,38),(39,45),(39,66)],1)
            line([(51,31),(48,38),(40,45)],4)
            poly([(25,43),(31,39),(34,44),(28,48)],6)
            for y in (47,54,61): d.point((40,y),p[5])
            line([(25,58),(32,56)],1);line([(47,56),(53,58)],1)
        elif model=="s12":
            for x,s in ((24,1),(55,-1)):
                line([(x,45),(x+4*s,49),(x+6*s,55),(x+5*s,61),(x+3*s,63)],6)
            line([(30,32),(32,37),(36,40),(43,40),(48,37)],4)
        elif model=="d24":
            box(25,40,54,43,6,2);box(23,51,55,55,2,1);box(36,51,42,55,5,1)
            for x in (26,42):
                box(x,58,x+10,65,3,1);box(x,57,x+10,59,4,1)
        elif model=="p30":
            for x in (26,42):
                box(x,44,x+10,51,3,1);poly([(x,43),(x+10,43),(x+9,46),(x+5,47),(x,46)],4)
            poly([(45,37),(49,36),(51,38),(49,41),(47,42),(45,40)],6)
            for y in (55,61):
                box(24,y,55,y+3,2,1);box(28,y,30,y+3,4)
        elif model in ("r16","a55","x08"):
            lo=hem-4
            poly([(31,35),(47,35),(54,40),(52,lo-4),(47,lo),(32,lo),(26,lo-4),(25,41)],4,1)
            line([(27,42),(32,37),(44,37)],5)
            if model=="r16": box(47,49,52,51,6,2)
            if model=="x08":
                poly([(27,42),(33,46),(47,46),(52,41),(49,51),(34,53)],3,2)
                line([(33,47),(36,50),(46,50)],5);box(50,54,53,56,6)
            if model=="a55":
                box(48,33,50,57,3,2);box(47,41,51,43,6,1)
                box(23,57,56,61,2,1);poly([(29,62),(50,62),(48,67),(32,67)],3)
        elif model=="c40":
            for y in (59,52,45):
                poly([(22,y),(32,y+2),(46,y+2),(56,y),(55,y+6),(46,y+9),(33,y+9),(23,y+6)],3)
                line([(25,y+2),(34,y+4),(41,y+4)],4);studs([25,52],y+4)
            poly([(27,34),(34,36),(46,36),(52,34),(54,41),(49,46),(42,50),(36,49),(28,45),(25,40)],4)
            studs([29,49],37)
        elif model=="h90":
            for s in (-1,1):
                def wing(pts,face=3):
                    poly([(40+s*x,y) for x,y in pts],face)
                wing([(4,57),(16,54),(18,65),(13,70),(6,69)],3)
                for y in (54,47): wing([(3,y),(17,y-4),(18,y+2),(12,y+6),(3,y+6)])
                wing([(4,35),(14,33),(19,37),(17,44),(8,49),(4,45)],4)
                wing([(4,29),(8,26),(14,29),(13,33),(6,36),(3,34)],4)
            box(37,37,42,62,3,1);studs([39],42);studs([39],56)
    # Ink around internal armholes and the final overlapping silhouette.
    alpha=image.getchannel("A")
    border=ImageChops.subtract(alpha,alpha.filter(ImageFilter.MinFilter(3)))
    image.paste(Image.new("RGBA",image.size,p[0]),mask=border)
    return image


def bake(model):
    folder=HERE/model
    layers={}
    seated=Image.new("RGBA",(240,80))
    transfer=Image.new("RGBA",(240,80))
    for i,view in enumerate(actions.VIEWS):
        armor=garment(model,view)
        transfer.paste(armor,(80*i,0))
        shirt,head=actions.layers(view)
        shirt.alpha_composite(armor)
        layers[view]=shirt,head
        idle=shirt.copy()
        idle.alpha_composite(head)
        idle.save(folder/(view+".png"))
        sit=Image.new("RGBA",(80,80))
        # Shorten the cloth below the collar; the pelvis is hidden in the seat.
        sit.paste(shirt.crop((0,27,80,72)).resize((80,28),Image.Resampling.NEAREST),(0,27))
        sit.alpha_composite(head)
        seated.paste(sit,(i*80,0))
    seated.save(folder/"seated.png")
    transfer.save(folder/"vest.png")
    for running in (False,True):
        polo.save_gait_cycle(running,folder)
    for sheet,seq in (("melee",("punch","swing","rise")),("hit",("hit",))):
        out=Image.new("RGBA",(400*len(seq),240))
        for i,view in enumerate(actions.VIEWS):
            for j,action in enumerate(seq):
                for col,key in enumerate(actions.SHAPES[action][view]):
                    out.paste(actions.pose(*layers[view],key),((5*j+col)*80,i*80))
        out.save(folder/(sheet+".png"))


if __name__=="__main__":
    for model in COLORS:
        bake(model)

