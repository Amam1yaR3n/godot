"""Three angular basalt blocks embedded in a coastal verge."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette

HERE=Path(__file__).resolve().parent
SIZE=(62,33)
EDGE="#525c63"


def block(d,outline,crown,cut,top,face):
    d.polygon(outline,fill=face)
    d.polygon(cut,fill="#627079")
    d.polygon(crown,fill=top)
    d.line(outline+[outline[0]],fill="#6e7b82")


def draw():
    im=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(im)
    block(d,[(2,21),(8,11),(14,6),(19,7),(22,15),(18,22),(9,25),(3,24)],
          [(2,21),(8,11),(14,6),(19,7),(16,13),(10,17)],
          [(16,13),(19,7),(22,15),(18,22),(11,24)],"#a3abb0","#849398")
    block(d,[(17,18),(20,9),(28,4),(40,2),(49,5),(53,8),(57,17),
             (54,23),(47,26),(31,26),(22,23)],
          [(18,15),(20,9),(28,4),(40,2),(48,5),(52,8),(45,13),(31,15),(25,12)],
          [(45,13),(53,8),(57,17),(54,23),(46,25),(48,20)],"#a2aab0","#7a8791")
    d.line([(44,5),(41,6),(39,9),(35,10),(33,13)],fill="#c0c2bd")
    d.line((21,15,25,12),fill="#8d9b9e")
    block(d,[(13,25),(16,20),(24,17),(32,17),(38,21),(38,26),(33,29),(20,29),(14,28)],
          [(13,25),(16,20),(24,17),(32,17),(34,20),(26,23),(20,23)],
          [(33,20),(38,21),(38,26),(33,29),(29,29)],"#acb3b3","#85939a")
    ink_silhouette(im, EDGE)
    im.save(HERE/"sprite.png")
    sh=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(sh)
    d.polygon([(4,24),(13,19),(29,17),(52,17),(61,23),(56,27),(34,31),(19,31)],
              fill=(64,62,54,50))
    sh.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
