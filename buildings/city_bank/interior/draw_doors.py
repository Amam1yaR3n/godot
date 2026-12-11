"""Hinged vault and street entrance doors at native resolution."""
from math import cos, sin, radians, pi
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
STEEL, EDGE, LIGHT, MID = "#657881", "#353e48", "#adb6af", "#455864"
GOLD, GLINT, BRONZE = "#b19159", "#e2c690", "#70573c"


LEAF_WIDTH, LEAF_HEIGHT = 100, 65
SWING_MARGIN = 60
# The hinge runs through the slab, with more steel behind its decorated face.
REAR, FRONT = -14, 6


def vault_front():
    face = Image.new("RGBA", (LEAF_WIDTH, LEAF_HEIGHT))
    d = ImageDraw.Draw(face)
    d.rectangle((0,0,99,64), STEEL, EDGE)
    d.line((2,1,97,1), LIGHT)
    d.polygon([(8,8),(13,4),(86,4),(93,9),(93,54),(87,59),(8,59)], "#72858b", MID)
    d.rectangle((10,31,92,35), "#586d75", MID)
    for x in (14,86):
        for y in (9,54):
            d.ellipse((x-2,y-2,x+2,y+2), LIGHT, MID)
    for y in (9,44):
        d.rectangle((0,y,8,y+12), "#879499", EDGE)
        d.line((1,y+2,6,y+2), LIGHT)

    wheel = Image.new("RGBA", face.size)
    d = ImageDraw.Draw(wheel)
    cx, cy = 50, 30
    for rx,ry,fill,edge in ((24,23,MID,EDGE),(21,20,GOLD,BRONZE),(16,15,STEEL,BRONZE)):
        d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill,edge)
    for j in range(5):
        angle = 2*pi*j/5 + pi/2
        x,y = round(cx+16*cos(angle)), round(cy-15*sin(angle))
        d.line((cx,cy,x,y),BRONZE,4)
        d.line((cx,cy-1,x,y-1),GOLD,2)
    d.ellipse((cx-6,cy-6,cx+6,cy+6),GOLD,EDGE)
    d.ellipse((cx-3,cy-3,cx+3,cy+3),GLINT,BRONZE)
    return face, wheel


def vault_surround():
    surround = Image.new("RGBA", (146,100))
    d = ImageDraw.Draw(surround)
    for x in (2,123):
        d.rectangle((x,9,x+20,92),MID,EDGE)
        d.rectangle((x+3,12,x+12,89),STEEL,EDGE)
        d.line((x+4,14,x+4,85),LIGHT)
        for y in (24,77):
            d.rectangle((x+15,y,x+17,y+2),LIGHT,EDGE)
    d.polygon([(0,9),(4,1),(141,1),(145,9),(143,18),(2,18)],MID,EDGE)
    d.rectangle((6,3,139,7),"#89969a",EDGE)
    d.line((8,4,137,4),LIGHT)
    for x in (8,71,135):
        d.rectangle((x,11,x+2,13),STEEL,EDGE)
    return surround


def vault_pose(angle, face, wheel, surround):
    frame = Image.new("RGBA", (146, 100 + SWING_MARGIN))
    pen = ImageDraw.Draw(frame)
    pen.polygon([(4,148),(141,148),(145,158),(0,158)], "#858f8b", EDGE)
    pen.line((4,156,141,156), LIGHT)
    c, s = cos(angle), sin(angle)

    # u runs along the door, depth from back to front, z down its height.
    def point(u, depth, z=0):
        return (round(23 + u*c + depth*s),
                round(SWING_MARGIN + 21 + .60*(depth*c - u*s) + z))

    def top(back, front, fill, edge=None):
        pen.polygon([point(0,back), point(99,back), point(99,front),
                     point(0,front)], fill, edge)

    def heel(back, front, z1, z2, fill):
        pen.polygon([point(0,back,z1), point(0,front,z1), point(0,front,z2),
                     point(0,back,z2)], fill)

    def project_face(image, depth):
        x = 23 + depth*s
        y = SWING_MARGIN + 21 + .60*depth*c
        shear = .60*s/c
        # Sample the decorated face on the same plane as its pixel outline.
        inverse = (1/c, 0, .5-(x+.5)/c, shear, 1, -y-(x+.5)*shear)
        frame.alpha_composite(image.transform(frame.size, Image.Transform.AFFINE, inverse,
                                               resample=Image.Resampling.NEAREST))

    # The visible short end is nearest the hinge as the door swings inward.
    heel(REAR, FRONT, 0, 64, EDGE)
    heel(REAR+1, FRONT-1, 1, 63, "#526672")
    heel(REAR+4, FRONT-4, 2, 62, "#657985")
    for z in (14,48):
        heel(REAR+4, FRONT-4, z, z+4, "#425560")
        heel(REAR+5, FRONT-5, z, z+1, "#819397")
    top(REAR, FRONT, "#8b9b9e", EDGE)
    top(REAR+2, REAR+4, "#6a7f85")
    top(FRONT-4, FRONT-2, "#b1bab3")
    pen.polygon([point(0,FRONT),point(99,FRONT),point(99,FRONT,64),
                 point(0,FRONT,64)], STEEL, EDGE)
    project_face(face, FRONT)
    for depth in range(FRONT, FRONT+4):
        project_face(wheel, depth)
    frame.alpha_composite(surround, (0, SWING_MARGIN))
    return frame


