"""Two bays of riveted flat-bar railing at native resolution."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
art = Image.new("RGBA", (84, 26))
d = ImageDraw.Draw(art)
ink = "#505b59"
zinc = "#9aa9a4"
edge = "#c0c8b9"
for left in (4, 37):
    right = left + 33
    d.line((left,5,right,16), fill="#65746f", width=2)
    d.line((left,16,right,5), fill=ink, width=2)
    d.line((left+1,15,right-1,5), fill=zinc)
    d.point((left+16,10), fill=edge)
for y in (4, 15):
    d.rectangle((4,y,70,y+2),fill=ink)
    d.line((4,y,70,y),fill=zinc)
for x in (4, 37, 70):
    d.rectangle((x-3,18,x+3,20), fill=ink)
    d.line((x-2,18,x+2,18),fill=zinc)
    d.rectangle((x-1,2,x+2,18),fill=ink)
    d.line((x,3,x,17),fill="#83938d")
    d.line((x-1,2,x+1,2), fill=edge)
    d.point((x,5),fill=edge)
art.save(HERE / "sprite.png")
shadow = Image.new("RGBA", art.size)
s = ImageDraw.Draw(shadow)
s.polygon([(2,20),(72,19),(82,22),(77,23),(11,23)],fill=(65,70,58,38))
shadow.save(HERE / "shadow.png")
