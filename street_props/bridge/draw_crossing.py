"""Native bridge deck, approach and landfall. Coordinates relative to the south joint."""
from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
ORIGIN=(446,572)
SIZE=(686,866)
HALF_ROAD=79
SPAN=480
RADIUS=143
CENTER=(-143,42)
ROAD="#91a2af"
ROAD_EDGE="#718593"
LANE="#fff1d8"
YELLOW="#fbd389"


def approach(distance, offset):
    """Sample a constant-width turn by distance. Positive offset is the outer curb."""
    cx,cy=CENTER
    if distance<0:
        return (cx+distance,cy+RADIUS+offset)
    arc=RADIUS*pi/2
    if distance>arc:
        return (offset,cy-(distance-arc))
    t=distance/RADIUS
    return (cx+(RADIUS+offset)*sin(t),cy+(RADIUS+offset)*cos(t))


def sample(lo,hi,offset):
    steps=max(1,round((hi-lo)/3))
    return [approach(lo+(hi-lo)*i/steps,offset) for i in range(steps+1)]


def draw():
    canvas=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(canvas)
    def points(vertices):
        return [(round(x+ORIGIN[0]),round(y+ORIGIN[1])) for x,y in vertices]
    def poly(verts,fill):d.polygon(points(verts),fill=fill)
    def line(verts,fill,width=1):d.line(points(verts),fill=fill,width=width)
    def rect(l,t,r,b,fill):d.rectangle(points([(l,t),(r,b)]),fill=fill)
    def band(lo,hi,inner,outer,fill):
        poly(sample(lo,hi,inner)+sample(lo,hi,outer)[::-1],fill)

    # Northern bank reaches the map edge. Nest irregular tidal shelves and a dry sand lip.
    shore=[(-138,-575),(-137,-553),(-129,-541),(-125,-530),(-112,-521),
           (-105,-505),(-87,-496),(-64,-491),(-40,-486),(-11,-486),(10,-478),
           (34,-480),(56,-475),(77,-480),(98,-478),(118,-485),(127,-496),
           (148,-501),(156,-516),(176,-527),(185,-547),(210,-555),(216,-575)]
    for grow,shift,col in [(36,26,"#60b6b8"),(29,22,"#7dcfc2"),(13,9,"#d9b899"),
                           (9,6,"#efd6b1"),(0,0,"#abcd9e")]:
        poly([(x*(1+grow/175),y+shift) for x,y in shore]+[(230+grow,-618),(-145-grow,-618)],col)

    # A reclaimed approach apron and the public fishing ledge wrap the outer bend.
    apron=[(69,-11),(181,-11),(199,5),(199,74),(186,99),(143,113),
           (93,135),(67,113),(54,65)]
    poly([(x+5,y+10) for x,y in apron],"#49868b")
    poly([(x+1,y+5) for x,y in apron],"#857e70")
    poly(apron,"#e4d6bb")
    line(apron+[apron[0]],"#ad9f87")
    for a,b in [((90,18),(197,18)),((90,55),(197,55)),((91,87),(191,87)),
                ((125,-10),(125,119))]:
        line([a,b],"#d2c4aa")
    # The existing city's avenue supplies the west end of the new junction.
    # Cast bridge seats carry the terminal and reflector outside each long rail.
    for side in (-1,1):
        seat=[(side*x,y) for x,y in [(77,-9),(104,-9),(108,0),(108,26),(99,39),(78,49)]]
        poly([(x,y+3) for x,y in seat],"#8d9184")
        poly(seat,"#d7cebb")
        line(seat+[seat[0]],"#a5a392")
    begin=-187
    end=RADIUS*pi/2+CENTER[1]
    band(-14,end,-95,101,"#7b827c")
    poly([approach(-44,-91),approach(-14,-95),approach(-14,101),approach(-44,94)],"#8b9083")
    band(begin,end,-91,94,"#dfccad")
    band(begin,end,-90,93,"#fff0d5")
    for s in range(-240,round(end),35):
        for side in (-1,1):line([approach(s,side*80),approach(s,side*91)],"#dfccad")
    band(begin,end,-HALF_ROAD-1,HALF_ROAD+1,ROAD_EDGE)
    band(begin,end,-HALF_ROAD,HALF_ROAD,ROAD)
    # Match both tangent points on the existing boulevard. The short fillets
    # replace the old corner curb at the new arm without protruding into traffic.
    def local(world):
        return [(x-624,y+426) for x,y in world]
    north=[(249,-359),(253,-345),(258,-335),(264,-328),(271,-324),(281,-321),(296,-321)]
    south=[(296,-161),(261,-161),(247,-158),(234,-151),(220,-141),(208,-130),(195,-120)]
    outer_n=[(x+8,y-8) for x,y in north]
    outer_s=[(x+8,y+8) for x,y in south]
    for edge,outer in [(north,outer_n),(south,outer_s)]:
        poly(local(edge+outer[::-1]),"#fff0d5")
        line(local(edge),ROAD_EDGE)
    poly(local(north+south),ROAD)
    # Lane markings begin beyond the junction throat, like the adjoining boulevard.
    for offset in (-2.4,2.4):
        line(sample(-182,end,offset),YELLOW,2)
    for start in range(-180,round(end),32):
        for offset in (-40,40):
            line(sample(start,min(start+12,end),offset),LANE,2)
    for y in range(113,263,8):
        rect(-341,y,-333,y+4,LANE)

    # Girder shadows, concrete pier caps, paired piles and small wake lines.
    rect(-79,-SPAN+5,99,7,"#438892")
    for station in (-400,-288,-176,-64):
        for sign in (-1,1):
            x=sign*96
            poly([(x-8,station+6),(x+14,station+6),(x+20,station+16),
                  (x+18,station+27),(x-5,station+26)],"#418995")
            for width,dy,col in [(12,16,"#65b9b6"),(9,20,"#98d0bf")]:
                line([(x-width,station+dy-2),(x-4,station+dy),(x+5,station+dy),
                      (x+width,station+dy-2)],col)
            rect(x-4,station-1,x+4,station+13,"#787e74")
            rect(x-3,station,x,station+11,"#bcbaa3")
            rect(x-13,station-5,x+13,station+3,"#7f867b")
            rect(x-12,station-6,x+12,station,"#c8c5ac")
    # Full span and north road continuation share the same four lane centers.
    rect(-91,-570,91,-SPAN,"#fff0d5")
    rect(-80,-570,80,-SPAN,ROAD_EDGE)
    rect(-79,-570,79,-SPAN,ROAD)
    rect(-91,-SPAN,91,0,"#777f76")
    rect(-88,-SPAN,88,0,"#cec6b2")
    rect(-81,-SPAN,81,0,"#7d8780")
    rect(-79,-SPAN,79,0,"#a6b1b0")
    for y in range(-SPAN,0,48):
        line([(-88,y),(88,y)],"#949e98")
        line([(-78,y+1),(78,y+1)],"#afb8b2")
    for x in (-2,2):rect(x,-570,x+1,0,YELLOW)
    for y in range(-568,0,32):
        for x in (-40,40):rect(x,y,x+1,min(y+12,0),LANE)
    for x in (-75,75):rect(x,-SPAN,x,0,"#e5e0ca")
    for y in (-SPAN,0):
        rect(-92,y-2,92,y+1,"#7b8277")
        line([(-91,y-2),(91,y-2)],"#b9b5a2")
    canvas.save(ROOT/"crossing.png")


if __name__=="__main__":
    draw()