def vault():
    face, wheel = vault_front()
    surround = vault_surround()
    atlas = Image.new("RGBA", (146*9, 100+SWING_MARGIN))
    for i in range(9):
        pose = vault_pose(radians(87*i/8), face, wheel, surround)
        atlas.paste(pose, (146*i, 0))
        if i == 0:
            pose.crop((0, SWING_MARGIN, 146, pose.height)).save(HERE/"vault_door.png")
    atlas.save(HERE/"vault_swing.png")


def entrance():
    w,h=102,84
    frame=Image.new("RGBA",(w,h));d=ImageDraw.Draw(frame)
    for x in (0,88):
        d.rectangle((x+1,24,x+12,81),"#b99e7b","#594c40")
        d.rectangle((x+4,29,x+9,70),"#e0c6a2","#a78d72")
        d.rectangle((x,70,x+13,82),"#aa917b","#594c40")
        d.rectangle((x,21,x+13,28),"#e4c9a0","#79624e")
    d.pieslice((7,1,94,48),180,360,"#dbc19b","#655545")
    d.pieslice((14,7,87,43),180,360,BRONZE,EDGE)
    d.pieslice((19,10,82,39),180,360,"#617985",EDGE)
    for end in ((22,17),(38,11),(51,9),(63,11),(79,18)):
        d.line(((51,24),end),BRONZE,2)
    d.rectangle((9,23,92,28),GOLD,BRONZE)
    frame.save(HERE/"entry_frame.png")
    atlas=Image.new("RGBA",(w*7,h))
    # Feet are four pixels north of the sort origin. The last indoor row is
    # y=511, so trim both leaves' cast to the threshold, including when open.
    shadow_atlas=Image.new("RGBA",(120*7,20))
    for i in range(7):
        leaf=Image.new("RGBA",(w,h));p=ImageDraw.Draw(leaf)
        shade=Image.new("RGBA",(120,20))
        sd=ImageDraw.Draw(shade)
        a=radians(86*i/6)
        for hinge,sgn in ((13,1),(88,-1)):
            def pt(u,z):
                return round(hinge+sgn*u*cos(a)),round(80-z-0.5*u*sin(a))
            def panel(l,b,r,t,c,edge):
                p.polygon([pt(l,b),pt(r,b),pt(r,t),pt(l,t)],c,edge)
            for dx,dy,alpha in ((18,13,34),(15,11,55),(12,9,78)):
                foot_x,foot_y=pt(37,0)
                tip=(foot_x,foot_y-61)
                sd.polygon([(hinge,19),tip,(tip[0]+dx,tip[1]+dy),(hinge+dx,19+dy)],
                           fill=(81,69,82,alpha))
            panel(0,0,37,51,"#896b49","#514436")
            panel(3,4,34,17,"#68583e",BRONZE);panel(3,22,34,47,"#5b5945",BRONZE)
            panel(5,24,32,45,"#64634c","#514b39");panel(4,18,34,21,GOLD,BRONZE)
            panel(29,19,32,25,GLINT,BRONZE)
        atlas.alpha_composite(leaf,(w*i,0))
        shadow_atlas.paste(shade,(120*i,0))
    atlas.save(HERE/"entry_leaf.png")
    shadow_atlas.save(HERE/"entry_shadow.png")


if __name__ == "__main__":
    entrance()
    vault()
