"""Beach Street branch, with a west entrance and a striped double display awning."""
from draw_pharmacy import Building, HERE, INK, entrance, sign, shop_window, roof_cross


def build():
    b = Building("Front")
    b.ground((-72,-27,72,50))
    b.shadow((-70,-25,70,32))
    b.layer("Dispensary",(-70,-25,70,32),solid=True)
    b.box((-70,-25,70,32),0,71,"#e7d3b5","#eadabd",INK)
    p = b.pen
    left, floor = b.project(-70,32)
    for row in range(6):
        y = floor-8-row*7
        p.line((left+1,y,left+139,y),fill="#d3bca2")
        for x in range(left+6+row%2*7,left+137,15):
            p.line((x,y-5,x,y-1),fill="#d3bca2")
    b.box((-71,-26,71,33),61,73,"#a4bbaf","#73999a","#496b6d")
    b.box((-68,-24,68,29),73,76,"#d6c9ae","#abb4a0",INK)
    for x in (left+34,left+86):
        shop_window(p,x,floor-37)
        p.polygon([(x-2,floor-42),(x+49,floor-42),(x+52,floor-33),(x-4,floor-33)],"#bd7c67",INK)
        for dx in range(1,46,11):
            p.polygon([(x+dx,floor-41),(x+dx+5,floor-41),(x+dx+5,floor-34),(x+dx-1,floor-34)],"#efdcba")
        p.line((x-3,floor-32,x+51,floor-32),fill="#975f50")
    entrance(p,left+6,floor-38)
    sign(p,left+31,floor-61)
    roof_cross(p,left+10,floor-94)
    b.instance("BeachEntrance","res://buildings/palm_rx/entrance/BeachDoor.tscn",-54,35)
    b.save(HERE,"BeachPalmRx","beach_")


if __name__=="__main__":
    build()
