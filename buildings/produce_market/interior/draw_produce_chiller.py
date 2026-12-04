"""Native open-front display with two shallow shelves and an enamel header."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
image = Image.new("RGBA",(65,56))
d = ImageDraw.Draw(image)
EDGE, STEEL, FOLD = "#506662", "#b8bbb0", "#85958c"
d.rounded_rectangle((1,2,63,54), 2, fill=STEEL, outline=EDGE)
for x in (4,55):
    d.rectangle((x,54,x+5,55), fill=EDGE)
d.rectangle((3,6,61,45), fill="#9daaa0", outline="#73847b")
d.line((5,8,59,8),fill="#c4c8b8")
for top in (21,40):
    d.polygon([(5,top),(59,top),(61,top+3),(3,top+3)], fill="#d1d0bc", outline=FOLD)
    d.rectangle((2,top+3,62,top+5), fill="#a6b6a7", outline="#6b8077")
    d.line((4,top+3,60,top+3), fill="#d6d7c4")
for x in (0,61):
    d.rectangle((x,5,x+3,46), fill="#789489", outline=EDGE)
    d.line((x+1,7,x+1,44),fill="#a3b5a6")
d.rounded_rectangle((0,0,64,6),2,fill="#85a197",outline=EDGE)
d.line((3,1,61,1),fill="#bdcaba")
d.line((2,5,62,5),fill="#69867d")
d.rectangle((2,46,62,53),fill="#b6b9ab",outline="#7b8980")
for x in (8,25,42):
    for y in (48,50):
        d.line((x,y,x+12,y),fill="#63786f")
    d.line((x,51,x+12,51),fill="#c9cbb9")
image.save(HERE/"produce_chiller.png")
