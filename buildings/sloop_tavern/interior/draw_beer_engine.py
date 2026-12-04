"""Two brass ale pumps with different wood pull handles."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(29,29))
    d=ImageDraw.Draw(im)
    ink,brass,light="#826c51","#c19c65","#ead09a"
    d.rounded_rectangle((2,23,26,28),2,fill=brass,outline=ink)
    d.line((4,24,24,24),fill=light)
    for x in (5,8,11,17,20,23):
        d.point((x,25),fill=ink)
        d.point((x,26),fill="#9e8059")
    d.rectangle((12,15,16,24),fill=brass,outline=ink)
    d.line((13,17,13,22),fill=light)
    d.rounded_rectangle((0,11,28,16),2,fill=brass,outline=ink)
    d.line((2,12,26,12),fill=light)
    for x,col,hi in ((7,"#985f58","#c18a77"),(21,"#637d70","#9cab8c")):
        d.polygon([(x-1,0),(x+1,0),(x+3,2),(x+3,4),(x+1,8),(x-1,8),
                   (x-3,4),(x-3,2)],fill=col,outline="#655a4e")
        d.line((x-1,2,x,1),fill=hi)
        d.rectangle((x-1,8,x+1,12),fill=brass,outline=ink)
        d.rounded_rectangle((x-2,14,x+2,18),1,fill=brass,outline=ink)
        d.rectangle((x-1,17,x+1,20),fill=brass,outline=ink)
        d.point((x,18),fill=light)
    im.save(HERE/"beer_engine.png")


if __name__=="__main__":
    draw()
