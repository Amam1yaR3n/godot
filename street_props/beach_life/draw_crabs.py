"""Native poses, drawn before arranging them in animation strips."""
from PIL import Image, ImageDraw
from pixel_drawing import ROOT


def crab_pose(step, peeking=False):
    art = Image.new('RGBA', (24, 15))
    d = ImageDraw.Draw(art)
    ink, shell, dark, light = '#885c4e', '#ce835e', '#ad684f', '#ecae79'
    if peeking:
        d.line((8,11,16,11), fill=ink)
        d.line((9,10,15,10), fill=shell)
        for x in (10,15):
            d.point((x,8), fill='#5b504c')
            d.point((x,9), fill=light)
        return art
    for side in (-1, 1):
        for leg in range(3):
            phase = (step + leg + (side == 1)) % 4
            knee = (12 + side*(7+leg), 6+leg)
            tip = (12 + side*(9+leg) + (0,1,0,-1)[phase], 8+leg+(phase == 2))
            d.line([(12+side*4,7),knee,tip], fill=ink)
            d.point(knee, fill=light)
    d.polygon([(5,7),(7,4),(10,3),(15,3),(18,5),(19,7),(16,9),(9,9)],
              fill=shell, outline=ink)
    d.line([(7,6),(9,4),(13,4)], fill=light)
    d.line((10,8,16,8), fill=dark)
    for x in (9,15):
        d.point((x,2), fill='#544d48')
        d.point((x,3), fill=light)
    for x,side in ((6,1),(18,-1)):
        y = 9 + (step % 3 == (1 if side == 1 else 2))
        d.line([(x+side,y-1),(x,y),(x,y+2),(x+side*2,y+3),(x+side*3,y+3)], fill=ink)
        d.line([(x,y),(x+side,y),(x+side*2,y+1),(x+side*3,y+1)], fill=shell)
        d.point((x+side,y+2), fill=light)
    return art


def sand_crab():
    sheet = Image.new('RGBA', (24*5,15))
    for i in range(5):
        sheet.paste(crab_pose(i, i==4), (24*i,0))
    sheet.save(ROOT/'sand_crab.png')


def crab_burrow():
    art = Image.new('RGBA', (23, 10))
    d = ImageDraw.Draw(art)
    d.ellipse((1,1,11,6), fill='#b29070')
    d.arc((1,1,11,6), 200, 294, fill='#e5bf94')
    d.ellipse((2,2,10,5), fill='#795e4b')
    d.line((4,2,8,2), fill='#6a5346')
    for x,y in [(12,5),(16,4),(15,7),(19,6),(21,3),(18,8)]:
        d.line((x,y,x+1,y), fill='#d3b48b')
        d.point((x+1,y+1), fill='#a9896c')
    art.save(ROOT/'crab_burrow.png')


def hermit_crab():
    sheet = Image.new('RGBA', (22*5,15))
    for frame in range(5):
        art = Image.new('RGBA',(22,15))
        d = ImageDraw.Draw(art)
        ink, plum, band, gleam = '#785c60', '#ae8388', '#d2a989', '#efd5aa'
        if frame:
            step = (0,0,1,0,-1)[frame]
            reach = 1 if frame==1 else 3
            d.line([(12,9),(14+reach,8),(15+reach,8)], fill='#ac7457', width=2)
            d.point((14+reach,7), fill='#564e48')
            d.line([(12,10),(11+step,12),(10+step,13)], fill='#98684f')
            d.line([(14,10),(15-step,12),(15-step,13)], fill='#c78658')
            d.line([(14+reach,9),(15+reach,10),(17+reach,10)], fill='#d98c61')
            d.point((16+reach,11), fill='#ae7052')
        d.polygon([(1,6),(4,4),(5,4),(7,2),(10,1),(13,1),(16,3),
                   (17,7),(15,8),(13,9),(11,12),(7,11),(4,9),(3,8),(1,8)],
                  fill=plum, outline=ink)
        d.line([(3,6),(4,5)], fill=band)
        d.line([(6,8),(7,5),(9,3),(11,2)], fill=gleam)
        d.line([(8,10),(10,7),(14,4),(15,3)], fill=band)
        d.line([(11,11),(13,8),(16,6)], fill=gleam)
        d.line([(12,11),(14,9),(16,8)], fill=ink)
        sheet.paste(art,(22*frame,0))
    sheet.save(ROOT/'hermit_crab.png')


if __name__ == '__main__':
    sand_crab()
    crab_burrow()
    hermit_crab()
