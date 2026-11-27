from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, TEAL, GOLD, WOOD

def cage(name, loaded):
    p=Prop(45,53,(17,46))
    d=p.d
    for x,y in [(7,45),(27,45),(9,41),(25,41)]:
        d.ellipse((x-2,y-1,x+2,y+3),fill=INK)
        d.point((x,y+1),fill=SILVER)
    p.panel((3,37,30,44),STEEL,3)
    for x in (8,14,20,26):
        d.line((x,4,x,39),fill=STEEL)
    for y in range(4,39,6):
        d.line((8,y,26,y),fill=STEEL)
        d.line([(4,y+5),(8,y)],fill=SILVER)
        d.line([(26,y),(30,y+5)],fill=STEEL)
    if loaded:
        for x,y,w,h in [(9,19,16,12),(6,28,11,12),(18,28,9,13)]:
            p.panel((x,y,x+w,y+h),WOOD,2,GOLD,"#8d725a")
            d.line((x+w//2,y+2,x+w//2,y+5),fill=CREAM,width=2)
    for x in (4,29):
        d.line((x,8,x,41),fill=TEAL,width=2)
    d.line([(4,9),(8,3),(26,3),(30,9)],fill=INK,width=2)
    d.line((9,4,25,4),fill=SILVER)
    for y in (28,34,40):
        d.line((4,y,29,y),fill=SILVER)
    for x in (6,13,21,28):
        d.line((x,29,x,40),fill=STEEL)
    p.save(name,(24,11))

cage("LoadedStockCage",True)
cage("EmptyStockCage",False)
