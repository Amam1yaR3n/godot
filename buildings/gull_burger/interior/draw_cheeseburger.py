"""GULL BURGER signature cheeseburger, at tray scale."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
im = Image.new("RGBA",(21,16))
d = ImageDraw.Draw(im)
d.rounded_rectangle((1,10,19,15),2,fill="#d59b60",outline="#966747")
d.line((4,14,13,14),fill="#eaba78")
d.rounded_rectangle((0,8,20,13),2,fill="#78503d",outline="#5e4035")
d.line((2,10,6,10),fill="#996b50")
d.line((14,11,17,10),fill="#98694d")
d.polygon([(1,8),(4,6),(17,6),(20,8),(19,10),(16,9),(13,10),
           (10,13),(6,10),(3,9),(0,10)],fill="#e6af56",outline="#a9773e")
d.line((6,9,10,11),fill="#f3c976")
for x in (2,12):
    d.ellipse((x,5,x+6,9),fill="#849256",outline="#596e43")
    d.line((x+2,8,x+4,8),fill="#a6ad70")
d.polygon([(0,6),(2,3),(5,1),(8,0),(13,0),(16,1),(19,3),(20,5),
           (20,7),(17,8),(4,8),(1,7)],fill="#d69b58",outline="#956443")
d.line([(2,4),(5,2),(8,1)],fill="#edbd79")
d.line([(2,6),(5,7),(16,7),(19,6)],fill="#c3864d")
for x,y in ((6,4),(10,2),(14,4)):
    d.line((x,y,x+1,y),fill="#fae1a3")
im.save(HERE/"gull_cheeseburger.png")
