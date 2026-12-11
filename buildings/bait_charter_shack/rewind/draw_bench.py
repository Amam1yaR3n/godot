"""Rewind's bench and loose service parts, each drawn onto its own native canvas."""
from draw_fittings import canvas, HERE, DARK, IRON, SEA, SAGE, EDGE, WOOD, OAK, HONEY, BRASS, GOLD, IVORY, NAVY, DENIM, BLUE


def workbench():
    im,p=canvas(84,29)
    for x,y in ((7,1),(70,1),(2,9),(75,9)):
        p.rectangle((x,y,x+5,y+18),WOOD,EDGE)
        p.line((x+1,y+2,x+1,y+16),OAK)
        p.point((x+2,y+14),BRASS)
    p.rectangle((7,21,76,24),WOOD,EDGE)
    p.line((9,22,74,22),OAK)
    p.polygon([(5,0),(78,0),(83,9),(82,13),(1,13),(0,9)],OAK,EDGE)
    p.polygon([(9,3),(74,3),(77,8),(6,8)],(0,0,0,0),EDGE)
    p.line((2,10,80,10),HONEY)
    im.save(HERE/'frame.png')
    im,p=canvas(84,14)
    p.polygon([(4,0),(78,0),(83,8),(82,12),(80,13),(1,13),(0,11),(0,8)],WOOD,EDGE)
    p.polygon([(5,1),(77,1),(80,8),(2,8)],OAK)
    p.line((2,9,80,9),HONEY)
    for x,y in ((6,3),(56,5),(30,2)):
        p.line((x,y,x+12,y),'#b68c66')
    for x in (1,77):
        p.rectangle((x,10,x+4,12),BRASS,EDGE)
        p.point((x+2,11),GOLD)
    im.save(HERE/'top.png')
    im,p=canvas(57,11)
    p.polygon([(2,0),(53,0),(56,7),(55,10),(0,10),(0,8)],DENIM,NAVY)
    p.line((3,1,52,1),BLUE)
    p.line((2,8,54,8),'#607b8e')
    for x in (42,47):
        p.rectangle((x,2,x+4,5),NAVY,BLUE)
    im.save(HERE/'mat.png')


def small_parts():
    im,p=canvas(15,10)
    p.rectangle((3,2,11,7),IRON,DARK)
    for x in range(4,11,2):
        p.line((x,3,x-1,6),SAGE)
    for x in (1,10):
        p.ellipse((x,0,x+3,9),BRASS,EDGE)
        p.line((x+1,2,x+1,6),GOLD)
    p.line((13,4,14,4),GOLD)
    im.save(HERE/'spool.png')
    im,p=canvas(12,8)
    p.line([(2,6),(5,6),(7,3),(10,3)],EDGE,3)
    p.line([(2,5),(5,5),(7,2),(9,2)],GOLD)
    p.ellipse((0,4,3,7),BRASS,EDGE)
    p.point((2,5),NAVY)
    p.rounded_rectangle((8,0,11,3),1,WOOD,EDGE)
    im.save(HERE/'crank.png')
    im,p=canvas(14,7)
    p.ellipse((0,0,13,6),SEA,DARK)
    p.ellipse((0,0,13,4),IVORY,EDGE)
    p.line((4,2,9,2),'#c9b899')
    im.save(HERE/'dish.png')
    im,p=canvas(14,17)
    p.polygon([(2,14),(4,9),(6,7),(10,7),(12,9),(13,14),(12,16),(3,16)],'#b8755d','#775448')
    p.line([(4,12),(5,10),(7,9)],'#d79a76')
    p.line((4,15,12,15),'#965c50')
    p.rectangle((6,5,10,8),BRASS,EDGE)
    p.line((8,2,8,5),EDGE,2)
    p.ellipse((6,0,10,2),GOLD,EDGE)
    p.line([(7,6),(3,3),(0,4)],EDGE,2)
    p.line([(6,5),(3,2),(0,3)],GOLD)
    im.save(HERE/'oil.png')


def drawers():
    im,p=canvas(40,26)
    p.rectangle((1,3,38,24),WOOD,EDGE)
    p.rectangle((0,1,39,5),OAK,EDGE)
    for y in (6,14):
        for x in (3,12,21,30):
            p.rectangle((x,y,x+7,y+7),'#bd9774',EDGE)
            p.line((x+2,y+2,x+5,y+2),IVORY)
            p.line((x+3,y+5,x+5,y+5),EDGE)
            p.point((x+3,y+4),GOLD)
    p.line((2,23,37,23),HONEY)
    im.save(HERE/'drawers.png')


if __name__=="__main__":
    workbench()
    small_parts()
    drawers()
