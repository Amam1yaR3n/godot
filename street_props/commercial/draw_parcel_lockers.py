from pixel_prop import Prop, STEEL, SILVER, CREAM, PAPER, TEAL, WOOD, DARK

p = Prop(87,50,(38,41))
d = p.d
p.panel((5,6,70,41),STEEL,4)
p.panel((3,3,71,11),"#a69988",4,"#c8baaa",WOOD)
d.rectangle((7,12,68,37),fill="#98a395")
sage = "#a7b69b"
for x,width,ends,colors in [(7,14,[19,26,37],[CREAM,CREAM,sage]),
                            (22,10,[24,37],[sage,CREAM]),
                            (46,12,[19,27,37],[CREAM,sage,CREAM]),
                            (59,10,[28,37],[sage,CREAM])]:
    y = 12
    for end,color in zip(ends,colors):
        d.rectangle((x,y,x+width-1,end),fill=color)
        d.line((x+1,y+1,x+width-3,y+1),fill=PAPER if color==CREAM else "#c3ccb0")
        d.line((x+width-3,end-4,x+width-3,end-2),fill=STEEL)
        if end < ends[-1]:
            d.line((x,end+1,x+width-1,end+1),fill="#98a395")
        y = end+2
d.rectangle((33,12,44,38),fill=TEAL)
d.rectangle((35,15,42,21),fill=DARK)
d.line((36,17,40,17),fill="#a4c8bf")
d.rectangle((36,26,42,29),fill=DARK)
d.line((36,29,41,29),fill=SILVER)
p.save("ParcelLockers",(64,11))
