"""Native silhouette and overlapping foliage sprays for a columnar cypress."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (55, 85)
CROWN = [(17,2),(18,6),(20,10),(20,14),(22,16),(21,20),(24,23),
         (23,26),(25,30),(25,33),(27,36),(26,42),(28,43),(29,49),
         (28,52),(30,55),(30,62),(28,65),(27,68),(23,69),(21,72),
         (16,73),(12,71),(8,70),(7,67),(4,65),(3,60),(3,55),
         (5,51),(4,47),(5,43),(7,40),(6,36),(8,31),(8,28),
         (10,26),(10,21),(12,18),(12,15),(14,12),(14,8)]


def spray(d, x, y, w, h, color):
    d.polygon([(x,y),(x+w//3,y-h//2),(x+w,y-h),(x+w-1,y-h//2),
               (x+w-3,y-2),(x+w//2,y+2)],fill=color)


def draw():
    tree = Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(tree)
    d.polygon([(12,65),(22,65),(20,76),(22,78),(17,79),(12,78),(14,75)],
              fill="#96836d",outline="#655d50")
    d.line((16,70,16,76),fill="#ad987e")
    d.polygon(CROWN,fill="#526958",outline="#42594d")
    for args in [(8,67,12,23),(5,56,11,21),(8,43,10,21),(10,30,8,17),
                 (13,19,5,15),(15,69,12,18),(17,53,10,18),(15,38,8,17)]:
        spray(d,*args,"#6d8467")
    for args in [(6,56,6,13),(9,43,6,12),(11,27,5,11),(14,16,3,8),
                 (9,66,7,15)]:
        spray(d,*args,"#91a17a")
    tree.save(HERE/"sprite.png")
    shadow=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(shadow)
    d.polygon([(12,77),(18,73),(32,72),(47,76),(50,79),(39,82),(23,82)],
              fill=(66,70,57,52))
    d.ellipse((11,75,23,80),fill=(64,62,52,70))
    shadow.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
