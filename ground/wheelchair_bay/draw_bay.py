"""Level park seat bay and an inset accessibility symbol at 32 native pixels."""
from pathlib import Path
from PIL import Image, ImageDraw

tile = Image.new("RGBA", (32,32))
d = ImageDraw.Draw(tile)
d.rectangle((1,2,30,31),fill="#acaa99")
d.rectangle((2,3,29,31),fill="#c7c1b1")
for x in (2,29):
    d.line((x,3,x,30),fill="#d7cdb9")
    for y in (11,21):
        d.point((x,y),fill="#ada795")
d.line((3,3,28,3),fill="#ded5c4")
ink = "#8e9489"
d.ellipse((14,8,17,11), fill=ink)
d.line([(15,13),(15,18),(20,18),(22,22),(24,22)],fill=ink,width=2)
d.line((15,15,19,15),fill=ink)
d.arc((9,15,19,24),25,290,fill=ink,width=2)
tile.save(Path(__file__).with_name("bay.png"))
