"""Two-seat enamel bench with perforated sheet and bent tube supports."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
art = Image.new("RGBA",(76,32))
d = ImageDraw.Draw(art)
ink = "#4f605a"
steel = "#9ca9a0"
for x in (6,57):
    d.line([(x+4,15),(x+4,21),(x+2,25),(x-1,25),(x-1,19)], fill=ink, width=2)
    d.line([(x,23),(x,24),(x+2,24)], fill=steel)
d.polygon([(6,4),(8,2),(56,2),(59,4),(59,13),(57,16),(8,16),(6,14)], fill="#77988a",outline=ink)
d.line((9,3,56,3),fill="#a7bba4")
d.line((8,13,57,13),fill="#658278")
for y, start in ((6,10),(9,12)):
    for x in range(start,57,5):
        d.point((x,y),fill=ink)
        d.point((x+1,y),fill=(0,0,0,0))
d.polygon([(8,14),(57,14),(61,17),(60,20),(5,20),(4,18)],fill="#89a99a",outline=ink)
d.line((6,18,59,18),fill="#afc0a8")
for x in range(11,56,5):
    d.point((x,16),fill="#688479")
for x in (4,59):
    d.line([(x+1,17),(x+1,11),(x+2,9),(x+4,9),(x+4,14)],fill=ink,width=2)
    d.line([(x+1,15),(x+1,11),(x+2,10),(x+3,10)],fill=steel)
art.save(HERE / "sprite.png")
shadow = Image.new("RGBA",art.size)
s = ImageDraw.Draw(shadow)
s.polygon([(5,24),(9,19),(61,18),(71,22),(70,25),(16,28)],fill=(68,72,59,47))
shadow.save(HERE / "shadow.png")
