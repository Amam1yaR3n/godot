"""Shared two-pixel-per-map-unit body and wheel construction for the collector cars."""
from math import cos, pi, sin, tau

from vehicle_art import Model, road_vehicle
from parked_vehicles import tube as tube

FRAME = (118, 134)  # Same working area and on-screen pixel pitch as MidengineSupercar.
RUBBER = ("#282c30", "#383c3e", "#4c5050")
ALLOY = ("#717575", "#b3b5af", "#deded1")
RECESS = "#353b40"


def wheels(m, spec, phase, spoke, count, metal=ALLOY, hub_fraction=.22, rim_fraction=.74, lugs=False, rim_metal=ALLOY):
    """One rotating spoke polygon in polar coordinates, repeated on each wheel face."""
    track, axles, radius, width = spec
    for side in (-1, 1):
        for axle in axles:
            m.cylinder((side*track-width/2, axle, radius),radius,radius,width,"x",RUBBER,24)
            outside = track + width/2
            def disc(offset, fraction, material):
                x = side*(outside+offset)
                m.cylinder((min(x,x+side*.22),axle,radius),radius*fraction,
                           radius*fraction,.22,"x",material,24)
            disc(.04,rim_fraction,rim_metal)
            disc(.32,rim_fraction-.10,RECESS)
            for index in range(count):
                angle = phase + tau*index/count
                m.face([(side*(outside+.66),axle+radius*r*cos(angle+a),
                         radius+radius*r*sin(angle+a)) for r,a in spoke],metal)
            if lugs:
                for index in range(18):
                    angle = phase + tau*index/18
                    m.face([(side*(outside+.03),axle+radius*r*cos(angle+a),
                             radius+radius*r*sin(angle+a)) for r,a in
                            ((.69,-.06),(.78,-.13),(.86,-.07),(.85,.05),(.73,.08))],RUBBER[2])
            disc(.80,hub_fraction,metal)
            # Single valve breaks rotational symmetry on multi-spoke rims.
            y = axle+radius*(rim_fraction-.046)*cos(phase)
            z = radius+radius*(rim_fraction-.046)*sin(phase)
            x = side*(outside+.73)
            m.face([(x,y-.42,z),(x,y,z-.42),(x,y+.42,z),(x,y,z+.42)],RECESS)


def side_face(m, side, vertices, material):
    m.face([(side*x,y,z) for x,y,z in vertices],material)


def body_sections(m, sections, materials):
    """Build transverse sections with independent crown, wing top and shoulder heights.

    Each row gives lengthwise position, half width, and heights at the centerline,
    inner wing, outer wing, shoulder and sill. Varying the rows sculpts the wheel pods.
    """
    def section(row, side):
        y,w,crown,inner,outer,shoulder,sill = row
        return [(0,y,crown),(.54*w*side,y,inner),(.83*w*side,y,outer),
                (w*side,y,shoulder),((w-.55)*side,y,sill),((w-1.4)*side,y,4)]
    for side in (-1,1):
        rings = [section(row,side) for row in sections]
        for a,b in zip(rings,rings[1:]):
            for i,mat in enumerate(materials):
                m.face([a[i],b[i],b[i+1],a[i+1]],mat)
        for ring in (rings[0],rings[-1]):
            m.face([*ring,(0,ring[0][1],4)],materials[3])


def arch(m,side,x,y,r,thickness,material):
    for i in range(12):
        a,b = i*pi/12,(i+1)*pi/12
        def point(angle,offset):
            return (side*x,y+(r+offset)*cos(angle),r+(r+offset)*sin(angle))
        m.face([point(a,.12),point(a,thickness),point(b,thickness),point(b,.12)],material)


def bake_car(directory,name,body,spec,spoke,count,*,metal=ALLOY,hub=.22,rim=.74,lugs=False,rim_metal=ALLOY,**handling):
    # Construct the sculpted shell once. Wheel faces alone vary with spin.
    def pose(phase):
        model = Model()
        model.append(body,(1,0))
        wheels(model,spec,phase,spoke,count,metal,hub,rim,lugs,rim_metal)
        return model
    road_vehicle(directory,name,pose(0),spec,frame_size=FRAME,density=2,
                 pose_model=pose,rubber=RUBBER,compact_rolling=True,authored_contacts=True,**handling)


def berlinetta_roof(m, stations, paint, roof_segments, glass, seal):
    """Glazed roof sections run from tail to nose. Stations shape the fastback in profile."""
    def mix(p,q,t):
        return tuple(a+(b-a)*t for a,b in zip(p,q))
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        for side in (-1,1):
            def points(row):
                y,belt,sill,rail,top = row
                return (side*belt,y,sill),(side*rail,y,top-.75),(0,y,top)
            foot,edge,peak = points(a)
            toe,rail,ridge = points(b)
            m.face([foot,toe,rail,edge],paint)
            m.face([edge,rail,ridge,peak],paint if i in roof_segments else seal)
            if i not in roof_segments:
                def screen(u,t,z):
                    x,y,h = mix(mix(edge,peak,u),mix(rail,ridge,u),t)
                    return x,y,h+z
                lo = .035 if i == 0 or i-1 in roof_segments else 0
                hi = .965 if i+1 == len(stations)-1 or i+1 in roof_segments else 1
                m.face([screen(.075,lo,.32),screen(.075,hi,.32),
                        screen(1,hi,.32),screen(1,lo,.32)],glass)
                if side == -1:
                    m.face([screen(.22,lo+.05,.48),screen(.33,lo+.05,.48),
                            screen(.57,hi-.05,.48),screen(.46,hi-.05,.48)],"#91a1a2")
            if min(a[4]-a[2],b[4]-b[2]) > 1.5:
                def pane(t,h,offset):
                    x,y,z = mix(mix(foot,toe,t),mix(edge,rail,t),h)
                    return x+side*offset,y,z
                for margin,low,high,offset,mat in [
                        (.025,.07,.92,.36,seal),(.06,.14,.84,.64,glass)]:
                    m.face([pane(margin,low,offset),pane(1-margin,low,offset),
                            pane(1-margin,high,offset),pane(margin,high,offset)],mat)
