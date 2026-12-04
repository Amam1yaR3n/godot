"""Independent squeeze bottles and front/back layers of their table caddy."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def bottle(name, height, edge, plastic, lit):
    im = Image.new("RGBA",(8,height))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0,7,7,height-1),2,fill=plastic,outline=edge)
    d.rectangle((1,5,6,7),fill=plastic,outline=edge)
    d.line((2,6,5,6),fill=lit)
    d.polygon([(2,5),(3,0),(4,0),(5,5)],fill=plastic,outline=edge)
    d.line((1,9,1,height-4),fill=lit)
    im.save(HERE/(name+".png"))


bottle("ketchup",17,"#884e41","#bb6551","#d88970")
bottle("mustard",14,"#9d783f","#d3a54f","#efc774")
im=Image.new("RGBA",(21,8))
d=ImageDraw.Draw(im)
d.rounded_rectangle((0,0,20,7),1,fill="#bd9871",outline="#886a50")
d.rectangle((2,2,18,5),fill="#937557")
im.save(HERE/"caddy_base.png")
im=Image.new("RGBA",(21,8))
d=ImageDraw.Draw(im)
d.rounded_rectangle((0,4,20,7),1,fill="#be9167",outline="#8e6c52")
d.line((2,5,18,5),fill="#dcaf7e")
im.save(HERE/"caddy_lip.png")
