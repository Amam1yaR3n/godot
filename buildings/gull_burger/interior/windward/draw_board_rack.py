"""Two individually removable boards resting in the Windward Road floor rack."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent

def draw():
    image=Image.new("RGBA",(47,60))
    d=ImageDraw.Draw(image)
    wood, shadow, lip = "#b18a68","#796452","#d0ac83"
    d.rectangle((5,41,41,53),fill=wood,outline=shadow)
    d.rectangle((4,37,8,57),fill=wood,outline=shadow)
    d.rectangle((38,37,42,57),fill=wood,outline=shadow)
    d.line((6,38,6,52),fill=lip)
    image.save(HERE/"board_rack.png")
    image=Image.new("RGBA",(47,60))
    d=ImageDraw.Draw(image)
    # Foam longboard: continuous stepped rail, inset stringer and shoulder highlight.
    outline=[(13,3),(16,1),(19,1),(22,3),(24,7),(25,14),(25,33),(23,44),
             (22,48),(12,48),(9,40),(8,20),(9,11),(10,7)]
    d.polygon(outline,fill="#8ea99a",outline="#536d66")
    d.polygon([(21,5),(23,8),(24,15),(24,32),(22,44),(20,46),(21,32),(22,15)],fill="#749489")
    d.line([(10,22),(10,13),(12,8),(14,5)],fill="#b4c3ab")
    d.line((17,3,17,46),fill="#e8d6b1",width=2)
    image.save(HERE/"longboard.png")
    image=Image.new("RGBA",(47,60))
    d=ImageDraw.Draw(image)
    # The yellow swallowtail has a broad red band and a shallow V between its tips.
    d.polygon([(27,18),(29,16),(31,17),(33,20),(36,17),(38,16),(40,18),
               (41,24),(41,35),(39,43),(37,48),(30,48),(27,42),(26,34),(26,23)],
              fill="#dfb577",outline="#8f7456")
    d.line((28,23,28,34),fill="#ebca91")
    d.line([(39,21),(40,27),(40,34),(38,42)],fill="#c69c68")
    d.rectangle((27,26,40,29),fill="#ad6956")
    d.line((27,25,40,25),fill="#f0d6a4")
    image.save(HERE/"swallowtail.png")
    image=Image.new("RGBA",(47,60))
    d=ImageDraw.Draw(image)
    # The two cradle posts and front rail cross the boards. The feet flank an open gap.
    for x in (2,23,42):
        d.rectangle((x,40,x+2,50),fill=wood,outline=shadow)
        d.point((x+1,41),fill=lip)
    for x in (3,39):
        d.rectangle((x,50,x+5,58),fill=wood,outline=shadow)
        d.line((x+1,53,x+1,56),fill="#c49c75")
    d.rectangle((2,47,44,52),fill=wood,outline=shadow)
    d.line((3,48,43,48),fill=lip)
    d.line((4,51,42,51),fill="#a27b5f")
    for x in (5,41):
        d.point((x,50),fill="#756d60")
    image.save(HERE/"rack_front.png")

if __name__=="__main__":
    draw()
