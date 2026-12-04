"""Seven native-size poses of SUNMART's inward-swinging glazed leaf."""
from math import cos, sin, radians
from pathlib import Path
from PIL import Image, ImageDraw


def draw():
    sheet = Image.new('RGBA',(24*7,42))
    for frame in range(7):
        art = Image.new('RGBA',(24,42))
        pen = ImageDraw.Draw(art)
        angle = radians(80*frame/6)
        def p(x,y):
            return 2+round(x*cos(angle)), 4+round(y-0.45*x*sin(angle))
        def panel(l,t,r,b,fill,edge):
            pen.polygon([p(l,t),p(r,t),p(r,b),p(l,b)],fill,edge)
        panel(0,0,20,36,'#b9b29c','#504f47')
        panel(2,2,18,30,'#7e9c96','#49645f')
        pen.line([p(3,9),p(9,3)],'#b4c9b9')
        pen.line([p(3,12),p(7,8)],'#9bb8aa')
        # Small card suspended by two strings, and the near jamb's pull.
        pen.line([p(6,15),p(10,11),p(14,15)],'#627771')
        panel(5,15,15,20,'#ebd4ac','#96795f')
        pen.line([p(7,17),p(13,17)],'#b76453')
        pen.line([p(16,23),p(16,28)],'#f5dfba',2)
        pen.line([p(17,23),p(17,28)],'#746f60')
        pen.line([p(2,34),p(18,34)],'#e7d3af')
        sheet.paste(art,(frame*24,0))
    sheet.save(Path(__file__).with_name('glass_leaf.png'))


if __name__=='__main__':
    draw()
