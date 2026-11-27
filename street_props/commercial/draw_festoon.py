from pixel_prop import Prop, INK, STEEL, SILVER, PAPER, GOLD

def festoon(name, span, count, sag):
    p=Prop(span+55,85,(9,74))
    d=p.d
    for x in (9,9+span):
        p.panel((x-4,70,x+3,75),STEEL,2)
        d.rectangle((x-1,7,x+2,72),fill=SILVER,outline=INK)
        d.ellipse((x-2,3,x+3,8),fill=SILVER,outline=INK)
        d.line((x-2,13,x+3,13),fill=STEEL)
    def height(t):
        return 11+round(4*sag*t*(1-t))
    points=[(9+x,height(x/span)) for x in range(span+1)]
    d.line(points,fill=INK)
    for i in range(1,count+1):
        t=i/(count+1)
        x,y=9+round(span*t),height(t)
        d.line((x,y,x,y+3),fill=INK)
        d.ellipse((x-2,y+3,x+2,y+8),fill=GOLD,outline=INK)
        d.line((x-1,y+5,x,y+5),fill=PAPER)
        p.emit.ellipse((x-1,y+4,x+1,y+7),fill="#ffe4a7")
    end=9+span
    p.cast_outline=[(end-3,73),(end+22,72),(end+26,75),(end+23,77),(end,77)]
    p.save(name,(7,5),light=(9+span//2,31,1.0),extra_feet=[(span,0,7,5)])

festoon("ShortFestoon",73,4,6)
festoon("LongFestoon",131,7,10)
