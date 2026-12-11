"""Three scored loaves tucked behind the near slat of a linen-lined basket."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (40, 23))
d = ImageDraw.Draw(image)
wood, edge, cloth = "#b58a65", "#78614f", "#f0ddbc"
d.polygon([(0,13),(3,6),(35,6),(39,12),(37,21),(3,21)], wood, outline=edge)
d.polygon([(2,13),(4,7),(34,7),(37,12),(33,17),(6,17)], cloth, outline="#ab9378")
# The long axis runs from the near-left tip to the far-right shoulder.
image.save(Path(__file__).with_name("loaf_basket.png"))
loaf=Image.new("RGBA",(19,16))
d=ImageDraw.Draw(loaf)
x,y=0,0
contour=[(0,11),(2,8),(10,2),(14,0),(16,0),(18,2),(18,5),(15,8),(6,14),(2,15),(0,14)]
d.polygon([(x+u,y+v) for u,v in contour], "#c18a50", outline="#946b47")
d.polygon([(x+1,y+11),(x+5,y+7),(x+14,y+1),(x+16,y+1),(x+17,y+3),
           (x+14,y+6),(x+5,y+12),(x+2,y+13)], "#e4b66f")
for u,v in ((7,7),(12,4)):
    d.line((x+u,y+v,x+u+1,y+v+2), "#b8824b")
    d.point((x+u+1,y+v), "#f3d29a")
loaf.save(Path(__file__).with_name("scored_loaf.png"))
image=Image.new("RGBA",(40,23))
d=ImageDraw.Draw(image)
d.polygon([(0,14),(39,14),(37,21),(35,22),(4,22),(2,20)], wood, outline=edge)
d.line((2,15,37,15), "#e6c293")
d.line((3,18,36,18), "#967253")
for x in (7,30):
    d.rectangle((x,16,x+1,20), "#cbad84")
d.polygon([(2,13),(11,13),(7,19),(4,18)], cloth, outline="#b09a7e")
d.line((4,14,8,14), "#f9ead2")
image.save(Path(__file__).with_name("loaf_basket_lip.png"))
