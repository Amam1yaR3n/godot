from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, TEAL, BLUE, CORAL, GOLD, WOOD

def rack(name, beach):
    p = Prop(55,45,(22,38))
    d = p.d
    for x,y in [(7,37),(36,37),(10,33),(39,33)]:
        d.ellipse((x-2,y-1,x+2,y+3),fill=INK)
        d.point((x,y+1),fill=SILVER)
    for x in (5,36):
        d.rectangle((x,9,x+2,36),fill=TEAL,outline=INK)
    p.panel((4,30,38,36),TEAL,2)
    if beach:
        for x,color in [(8,BLUE),(23,CORAL)]:
            for y in [29,25]:
                d.rounded_rectangle((x,y,x+12,y+3),1,fill=color,outline="#667f83" if color==BLUE else "#a16e5b")
                d.line((x+4,y+1,x+6,y+1),fill=PAPER,width=2)
    else:
        p.panel((8,23,34,32),GOLD,2,WOOD,WOOD)
        for x in range(11,34,5):
            d.rectangle((x,22,x+2,24),fill=BLUE)
        d.line((12,27,26,27),fill=CREAM,width=2)
    p.panel((4,11,38,19),TEAL,2)
    if beach:
        for x,color in [(7,GOLD),(17,"#9aa17a"),(27,CORAL)]:
            d.rounded_rectangle((x,4,x+9,15),3,fill=color,outline="#93835f")
            d.line((x+1,8,x+8,8),fill=CREAM)
            d.ellipse((x,10,x+9,16),fill=color,outline="#93835f")
            d.line((x+3,13,x+6,13),fill=WOOD)
    else:
        for dx,y in [(2,2),(0,6)]:
            for i,x in enumerate(range(6+dx,36+dx,6)):
                color = BLUE if i<3 else CORAL
                d.rectangle((x+1,y,x+3,y+2),fill=STEEL)
                d.rounded_rectangle((x,y+2,x+4,y+10),1,fill=color,outline="#667f83" if color==BLUE else "#a16e5b")
                d.line((x+1,y+6,x+3,y+6),fill=PAPER)
    d.rectangle((5,16,38,19),fill=TEAL,outline="#5d7070")
    for x in (12,29):
        d.rectangle((x,17,x+4,19),fill=CREAM)
    p.save(name,(31,9))

rack("DrinkDisplayRack",False)
rack("BeachDisplayRack",True)
