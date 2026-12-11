"""Dedicated opening poses and staff furniture for the Shipway watchmaker."""
from registers import write_register
from pixel_furniture import canvas
from cabinets import EDGE, JOIN, SHADE, NUT, HONEY, POLISH, BRASS, GOLD, CREAM, FELT, drawer


def cashier_desk():
    im,d=canvas((86,55))
    for x in (5,75):
        d.rounded_rectangle((x,35,x+6,54),2,NUT,EDGE)
        d.rectangle((x,48,x+6,52),BRASS,JOIN)
        d.line((x+1,49,x+4,49),GOLD)
    d.rounded_rectangle((3,23,82,48),4,NUT,EDGE)
    for l,r in ((9,20),(23,62),(65,76)):
        d.rectangle((l,31,r,45),SHADE,HONEY)
        d.rectangle((l+2,33,r-2,43),outline=JOIN)
    for x in (14,70):
        d.line((x-2,37,x+2,37),BRASS)
        d.line((x,35,x,39),BRASS)
    d.pieslice((31,35,55,51),180,360,BRASS,JOIN)
    for x,y in ((33,39),(36,37),(39,36),(43,35),(47,36),(50,38)):
        d.line((43,43,x,y),JOIN)
    d.rounded_rectangle((1,19,84,31),4,HONEY,EDGE)
    d.polygon([(2,23),(6,13),(79,13),(84,22),(80,27),(6,27)],NUT,EDGE)
    d.polygon([(6,22),(9,16),(76,16),(79,22),(76,24),(9,24)],FELT,BRASS)
    # Ledger with a stitched spine; the centre of the counter stays low.
    for pts in [[(8,22),(10,15),(17,14),(21,16),(19,23),(14,21)],
                [(20,23),(22,15),(30,14),(31,15),(29,22),(24,21)]]:
        d.polygon(pts,CREAM,JOIN)
    d.line((22,15,20,22),HONEY)
    for x,y in ((12,17),(13,19),(25,17),(24,19)):
        d.line((x,y,x+3,y),"#c8ad87")
    d.line((32,20,36,14),BRASS,2)
    return im


def service_bench():
    im,d=canvas((104,74))
    for x in (6,28,71,94):
        d.rectangle((x,56,x+4,73),NUT,EDGE)
        d.line((x,70,x+4,70),BRASS)
    d.rectangle((10,57,93,61),SHADE,JOIN)
    d.rectangle((6,49,30,70),NUT,EDGE)
    d.rectangle((9,52,26,67),SHADE,HONEY)
    d.line((15,58,21,58),BRASS)
    d.line((18,56,18,60),BRASS)
    d.rectangle((68,49,97,70),NUT,EDGE)
    for y in (51,57,63): drawer(d,70,y,24,5)
    d.polygon([(6,32),(95,32),(102,46),(100,51),(3,51),(1,46)],HONEY,EDGE)
    d.line((4,47,99,47),POLISH)
    return im


def draw_service(folder):
    service_bench().save(folder/"workbench.png")
    write_register(folder, cashier_desk())
