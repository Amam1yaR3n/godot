"""Stationary checkout belt, reader window and bagging counter at native scale."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA",(131,33))
d = ImageDraw.Draw(image)
rim, metal, light = "#6f796f", "#abb4a6", "#d9dbca"
d.rounded_rectangle((3,13,128,32),2,fill="#9fa290",outline=rim)
d.rounded_rectangle((1,9,129,28),2,fill="#d7cdb4",outline="#8d8978")
d.rectangle((3,18,127,22),fill="#7e9581")
d.line((4,19,126,19),fill="#a0b29a")
d.line((5,29,125,29),fill="#b1af98")
d.line((92,15,92,28),fill="#969b8c")
d.rounded_rectangle((0,0,130,15),3,fill=metal,outline=rim)
d.rounded_rectangle((2,1,128,11),2,fill="#dbd2be",outline="#a5a794")
d.rounded_rectangle((2,1,88,12),2,fill="#919b92",outline=rim)
d.rounded_rectangle((4,3,86,10),1,fill="#6e736d",outline="#58615c")
d.line((8,4,82,4),fill="#82867c")
for x in (5,84):
    d.line((x,4,x,9),fill="#c6c9b9")
for x in (25,62):
    d.line((x,4,x-1,9),fill="#616963")
d.rectangle((90,3,96,10),fill="#586c65",outline=rim)
d.line((91,7,94,4),fill="#b3c5b3")
d.line((93,8,95,6),fill="#81998c")
d.line((3,13,127,13),fill=light)
d.line((99,3,125,3),fill="#eee2ca")
image.save(Path(__file__).with_name("conveyor_checkout.png"))
