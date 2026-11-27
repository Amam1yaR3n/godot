"""Shorebird poses in native pixels. The feet stay anchored across frames."""
from PIL import Image, ImageDraw
from pixel_drawing import ROOT


def sanderling_pose(frame):
    art = Image.new('RGBA',(22,17))
    d = ImageDraw.Draw(art)
    ink, toes = '#736c62', '#625b54'
    down = max(0,frame-4)
    tuck = 1 if frame in (2,4) else 0
    stride = (0,-2,0,2,0,0,0)[frame]
    for x, dx in ((9,stride),(13,-stride)):
        d.line([(x,11+tuck),(x,13),(x+dx,15),(x+dx+1,15)], fill=toes)
    d.polygon([(1,7+tuck),(4,7+tuck),(8,5+tuck),(13,5+tuck),(16,7+tuck),
               (16,10+tuck),(14,12+tuck),(10,13+tuck),(6,12+tuck),(3,10+tuck)],
              fill='#eee1cc', outline=ink)
    # Downward pecks pivot at the shoulder. The bill touches the sand in frame 6.
    x, y = 14+down, 4+tuck+down*3
    d.ellipse((x-3,y-3,x+3,y+3),fill='#eee1cc',outline=ink)
    d.line([(x-2,y-1),(x-1,y-2),(x+1,y-2)], fill='#c9baa4')
    d.point((x+1,y-1),fill='#514d49')
    d.line([(x+3,y),(x+5-down,y+down*2)],fill=toes)
    d.polygon([(1,7+tuck),(5,7+tuck),(8,5+tuck),(12,5+tuck),(13,7+tuck),
               (10,10+tuck),(6,11+tuck),(3,9+tuck)],fill='#bcafa0',outline=ink)
    d.line([(5,8+tuck),(9,6+tuck)], fill='#e1d6c0')
    d.line([(2,8+tuck),(5,10+tuck),(7,10+tuck)], fill='#817a73')
    return art


def sanderling():
    sheet = Image.new('RGBA',(22*7,17))
    for i in range(7):
        sheet.paste(sanderling_pose(i),(22*i,0))
    sheet.save(ROOT/'sanderling.png')


def gull_pose(frame, plumage, young=False):
    belly, shade, wing, wing_light, tip, bill, feet, ink = plumage
    art = Image.new('RGBA',(38,34))
    d = ImageDraw.Draw(art)
    spread = frame >= 3
    for x,dy in ((17,0),(21,1)):
        leg = [(x,24),(x-1,27),(x-1,30+dy),(x+2,30+dy)]
        if spread:
            leg = [(x,24),(x-2,26),(x-3,27),(x-1,27)]
        d.line(leg, fill=feet)
    if spread:
        d.polygon([(18,20),(20,11),(22,7),(27,4),(24,10),(23,17),(21,21)],
                  fill=shade, outline=ink)
    d.polygon([(5,21),(10,17),(18,14),(24,14),(27,17),(28,20),(26,24),
               (22,26),(16,26),(11,24),(7,24),(4,25),(3,24)], fill=belly, outline=ink)
    d.line([(11,23),(16,25),(21,25),(24,24)], fill=shade)
    # Neck is drawn before the near wing so the bill can tuck into its coverts.
    x,y = ((25,13),(20,14),(17,16),(25,14),(25,13),(25,14))[frame]
    if young:
        x -= 1
        y += 1
    d.ellipse((x-4,y-4,x+3,y+3), fill=belly, outline=ink)
    d.line([(x-2,y-2),(x,y-3),(x+1,y-3)], fill=wing_light)
    if frame in (1,2):
        d.point((x-2,y),fill=ink)
        d.line([(x-3,y+1),(x-6,y+3)],fill=bill,width=2)
        d.point((x-6,y+4),fill=ink)
    else:
        d.point((x+1,y-1),fill=ink)
        d.line([(x+3,y),(x+6,y),(x+8,y+1)],fill=bill,width=2)
        d.point((x+8,y+2),fill=ink)
    if spread:
        wing_outline = {
            3:[(20,19),(15,11),(9,7),(4,6),(7,10),(6,10),(10,15),(15,20)],
            4:[(21,18),(17,9),(12,4),(6,1),(8,5),(6,5),(10,11),(12,16),(16,20)],
            5:[(20,20),(15,17),(7,17),(2,18),(7,21),(5,21),(12,24),(18,23)]}[frame]
        d.polygon(wing_outline,fill=wing,outline=ink)
        ax,ay = wing_outline[3]
        d.line([(ax+2,ay+1),wing_outline[2],wing_outline[1]],fill=wing_light)
        d.line([wing_outline[3],wing_outline[4]],fill=tip)
    else:
        d.polygon([(2,22),(8,19),(13,16),(18,15),(21,17),(20,19),(16,21),(8,23)],
                  fill=wing,outline=ink)
        d.line([(8,20),(14,17),(17,16)],fill=wing_light)
        d.line([(3,22),(8,20),(8,22),(5,22)],fill=tip)
        d.point((6,21),fill=belly)
    if young:
        # Each fan has a dark centre and buff lower margin, including the open wing.
        fans = {
            3: [(8,9),(12,12),(15,15)], 4: [(10,6),(13,9),(15,13)],
            5: [(8,19),(12,20),(16,21)]}.get(frame, [(9,20),(13,18),(17,17),(15,20)])
        for fx,fy in fans:
            d.line([(fx,fy),(fx+2,fy-1)],fill='#8c7263')
            d.point((fx+1,fy+1),fill='#cfb9a0')
        d.point((x-1,y-2),fill='#ad9582')
        d.point((x-2,y),fill='#bba48c')
        d.point((23,22),fill='#baa18b')
    return art


