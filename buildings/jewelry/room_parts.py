"""Native shop joinery. Each shop supplies its own floor, wall treatment and brand fittings."""
from PIL import Image, ImageDraw

INK="#584a44"
IVORY="#ece2c9"


def shell(size,door,wall,floor,trim,accent,wood=False):
    w,h=size;im=Image.new("RGBA",size);p=ImageDraw.Draw(im)
    p.rectangle((4,5,w-5,h-6),floor,INK,2)
    p.rectangle((7,5,w-8,58),wall,INK)
    p.rectangle((5,2,w-6,8),trim,INK)
    p.line((7,3,w-8,3),accent)
    p.rectangle((6,50,w-7,58),trim,INK)
    for y in range(65,h-13,11 if wood else 20):
        p.line((9,y,w-10,y),trim)
        step=65 if wood else 37
        for x in range(10+(y%3)*13,w-10,step):
            p.line((x,y-9 if wood else max(59,y-19),x,y-1),trim)
    for x in (5,w-10):
        p.rectangle((x,53,x+4,h-13),wall,INK)
        p.line((x+2,55,x+2,h-16),accent)
    for l,r in [(6,door-20),(door+20,w-7)]:
        p.rectangle((l,h-15,r,h-5),trim,INK)
        p.line((l+1,h-14,r-1,h-14),accent)
        p.line((l+3,h-8,r-3,h-8),wall)
    p.rectangle((door-19,h-14,door+19,h-4),accent,INK)
    p.rectangle((door-19,h-28,door+19,h-17),trim,INK)
    p.rectangle((door-16,h-26,door+16,h-20),outline=accent)
    return im,p


def cash_desk(folder,wood,trim,cloth,prop=None):
    atlas=Image.new("RGBA",(240,59))
    for state in range(3):
        im=Image.new("RGBA",(80,59));p=ImageDraw.Draw(im)
        p.rectangle((3,32,76,56),wood,INK)
        for x in (6,41):
            p.rectangle((x,39,x+30,51),wood,trim);p.line((x+11,41,x+19,41),trim,2)
        p.rectangle((1,25,78,35),trim,INK);p.line((3,26,75,26),IVORY)
        p.polygon([(5,28),(25,28),(28,39),(7,39)],cloth,INK)
        p.rectangle((47,20,71,30),"#887d6c",INK)
        p.rectangle((53,8,69,21),"#4e605c",INK);p.rectangle((55,10,66,17),"#a9c4ad","#697b6e")
        p.line((49,23,59,23),IVORY)
        p.rectangle((43,27,73,32),wood,INK);p.line((54,29,62,29),trim)
        if state:
            p.rectangle((43,30,73,40),trim,INK)
            for x in (46,54,63):
                p.rectangle((x,32,x+6,36),"#a8ae87" if state==1 else wood,INK)
        if prop:prop(im,p)
        atlas.alpha_composite(im,(state*80,0))
    atlas.save(folder/'cashier.png')


def safe_case(folder,body,trim,lining,box_color):
    atlas=Image.new("RGBA",(150,53))
    for state in range(3):
        im=Image.new("RGBA",(50,53));p=ImageDraw.Draw(im)
        p.rectangle((16,9,47,50),body,INK);p.rectangle((16,5,47,10),trim,INK)
        p.rectangle((19,12,44,46),lining,INK)
        if state:
            p.polygon([(18,12),(3,6),(3,42),(18,47)],body,INK)
            p.polygon([(15,16),(6,12),(6,38),(15,41)],trim,INK)
            p.line((21,30,43,30),trim,2)
            if state==1:
                for x,y in [(21,22),(32,22),(24,38)]:
                    p.rectangle((x,y,x+9,y+6),box_color,INK);p.line((x+2,y+2,x+7,y+2),IVORY)
        else:
            p.rectangle((20,13,43,45),body,trim);p.rectangle((22,15,41,43),outline=trim)
            p.ellipse((24,22,34,32),trim,INK);p.line((29,24,29,27),IVORY)
            p.line((37,24,37,33),trim,2)
        atlas.alpha_composite(im,(state*50,0))
    atlas.save(folder/'safe.png')
