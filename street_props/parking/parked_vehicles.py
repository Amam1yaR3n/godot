"""Static vehicle forms in ground pixels. The tow ball and coupler share a 9 px elevation."""
from draw_beach import Model, STEEL, chain, tube

PAINT=("#538078","#73998b","#97b5a0")
IVORY=("#b7ac91","#d4c8ae","#e8ddc2")
GLASS=("#718894","#8ba3af","#a4b9bd")
WINDOW_OUTLINES = {GLASS: (89, 107, 116, 255)}
RUBBER=("#414442","#525452","#64635a")
BED=("#586660","#67746a","#7c897a")
BUNK=("#65584c","#8d735d","#aa8b6b")
PATROL=("#b4634c","#d17b58","#e6986e")
LIGHT="#f5dab1"
TAIL="#b25e4f"


def ring(w,tail,nose,z,cut):
    return [(x,y,z) for x,y in [(-w+cut,tail),(w-cut,tail),(w,tail+cut),(w,nose-cut),
                                  (w-cut,nose),(-w+cut,nose),(-w,nose-cut),(-w,tail+cut)]]


def tires(m,track,axles,r,width):
    for side in (-1,1):
        x=side*track
        for y in axles:
            m.cylinder((x-width/2,y,r),r,r,width,"x",RUBBER,16)
            hub_x=x+side*(width/2+.15)
            tube(m,(hub_x,y,r),(hub_x+side*.65,y,r),r*.53,STEEL,sides=12)
            tube(m,(hub_x+side*.66,y,r),(hub_x+side*.98,y,r),r*.22,BED,sides=8)


def pickup():
    m=Model()
    tires(m,15.4,(-25,25),7,5)
    m.solid(ring(14,-40,39,6,3),ring(16,-40,39,11,3),PAINT)
    m.solid(ring(16,-40,39,11,3),ring(16,-40,39,13,3),IVORY)
    m.solid(ring(16,-40,39,13,3),ring(16,-40,39,16,3),PAINT)
    # The box floor sits below the two rails and tailgate, with raised stamped ribs.
    m.box(-13.3,-38,16.1,26.6,30,.5,"#68786c")
    for x in (-10,-5,0,5,10):
        m.box(x,-35,16.65,1,25,.55,"#899484")
    for x in (-15.6,13.1):
        m.box(x,-38.5,16,2.5,32,4,PAINT)
    m.box(-14,-40,16,28,2,4,PAINT)
    m.box(-5,-40.25,16.6,10,.5,1.6,BED)
    m.solid(ring(15.3,-7.8,22.8,16,1.8),ring(13.1,-5.4,13,30.8,2),PAINT)
    m.solid(ring(13.3,-5.6,13.1,30.8,2),ring(12.3,-5,12.5,32.3,2.2),IVORY)
    # Glass is inlaid in all four sloped faces of the cabin.
    m.face([(-12.5,22.2,17.5),(12.5,22.2,17.5),(10.7,14.2,29.2),(-10.7,14.2,29.2)],GLASS)
    m.face([(-10.7,-5.8,29.1),(10.7,-5.8,29.1),(12.1,-7.7,20.6),(-12.1,-7.7,20.6)],GLASS)
    m.face([(-10.5,19.8,21),(-8.4,19.8,21),(-3.5,14.85,28.4),(-5.5,14.85,28.4)],"#bed0cf")
    for s in (-1,1):
        m.face([(s*15.1,-5.6,18.6),(s*15.1,19.4,18.6),(s*13.45,11.5,29.1),(s*13.45,-3.8,29.1)],GLASS)
        # Outline the door independently of the two-tone belt and recess its pull.
        chain(m,[(s*16.12,-6.4,16),(s*16.12,-6.4,9.6),(s*15.7,-4.8,7.8),
                 (s*15.7,16.3,7.8),(s*16.06,19.9,10),(s*16.12,19.9,15.5)],.44,"#5d796e")
        m.face([(s*14.95,7.4,20.3),(s*14.95,9.7,20.3),(s*13.6,7.7,28.6),
                (s*13.6,5.7,28.6)],"#afc3c7")
        m.box(s*16-.4,-6.4,13.6,.8,1,3.3,BED)
        m.box(s*16-.5,-3.6,15.7,1,4.5,1.2,STEEL)
        tube(m,(s*14.8,17,20),(s*17.4,17,20),.85,BED)
        m.box(s*18-1,15.5,20,2.4,4,2.8,STEEL)
        m.box(s*12-2.5,38.5,11.5,5,1.3,3.5,LIGHT)
        m.box(s*13-1.4,-40.4,12.4,2.8,1,5,TAIL)
    m.solid(ring(15,22,38,16,2),ring(13.5,22,37.5,18.5,2),PAINT)
    for x in (-11.5,11.5):
        tube(m,(x,23,18.5),(x*.90,35,18.55),.48,"#acc0a9")
    m.box(-7.5,39,10.5,15,.65,3.8,BED)
    m.box(-6.5,39.7,12.1,13,.25,.8,STEEL)
    for y in (-41,38.5):
        m.box(-14,y,7.4,28,2.5,2.4,STEEL)
    m.box(-1.3,-45,6,2.6,5,2,STEEL)
    m.cylinder((0,-45,7.9),1.4,1.3,1.5,"z",STEEL)
    return m