ADULT = ('#eee4cf','#c9c4bb','#a2a5ab','#d5d6ce','#58595d','#cba459','#a17f73','#716d69')


def adult_gull():
    sheet = Image.new('RGBA',(38*6,34))
    for i in range(6):
        sheet.paste(gull_pose(i, ADULT),(38*i,0))
    sheet.save(ROOT/'adult_gull.png')


def young_gull():
    plumage = ('#e3cdb2','#c9b398','#aa9180','#d7be9f','#695d58',
               '#79665c','#9b7f71','#756557')
    sheet = Image.new('RGBA',(38*6,34))
    for i in range(6):
        sheet.paste(gull_pose(i, plumage, young=True),(38*i,0))
    sheet.save(ROOT/'young_gull.png')


def tern():
    sheet = Image.new('RGBA',(38*3,25))
    ink, grey, white, tip = '#696d73','#acb0bc','#f2e8d5','#777784'
    for frame in range(3):
        art = Image.new('RGBA',(38,25))
        d = ImageDraw.Draw(art)
        far = [[(15,12),(21,8),(27,3),(35,1),(30,5),(23,11),(20,13)],
               [(15,12),(20,8),(23,3),(29,0),(25,5),(23,12)],
               [(15,12),(20,10),(27,8),(33,8),(29,10),(22,13)]][frame]
        d.polygon(far,fill=grey,outline=ink)
        d.line([far[1],far[2],far[3]],fill=tip)
        d.polygon([(2,9),(10,11),(17,10),(23,8),(27,8),(29,10),(28,13),
                   (24,15),(17,16),(10,14),(2,17),(6,13)],fill=white,outline=ink)
        d.polygon([(22,9),(24,7),(27,7),(30,10),(27,11),(24,10)],fill='#56575d')
        d.point((27,9),fill='#e8ddd1')
        d.line([(29,10),(31,10),(35,11)],fill='#a16652')
        d.line((30,10,32,10),fill='#ce8262')
        near = [[(22,12),(17,18),(12,21),(4,24),(10,18),(14,14),(18,11)],
                [(22,13),(15,11),(9,7),(2,4),(6,9),(12,13),(17,15)],
                [(22,13),(17,21),(13,23),(8,24),(12,19),(14,15),(18,12)]][frame]
        d.polygon(near,fill=grey,outline=ink)
        d.line([near[2],near[3],near[4]],fill=tip)
        d.line([near[-1],near[-2],near[-3]],fill='#d0cfc9')
        sheet.paste(art,(38*frame,0))
    sheet.save(ROOT/'tern.png')


def tern_shadow():
    sheet = Image.new('RGBA',(24*3,11))
    color = (53,87,91,70)
    for frame,wing_tip in enumerate([(2,10),(4,2),(5,9)]):
        art = Image.new('RGBA',(24,11))
        d = ImageDraw.Draw(art)
        d.polygon([(1,4),(7,5),(12,4),(16,3),(19,4),(22,5),(16,6),
                   (10,7),(7,6),(1,7),(4,5)],fill=color)
        d.polygon([(9,5),(13,3),(20,0),(16,3),(14,5)],fill=color)
        d.polygon([(16,5),(12,7),wing_tip,(8,6),(10,5)],fill=color)
        sheet.paste(art,(24*frame,0))
    sheet.save(ROOT/'tern_shadow.png')


if __name__ == '__main__':
    sanderling()
    adult_gull()
    young_gull()
    tern()
    tern_shadow()
