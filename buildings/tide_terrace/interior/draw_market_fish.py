"""One baked whole fish, lemon and herbs on a blue-glazed plate."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(30,17))
d=ImageDraw.Draw(im)
d.ellipse((0,1,28,16),fill="#91b6b1",outline="#607f7a")
d.ellipse((2,2,26,14),fill="#bacdc0",outline="#81a39a")
d.arc((1,2,27,15),25,144,fill="#d8dcca")
d.polygon([(3,6),(4,3),(9,1),(10,2),(9,5),(6,7)],fill="#e4bf67",outline="#ad9257")
d.line((4,5,8,3),fill="#f2d990")
d.polygon([(3,9),(6,6),(10,5),(14,4),(19,5),(22,7),(24,7),(29,4),
           (28,8),(29,11),(24,10),(22,9),(18,12),(13,14),(8,13),(4,11)],
          fill="#ce9b69",outline="#896649")
d.line((7,11,11,12,15,12),fill="#e6bd8c")
d.line((6,7,8,8,7,10),fill="#a87b54")
d.point((5,8),fill="#725844")
for x,y in [(10,6),(14,5),(18,6)]:
    d.line((x,y,x+2,y+3),fill="#a6784d")
    d.point((x+1,y),fill="#e7c089")
d.line((16,2,22,5),fill="#6f8659")
d.line((19,2,20,4),fill="#8fa16a")
im.save(Path(__file__).with_name("market_fish.png"))
