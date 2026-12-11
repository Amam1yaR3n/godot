"""Native Zonda Cinque bodywork. Local +Y points towards the nose."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from luxury_art import ALLOY, arch, bake_car, side_face, tube
from vehicle_art import AMBER, BULB, Model, panel

PEARL = ("#9d9994", "#d3cabe", "#f3e9d8")
CARBON = ("#292b32", "#393b43", "#51515a")
GLASS = ("#344149", "#50626e", "#71848c")
SEAL = "#373c43"
RED = "#ce4948"
WHEELS = (18.6, (-25, 25), 7.5, 4.6)
SPOKE = ((.12, -.24), (.67, -.12), (.69, -.01), (.23, .14))

# Y, half-width, width of black inlay, center height, fender height, shoulder.
SECTIONS = [
    (-42, 17, 9, 15, 16, 13), (-37, 20.7, 10, 17.8, 19.1, 15.2),
    (-25, 21, 10.4, 18.2, 20.2, 16.4), (-16, 19.7, 10.3, 17.7, 18.8, 15),
    (-5, 17.8, 11.2, 15.9, 16.1, 13.8), (8, 17.9, 12.1, 15.4, 15.7, 13.6),
    (17, 19.2, 11.8, 14.1, 17.2, 14.9), (25, 20.4, 8.3, 11.4, 17.3, 14.6),
    (33, 19.5, 5.2, 9.2, 15.2, 12.1), (39, 17.7, 2.6, 7.8, 11.6, 9.1),
    (43, 14.8, 1.7, 6.8, 8.0, 6.6),
]


def shell(m):
    for side in (-1, 1):
        rows = []
        for y, width, inset, center, arch_top, shoulder in SECTIONS:
            # The raised white pods flank a pointed carbon nose.
            rows.append([(side*x, y, z) for x, z in [
                (0, center), (.72, center), (inset, center+.15),
                (width*.82, arch_top), (width, shoulder), (width-.3, 8),
                (width-.1, 4.8), (width-1, 3.7)]])
        for front, back in zip(rows, rows[1:]):
            for i, material in enumerate((RED, CARBON, PEARL, PEARL, PEARL, CARBON, CARBON)):
                m.face([front[i], back[i], back[i+1], front[i+1]], material)
        for row in (rows[0], rows[-1]):
            m.face([*row, (0, row[0][1], 3.7)], CARBON)
        # Two low openings under the white lobes share the pointed carbon divider.
        side_face(m, side, [(2.3,43.2,5.5), (4.1,42.2,7.55), (12.2,42,8.1),
                            (14.8,43.2,5.6)], "#262b32")
        for axle in WHEELS[1]:
            arch(m, side, 20.65, axle, 7.5, .74, PEARL)
        # Sill, sculpted rear brake intake and the door cut just ahead of it.
        side_face(m, side, [(17.9, 12, 8.6), (18.5, -12, 9.2),
                            (19.6, -16, 15), (19.3, -15, 7.1), (18.1, 12, 6.1)], CARBON)
        tube(m, (side*18.2, -9, 15.7), (side*18.4, -11, 9), .25, "#8a8886")
        for y in (-32, -29.5, -27):
            side_face(m, side, [(12.8, y, 19.2), (16.5, y, 20.0),
                                (16.3, y+1, 20.2), (12.7, y+1, 19.4)], CARBON[0])


def canopy(m):
    # Longitudinal hoops around the teardrop. The broadest glass is ahead of the roof.
    stations = [(-24, 6.9, 18.6, 19.3), (-16, 10, 18.2, 23.9),
                (-8, 12.2, 16.8, 26.4), (0, 13.3, 16, 26.9),
                (5, 13.8, 15.7, 25.9), (12, 13.6, 15.6, 21.7),
                (17.6, 10.7, 15.9, 16.8)]
    def hoop(row, side):
        y, width, base, top = row
        return [(side*width*u, y+bow, base+(top-base)*v)
                for u, v, bow in [(0,1,.7), (.58,.95,.4), (.8,.79,0), (.97,.38,-.7), (1,0,-1)]]
    for side in (-1, 1):
        for i, (a, b) in enumerate(zip(stations, stations[1:])):
            left, right = hoop(a, side), hoop(b, side)
            for j in range(4):
                mat = CARBON if i < 2 or (i < 4 and j < 2) else GLASS
                m.face([left[j], right[j], right[j+1], left[j+1]], mat)
            tube(m, left[-1], right[-1], .4, SEAL)
            if 1 <= i <= 3:
                tube(m, left[2], right[2], .43, SEAL)
        # Wrap the windshield seal along its actual lower hoop and A-pillars.
        lower = hoop(stations[-1], side)
        for a, b in zip(lower, lower[1:]):
            tube(m, a, b, .29, "#48565e")
        for a, b in zip(stations[4:], stations[5:]):
            tube(m, hoop(a,side)[2], hoop(b,side)[2], .32, "#526069")
        side_face(m, side, [(3,7.2,25.55), (6.6,7.2,25.45), (7.3,8.8,24.6),
                            (7.1,10.1,23.85), (8.3,11.1,23.1), (8.5,13.1,21.75),
                            (2.6,13.1,22.18), (2.9,10.7,23.85), (3.1,10.1,24)], "#654d56")
        side_face(m, side, [(4,8.5,24.99),(6,8.5,24.89),(6,9.1,24.64),
                            (3.9,9.1,24.7)], "#423f49")
    m.face([(-8.8,6.1,25.68), (-7.2,6.1,25.8), (-10.2,11.8,22.07),
            (-11.3,11,22.08)], "#a6b3b3")
    tube(m, (-8.2,15.9,18.9), (.8,16.7,18.3), .28, SEAL)
    # Raised intake mouth faces forward, with a small red crest above its dark opening.
    m.part("#3c3c41")
    for a, b in zip([(-22,1.2,19.2,21.5),(-12,2.3,23.4,27.6)],
                    [(-12,2.3,23.4,27.6),(1,3.1,26,29.6)]):
        def intake_ring(row):
            y, w, base, top = row
            return [(-w,y,base),(-w,y,top-.8),(-w+.7,y,top),
                    (w-.7,y,top),(w,y,top-.8),(w,y,base)]
        m.solid(intake_ring(a), intake_ring(b), CARBON)
        m.face([(-.62,a[0],a[3]+.14),(.62,a[0],a[3]+.14),
                (.62,b[0],b[3]+.14),(-.62,b[0],b[3]+.14)], RED)
    m.box(-2.1,1.02,27,4.2,.32,1.65, "#20262b")
    m.part()


def nose_lights(m, side):
    # Each oval is set into a single sloping pod on the crown of the front wheel.
    def oval(x, y, rx, ry, lift, material):
        points = []
        for i in range(16):
            u, v = x+rx*cos(i*tau/16), y+ry*sin(i*tau/16)
            points.append((side*u, v, 16.9-(v-26)*.42+lift))
        m.face(points, material)
    oval(14.7, 32.1, 2.9, 5.05, .84, CARBON[0])
    for x, y in [(15.6,30), (13.8,33.1)]:
        oval(x,y,1.18,1.65,1.05,ALLOY[1])
        oval(x,y,.77,1.16,1.24,BULB)
    oval(14.2,35.5,.7,.85,1.16,AMBER)


def spoiler_and_tail(m):
    for side in (-1, 1):
        m.part("#35363b")
        tube(m, (side*8,-35,17.8), (side*8,-39,25.2), .86, CARBON)
        m.part()
    panel(m, (18.9,-42,-37,24.7,.8), (19.1,-42.5,-37.1,26.1,.8), CARBON)
    m.box(-.73,-42.45,26.14,1.46,5.25,.18,RED)
    for side in (-1, 1):
        m.box(side*19.1-.46,-43,24,.92,6.4,3.2,CARBON)
        for x, mat in [(10.1,ALLOY[1]), (12.9,AMBER), (15.7,"#c15d55")]:
            m.cylinder((side*x,-42.9,12.4),1.15,1.15,.9,"y",mat,12)
        for x in (5, 10.8, 15.3):
            m.box(side*x-.34,-42.6,3.2,.68,5.2,3.9,CARBON)
    for x in (-1.65,1.65):
        for z in (10.9,14.1):
            m.cylinder((x,-43.25,z),1.46,1.46,1.4,"y",ALLOY,12)
            m.cylinder((x,-43.42,z),.89,.89,.3,"y",CARBON[0],12)


def zonda():
    m = Model()
    shell(m)
    canopy(m)
    spoiler_and_tail(m)
    for side in (-1, 1):
        nose_lights(m, side)
        # Slim stalk in two pieces lifts the mirror above the fender.
        tube(m, (side*16,11.4,16), (side*18.2,10.9,19.5), .62, CARBON)
        tube(m, (side*18.2,10.9,19.5), (side*21,10.2,20.7), .64, CARBON)
        m.cylinder((side*21,9,20.7),1.6,1.44,2.5,"y",CARBON,12)
        m.cylinder((side*21,8.8,20.7),1.05,1.05,.28,"y",GLASS[1],12)
    return m


if __name__ == "__main__":
    bake_car(HERE, "PaganiZondaCinque", zonda(), WHEELS, SPOKE, 9,
             metal=("#44434a","#63616a","#85828a"), hub=.17, rim=.79,
             half_width=21, rear=-43, front=43, lamp=(14,33,15), door_y=3,
             speed=400, acceleration=565, brake=755, turn=133, lateral_settle_time=.18,
             inks={"#64605e":PEARL, "#242932":CARBON, "#344149":GLASS})
