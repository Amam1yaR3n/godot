"""Draw the five coastal vegetation sprites directly on their map-pixel grids."""
from math import cos, hypot, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art_tools"))
from pixel_outline import ink_silhouette


HERE = Path(__file__).resolve().parent
INK = (67, 61, 73, 74)


def point(x, y):
    return round(x), round(y)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def bezier(a, b, c, t):
    return mix(mix(a, b, t), mix(b, c, t), t)


def polygon(pen, coords, color, outline=None):
    pen.polygon([point(*p) for p in coords], fill=color, outline=outline)


def branch(pen, stations, shade, base, glint):
    """Tapered limb defined by (x, y, radius) along its centre line."""
    left, right, light = [], [], []
    for i, (x, y, r) in enumerate(stations):
        a = stations[max(i-1, 0)]
        b = stations[min(i+1, len(stations)-1)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = hypot(dx, dy)
        nx, ny = -dy/length, dx/length
        left.append((x+nx*r, y+ny*r))
        right.append((x-nx*r, y-ny*r))
        light.append((x-0.28*r, y-0.16*r))
    polygon(pen, left + right[::-1], base, shade)
    pen.line([point(*p) for p in light], fill=glint, width=1)


def save_plant(folder, name, body, crown, foot, hub, compression):
    # The foliage shadow lands southeast of the crown axis at ground height.
    # Project only leaves: no vertical trunk silhouette stamped on the ground.
    width, height = body.size
    axis_height = foot[1] - hub[1]
    drift = point(axis_height*0.12, axis_height*0.066)
    shade = Image.new("RGBA", (width+32, height))
    anchor_y = height//2
    for y in range(height):
        for x in range(width):
            if crown.getpixel((x,y))[3]:
                sy = round(anchor_y + drift[1] + (y-hub[1])*compression)
                shade.putpixel((x+drift[0]+8,sy),INK)
    # Lower wood also casts onto the ground. Keep exposed root tips in contact
    # with their shadows, and join the stem shadow to its offset crown.
    raster = ImageDraw.Draw(shade)
    for x in range(width):
        for y in range(max(0,hub[1]), height):
            if crown.getpixel((x,y))[3] or not body.getpixel((x,y))[3]:
                continue
            h = max(0, foot[1]-y)
            depth = (y-foot[1])*0.15
            sx = round(x+8+h*0.12)
            sy = round(anchor_y+depth+h*0.066)
            raster.line((sx,sy,sx,sy+1), fill=INK)
    radius = max(2, round(width*0.05))
    ImageDraw.Draw(shade).ellipse((foot[0]+8-radius,anchor_y-2,
                                    foot[0]+8+radius,anchor_y+2),fill=INK)
    # Store compact shadow textures with explicit foot offsets in the scene.
    bounds = shade.getbbox()
    where = HERE / folder
    bark = ("#d49a78", "#a68a73", "#bd9278", "#c4aa7d", "#d5cbb4",
            "#d4c9ac", "#a3998c", "#baa17c", "#8b6556", "#896d56",
            "#7c6d54", "#776f64", "#79765b", "#756459", "#6e7057")
    ink_silhouette(body, "#596e55", {"#786451": bark})
    body.save(where / (name+".png"))
    shade.crop(bounds).save(where / (name+"_shadow.png"))
    return (bounds[0]-foot[0]-8, bounds[1]-anchor_y)


def royal_frond(pen, base, control, tip, breadth, colors):
    # Lay out a continuous arched rib and cut grouped leaflets into the underside.
    sign = 1 if tip[0] > base[0] else -1

    def sample(t, depth=0):
        x, y = bezier(base,control,tip,t)
        # Normal to the curving rib. Even the pendant leaf tips retain width.
        ax, ay = mix(base,control,t)
        bx, by = mix(control,tip,t)
        dx, dy = bx-ax, by-ay
        length = hypot(dx,dy)
        return (x-sign*dy/length*depth, y+sign*dx/length*depth)

    top = [sample(i/16) for i in range(17)]
    teeth = []
    for t in (0.91,0.79,0.65,0.50,0.34,0.18):
        thick = breadth*sin(t*3.14159)**0.72
        teeth.extend([sample(t+0.045,thick),sample(t+0.012,thick*0.91),sample(t-0.012,thick*0.53)])
    polygon(pen, top + teeth, colors[1], colors[0])
    inside = [sample(i/16,1) for i in range(2,16)]
    fold = [sample(i/16,1+breadth*0.28*sin(i*3.14159/16)) for i in range(15,1,-1)]
    polygon(pen, inside+fold, colors[2])


def royal():
    body = Image.new("RGBA",(148,186))
    pen = ImageDraw.Draw(body)
    stem = [(69,55),(78,55),(78,105),(80,134),(79,166),(80,177),(83,181),
            (79,183),(68,183),(63,181),(66,176),(66,151),(65,132),(68,106)]
    polygon(pen,stem,"#bdb4a2","#776f64")
    polygon(pen,[(75,62),(77,62),(77,105),(79,135),(78,167),(79,178),
                 (81,181),(76,182),(75,177),(76,133),(74,106)],"#a3998c")
    polygon(pen,[(69,93),(71,93),(70,125),(68,145),(68,164),(67,159),(67,132)],"#d5cbb4")
    for y,x,w in [(85,69,8),(97,69,8),(114,68,10),(131,66,13),(151,67,11),(172,67,11)]:
        pen.line([(x,y),(x+3,y+1),(x+w-2,y+1),(x+w,y)],fill="#a59a89")
    polygon(pen,[(68,42),(74,39),(80,45),(77,62),(78,71),(75,73),(69,72),(70,62)],
            "#839964","#637757")
    polygon(pen,[(70,47),(73,45),(73,69),(70,70)],"#a2b47c")
    pen.line([(69,72),(73,73),(77,72)],fill="#d4c9ac")
    crown = Image.new("RGBA",body.size)
    leaf = ImageDraw.Draw(crown)
    dark = ("#4f6357","#738b71","#94a686")
    mid = ("#526855","#819872","#a2b585")
    lit = ("#5d7058","#97a976","#bcca8f")
    for control,tip,width,colors in [
        ((58,1),(30,8),12,mid),((88,0),(111,7),14,dark),
        ((30,7),(4,39),14,mid),((115,10),(144,42),14,mid),
        ((30,30),(10,68),13,dark),((117,27),(139,67),13,dark),
        ((40,33),(43,78),13,lit),((100,31),(105,73),14,lit)]:
        royal_frond(leaf,(73,46),control,tip,width,colors)
    body.alpha_composite(crown)
    return save_plant("royal_palm","royal_palm",body,crown,(73,181),(73,46),0.52)


def palmetto():
    body = Image.new("RGBA",(80,55))
    pen = ImageDraw.Draw(body)
    polygon(pen,[(25,45),(32,42),(50,41),(57,43),(55,47),(35,48),(25,47)],
            "#a18865","#6e7057")
    crown = Image.new("RGBA",body.size)
    leaves = ImageDraw.Draw(crown)
    blue = ("#526d66","#77968a","#a1b9a8")
    sage = ("#617660","#8fa580","#b8c59c")
    lime = ("#69785a","#9ba87b","#bfca99")
    # Different fan bearings reveal folds on the tapered, split leaf segments.
    for hub, angle, radius, spread, colors in [
        ((25,28),-125,21,109,sage),((46,22),-83,20,124,sage),
        ((55,32),-36,23,110,blue),((28,40),-150,25,115,blue),
        ((40,34),-88,17,106,lime),((50,41),-27,21,120,sage)]:
        pen.line([(39,45),hub],fill="#79765b",width=3)
        pen.line([(38,45),(hub[0]-1,hub[1])],fill="#baa17c")
        rim = []
        fold_tips = []
        for i in range(7):
            theta = radians(angle-spread/2+spread*i/6)
            r = radius*(0.87,0.99,0.94,1.04,1.0,0.91,0.80)[i]
            tip = (hub[0]+r*cos(theta),hub[1]+r*sin(theta))
            rim.append(tip)
            if i < 6:
                mid = theta+radians(spread/12)
                notch = (hub[0]+r*0.68*cos(mid),hub[1]+r*0.68*sin(mid))
                rim.append(notch)
                fold_tips.append((tip,notch))
        polygon(leaves,[hub]+rim,colors[1])
        for tip, notch in fold_tips:
            polygon(leaves,[hub,tip,notch],colors[2])
        leaves.line([point(*p) for p in [hub]+rim+[hub]],fill=colors[0])
    body.alpha_composite(crown)
    return save_plant("saw_palmetto","saw_palmetto",body,crown,(40,46),(40,28),0.52)


# Broadleaf canopy masses have a stepped, scalloped perimeter. Small paired
# leaves are concentrated at the lit edges, away from the root silhouettes.
def foliage(pen, x, y, width, height, palette):
    contour = [(0,.65),(.04,.49),(.11,.45),(.14,.32),(.20,.27),(.28,.29),
               (.32,.15),(.41,.10),(.49,.12),(.53,.03),(.63,0),(.71,.05),
               (.74,.13),(.82,.15),(.87,.23),(.87,.31),(.95,.35),
               (1,.49),(.97,.60),(.92,.65),(.94,.72),(.88,.83),
               (.79,.85),(.75,.94),(.62,.97),(.56,.91),(.47,.99),
               (.36,.98),(.29,.90),(.22,.93),(.13,.88),(.12,.81),(.04,.79)]
    def coords(points):
        return [(x+u*width,y+v*height) for u,v in points]
    edge, dark, mid, light = palette
    polygon(pen,coords(contour),dark,edge)
    scallops = [(.92,.50),(.84,.45),(.78,.52),(.73,.63),(.62,.66),
                (.58,.58),(.49,.59),(.44,.70),(.35,.72),(.29,.65),(.23,.64),
                (.15,.73),(.1,.71),(.11,.62),(.04,.68)]
    inset = [(u*.94+.03,v*.92+.04) for u,v in contour[:18]]
    polygon(pen,coords(inset+scallops),mid)
    for u,v,scale in [(.18,.43,.13),(.41,.28,.15),(.58,.15,.14)]:
        polygon(pen,coords([(u,v+.09),(u+.02,v+.03),(u+scale*.65,v),
                            (u+scale,v+.01),(u+scale*.77,v+.055),(u+.04,v+.1)]),light)


def broad_leaf(pen, start, end, radius, colors):
    dx,dy=end[0]-start[0],end[1]-start[1]
    length=hypot(dx,dy)
    nx,ny=-dy/length,dx/length
    def edge(t,r):
        return (start[0]+dx*t+nx*r,start[1]+dy*t+ny*r)
    upper=[start,edge(.25,-radius*.76),edge(.61,-radius),edge(.85,-radius*.60),end]
    lower=[edge(.77,radius*.70),edge(.43,radius),edge(.15,radius*.48)]
    polygon(pen,upper+lower,colors[1],colors[0])
    pen.line([point(*p) for p in [edge(.18,-.4),edge(.52,-radius*.5),edge(.79,-radius*.3)]],fill=colors[2])


MOSS = ("#4f6452","#627960","#819476","#a3b085")
SHADE = ("#4d6358","#617d6b","#7f9780","#96a988")
WARM = ("#536951","#6f8665","#91a279","#b2bc8d")
BARK = ("#765e52","#a57966","#bd9278")
BACK_ROOT = ("#756459","#917668","#a68a73")
PROP_ROOT = ("#8b6556","#b27c65","#d49a78")


def root_frame(pen, cx, top, floor, spread):
    def limb(stations, material):
        branch(pen,[(cx+x*spread,top+y*(floor-top),r*spread) for x,y,r in stations],*material)
    # Roots behind the trunk first. Varying heights leave gaps against the shore.
    limb([(-1,.36,4),(-13,.50,3),(-17,.69,2.7),(-19,.86,1.7)],BACK_ROOT)
    limb([(2,.42,4),(13,.49,3),(19,.59,2.7),(23,.84,1.8)],BACK_ROOT)
    limb([(-25,0,2),(-20,.16,3),(-12,.26,4),(-3,.29,5),(2,.39,5)],BARK)
    limb([(25,.07,2.8),(17,.22,3.3),(9,.24,4),(2,.34,5),(-3,.43,5)],BARK)
    limb([(2,-.14,5),(5,.09,4),(3,.24,5),(-3,.39,5),(-2,.50,4)],BARK)
    limb([(-3,.39,4),(-7,.48,4),(-20,.57,3.6),(-29,.68,2.7),
          (-33,.82,2),(-34,.97,1.3)],PROP_ROOT)
    limb([(-19,.56,2.2),(-16,.67,1.8),(-17,.88,1.2)],PROP_ROOT)
    limb([(-2,.44,4),(5,.50,4),(17,.54,3.7),(25,.65,3),
          (31,.79,2),(32,.92,1.7)],PROP_ROOT)
    limb([(6,.51,3),(-1,.60,3.6),(-7,.75,2.7),(-9,.91,2),(-9,1,1.4)],PROP_ROOT)
    limb([(17,.53,2),(16,.65,1.8),(18,.84,1.4)],BARK)


def mangrove(edge=False):
    size = (152,78) if edge else (124,94)
    body = Image.new("RGBA",size)
    pen = ImageDraw.Draw(body)
    crown = Image.new("RGBA",size)
    paint = ImageDraw.Draw(crown)
    if edge:
        root_frame(pen,48,24,74,.92)
        root_frame(pen,101,38,72,.70)
        clumps = [(23,8,65,35,SHADE),(71,18,44,29,MOSS),(3,18,52,33,SHADE),
                  (31,3,55,35,WARM),(58,14,48,30,MOSS),(105,25,44,30,MOSS),
                  (8,20,36,26,MOSS),(83,19,47,30,WARM),(41,18,34,24,MOSS)]
        twigs = [(28,29),(58,12),(118,31)]
        name, foot, hub = "mangrove_edge",(76,73),(76,24)
    else:
        root_frame(pen,63,30,89,1.17)
        clumps = [(23,12,66,36,SHADE),(5,23,47,32,MOSS),(65,12,46,37,MOSS),
                  (31,3,58,39,WARM),(89,28,31,25,SHADE),(8,30,37,27,SHADE),
                  (61,21,47,29,MOSS),(34,22,40,27,WARM)]
        twigs = [(23,38),(57,14),(85,29)]
        name, foot, hub = "red_mangrove",(62,87),(62,28)
    for clump in clumps:
        foliage(paint,*clump)
    for x,y in twigs:
        for dx,dy,r in [(-7,2,2.3),(-4,-5,2.0),(4,-6,2.1),(8,-1,2.5)]:
            broad_leaf(paint,(x,y),(x+dx,y+dy),r,("#718568","#9eae80","#b4c193"))
    body.alpha_composite(crown)
    return save_plant("red_mangrove",name,body,crown,foot,hub,0.52)


def seedling():
    body = Image.new("RGBA",(28,32))
    pen = ImageDraw.Draw(body)
    branch(pen,[(13,29,1.4),(14,24,1.7),(14,18,1.5),(16,12,1.2)],
           "#7c6d54","#ac916b","#c4aa7d")
    pen.line([(14,26),(11,28),(10,30)],fill="#896d56")
    pen.line([(14,27),(16,28),(17,30)],fill="#896d56")
    crown = Image.new("RGBA",body.size)
    paint = ImageDraw.Draw(crown)
    for end,r,colors in [((10,5),2.1,SHADE),((18,2),2.2,WARM),
                         ((4,9),3.1,WARM),((24,6),3,MOSS)]:
        broad_leaf(paint,(16,13),end,r,(colors[0],colors[2],colors[3]))
    body.alpha_composite(crown)
    return save_plant("red_mangrove","mangrove_seedling",body,crown,(14,29),(16,12),0.50)


if __name__ == "__main__":
    for label, offset in [("RoyalPalm",royal()),("SawPalmetto",palmetto()),
                          ("RedMangrove",mangrove()),("MangroveEdge",mangrove(True)),
                          ("MangroveSeedling",seedling())]:
        print(f"{label} shadow offset: {offset}")
