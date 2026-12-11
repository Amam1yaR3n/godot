"""Two bentwood chairs around a shaded cabaret lamp."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def chair(d,x,y,back_front):
    wood,edge="#9a7157","#574742"
    for dx in (-6,1,6):
        d.line((x+dx,y+1,x+dx+(1 if dx>=0 else -1),y+9),fill=edge,width=2)
    def back():
        d.arc((x-7,y-16,x+7,y-4),181,359,fill=edge,width=3)
        d.arc((x-6,y-15,x+6,y-5),191,315,fill="#ba9673")
        d.line((x-7,y-10,x-5,y+1),fill=wood,width=2)
        d.line((x+7,y-10,x+5,y+1),fill=wood,width=2)
        d.line((x+2,y-14,x,y-1),fill=edge,width=2)
    if not back_front:
        back()
    d.ellipse((x-7,y-3,x+7,y+3),fill="#86967e",outline=edge)
    if back_front:
        back()


def draw():
    im=Image.new("RGBA",(56,43))
    d=ImageDraw.Draw(im)
    for front, filename in ((False,"cabaret_far_chair.png"),(True,"cabaret_near_chair.png")):
        seat=Image.new("RGBA",(17,26))
        chair(ImageDraw.Draw(seat),8,16,front)
        seat.save(HERE/filename)
    d.ellipse((20,31,35,36),fill="#bd9a68",outline="#8a765d")
    d.rectangle((26,18,29,32),fill="#c9a571",outline="#8a765d")
    d.ellipse((13,12,42,25),fill="#ac8269",outline="#775e52")
    d.ellipse((13,10,42,22),fill="#ae8870",outline="#836956")
    d.arc((15,12,40,21),20,155,fill="#d4ac81")
    im.save(HERE/"cabaret_table.png")
    lamp=Image.new("RGBA",(56,43))
    d=ImageDraw.Draw(lamp)
    d.ellipse((25,12,31,15),fill="#cfaa70",outline="#8e745c")
    d.line((28,8,28,12),fill="#af8b62",width=2)
    d.pieslice((22,0,34,15),180,360,fill="#d19b84",outline="#9c7166")
    d.line((23,8,33,8),fill="#c4a079")
    d.point((26,3),fill="#e7b79a")
    lamp.crop((22,0,35,16)).save(HERE/"cabaret_lamp.png")


if __name__=="__main__":
    draw()