def trailer_winch(with_crank=True):
    """Roller faces +Y. The same assembly sits on the tongue facing the bunks."""
    m=Model()
    m.box(-3.4,-5.2,.1,6.8,6.4,1.8,STEEL)
    tube(m,(0,-3.7,1.7),(0,0,11),1.7,STEEL)
    for side in (-1,1):
        x=side*3.7
        m.face([(x,-3.3,3),(x,1.8,3),(x,3,14),(x,-2,14.6),(x,-3,12)],STEEL)
        m.cylinder((x-.5,0,11.6),3.6,3.6,1,"x",STEEL)
    m.cylinder((-3.15,0,11.6),2.9,2.9,6.3,"x",BUNK,16)
    for x in (-1.9,.9):
        m.cylinder((x,0,11.6),3,3,.55,"x","#b88f65",16)
    for side in (-1,1):
        tube(m,(side*2.8,.5,5),(side*3.1,6.1,7.3),.85,STEEL)
    m.cylinder((-3.5,6.1,7.3),2.2,1.35,3.5,"x",RUBBER)
    m.cylinder((0,6.1,7.3),1.35,2.2,3.5,"x",RUBBER)
    m.face([(-1.1,1.6,14.1),(1.1,1.6,14.1),(1.1,6.4,8.6),(-1.1,6.4,8.6)],"#ad7c54")
    if not with_crank:
        return m
    chain(m,[(3.8,0,11.6),(6,0,11.6),(6,3.6,8.9),(7.3,3.6,8.9)],.75,STEEL)
    tube(m,(7,3.6,8.9),(9.8,3.6,8.9),1.2,RUBBER)
    return m


def trailer(fixed_tongue=True):
    m=Model()
    tires(m,16,(-12,),6.4,4.5)
    tube(m,(-16,-12,6.4),(16,-12,6.4),1.4,BED)
    for s in (-1,1):
        x=s*13
        m.box(x-1.1,-41,6.8,2.2,46,3.1,STEEL)
        end = (0,35,8) if fixed_tongue else (s*6.3,20,8)
        tube(m,(x,4,8),end,1.7,STEEL,sides=4)
        for y in (-31,-3):
            m.box(s*8.5-.9,y-1,9,1.8,2.2,4,STEEL)
        m.box(s*8.5-1.55,-39,12.5,3.1,43,2.8,BUNK)
        # Bent fenders closely follow the single axle, leaving the hub visible.
        profile=[(-21,8),(-18,13),(-15,15),(-9,15),(-6,13),(-3,8)]
        for (y,z),(yn,zn) in zip(profile,profile[1:]):
            m.face([(s*13.7,y,z),(s*19,y,z),(s*19,yn,zn),(s*13.7,yn,zn)],STEEL)
            m.face([(s*19,y,z),(s*19,yn,zn),(s*19,yn,zn-1.5),(s*19,y,z-1.5)],STEEL)
        m.box(x-2,-42.2,8,4,2.2,3.1,TAIL)
    for y in (-40,2):
        m.box(-13,y,7,26,2.2,2.4,STEEL)
    if fixed_tongue:
        m.box(-1.4,24,6.8,2.8,21,2.7,STEEL)
        tube(m,(0,44,8.3),(0,46.5,9),2,STEEL,end_radius=1.5)
    for pts,material in trailer_winch().faces:
        m.face([(-x,20-y,8.5+z) for x,y,z in pts],material)
    return m


def patrol_atv():
    m=Model()
    tires(m,10.8,(-12,12),6.7,7)
    m.solid(ring(8,-16,18,6,2),ring(8,-16,18,13.5,2),BED)
    for y in (-13,12):
        m.solid(ring(12.6,y-6,y+6,12,2),ring(11.7,y-5,y+5,15.2,2.1),PATROL)
    m.solid(ring(6.5,3,18,11,1.8),ring(5.4,6,17,16.3,2),IVORY)
    m.solid(ring(4.7,-10,8,14.1,2),ring(4.1,-8,6,18,2.1),RUBBER)
    for x in (-10,7):
        m.box(x,-5,5.2,3,11,1.8,BED)
    chain(m,[(-8,7,22),(-5.4,8.5,22),(0,10,19),(5.4,8.5,22),(8,7,22)],1,RUBBER)
    tube(m,(0,10,15),(0,10,19),1.3,STEEL)
    # Keep daylight inside the rear cargo rack. The seat stops short of it.
    chain(m,[(-8,-20,17),(8,-20,17),(8,-11,17),(-8,-11,17),(-8,-20,17)],1.15,RUBBER)
    for x in (-6,6):
        tube(m,(x,-14,14),(x,-14,17),1,BED)
    tube(m,(-8,-15.5,17),(8,-15.5,17),.8,BED)
    # Cream patrol checks sit on the orange front fenders. A small surf-green
    # shield on the sloped nose keeps the markings readable without lettering.
    for side in (-1,1):
        for x,y in ((7,12),(9,14)):
            m.box(side*x-.9,y,15.23,1.9,2.3,.2,IVORY)
    m.face([(-2.3,11,16.38),(2.3,11,16.38),(2.1,14,16.38),
            (0,15.8,16.38),(-2.1,14,16.38)],"#638578")
    m.box(-4,17.6,11,8,1,4.7,RUBBER)
    m.box(-3.2,18.7,12,6.4,.8,2.4,LIGHT)
    chain(m,[(-7,17,6),(-7,20,9),(7,20,9),(7,17,6)],1.1,STEEL)
    return m
