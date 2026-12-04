from service_pixels import canvas, HERE, RED, WINE, STEEL, RIM, DARK, CREAM, PAPER

img,d = canvas(38, 36)
d.rounded_rectangle((1,5,36,34),2,fill=STEEL,outline=DARK)
d.rectangle((3,16,27,30), "#626a61", outline=RIM)
d.polygon([(0,5),(3,0),(25,0),(28,4),(28,16),(0,16)],STEEL,outline=DARK)
d.line((4,1,24,1),"#d5d3be")
d.rectangle((0,4,28,7),RED,outline=WINE)
d.rectangle((2,7,26,15),CREAM,outline=RIM)
for x in (6,14,22):
    d.rectangle((x-2,16,x+2,18),STEEL,outline=RIM)
    d.line((x,18,x,20),"#ccd0b9",width=2)
d.rounded_rectangle((0,29,36,34),2,fill=STEEL,outline=DARK)
d.rectangle((3,27,26,30), "#a6ab9b", outline=RIM)
for x in (5,9,13,17,21):
    d.line((x,28,x+1,29), "#768071")
d.line((2,32,33,32),"#d3d0bc")
# Stack of nested paper cups in a fixed side sleeve.
d.rounded_rectangle((28,12,37,30),2,fill=RIM,outline=DARK)
for y in (22,20,18,16,14):
    d.rectangle((30,y,35,y+2), CREAM)
    d.line((30,y,35,y),PAPER)
d.polygon([(29,8),(36,8),(35,15),(30,15)],PAPER,outline="#a99278")
d.line((30,10,35,10),RED,width=2)
d.line((30,29,35,29),STEEL)
img.save(HERE / "soda_fountain.png")

panel,p = canvas(23, 6)
p.rectangle((0,0,22,5),PAPER)
for x,color in ((3,WINE),(11,"#d29154"),(19,"#8a9e77")):
    p.ellipse((x-2,0,x+1,3),color)
    p.line((x-2,5,x+2,5),color)
panel.save(HERE / "soda_panel.png")
