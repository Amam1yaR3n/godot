"""Low stepped produce deck with a visible heel and two raised end cheeks."""
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parent
image = Image.new("RGBA",(128,44))
d = ImageDraw.Draw(image)
line, wood, light, dark = "#866f50", "#c6a375", "#e4c591", "#596e59"
d.rectangle((4,38,123,43),fill="#62785f",outline=dark)
d.rectangle((1,23,126,39),fill="#90a180",outline=dark)
for x in range(6,126,9):
    d.line((x,26,x,37),fill="#748969")
    d.line((x+1,26,x+1,36),fill="#a4b192")
d.line((3,38,124,38),fill="#829674")
d.polygon([(5,0),(122,0),(124,4),(125,13),(3,13),(3,4)],fill=wood,outline=line)
d.line((6,2,121,2),fill=light)
d.rectangle((4,9,123,13),fill="#ad8963",outline=line)
d.line((5,10,122,10),fill="#d5b281")
d.polygon([(4,13),(123,13),(127,21),(127,25),(0,25),(0,21)],fill=wood,outline=line)
d.line((4,14,123,14),fill="#d7b98b")
d.line((2,22,125,22),fill=light)
d.line((1,24,126,24),fill="#a88a62")
for left in (True,False):
    points=[(1,21),(3,13),(3,4),(5,1),(7,2),(6,12),(4,15),(3,21)]
    if not left: points=[(127-x,y) for x,y in points]
    d.polygon(points,fill="#d7b989",outline=line)
image.save(out/"produce_island.png")
