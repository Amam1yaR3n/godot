"""Shipwright's bar counter with steam-bent planking and a brass footrail."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(122,39))
    d=ImageDraw.Draw(im)
    ink,navy,cedar="#615852","#68717d","#a98260"
    d.polygon([(1,6),(120,6),(117,23),(111,31),(100,35),(23,35),(12,32),
               (6,26),(3,19)],fill=navy,outline=ink)
    for y in (18,25,31):
        d.line([(5+(y-18)//2,y-5),(12+(y-18)//3,y-2),(24,y),(99,y),
                (109-(y-18)//5,y-2),(116-(y-18)//2,y-5)],fill="#565f70")
    for x,y in ((10,11),(36,15),(82,15),(109,11)):
        d.polygon([(x-2,y),(x+2,y),(x+1,y+16),(x-1,y+16)],
                  fill=cedar,outline="#7b6456")
        d.point((x,y+3),fill="#d2ad7e")
        d.line((x,y+17,x,y+21),fill="#876f57",width=2)
        d.line((x,y+20,x+1,y+20),fill="#d4ae73")
    points=[(1,3),(4,1),(9,3),(18,6),(27,7),(94,7),(106,5),(116,1),
            (120,2),(121,6),(117,10),(108,14),(100,16),(22,16),(13,14),(4,10),(0,6)]
    d.polygon(points,fill="#b9926a",outline=ink)
    d.line([(3,5),(11,9),(22,12),(99,12),(110,9),(119,5)],fill="#d2ad7d")
    d.line([(4,8),(16,13),(24,14),(97,14),(110,11),(116,9)],fill="#a47b5e")
    d.line([(8,25),(14,29),(25,31),(98,31),(109,28),(115,24)],fill="#8c7559",width=3)
    d.line([(8,24),(14,28),(25,30),(98,30),(109,27),(115,23)],fill="#d2af78")
    im.save(HERE/"hull_bar.png")


if __name__=="__main__":
    draw()
