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
# The fixed side well sits behind the drinks. Its lip goes on last.
d.rounded_rectangle((27, 11, 37, 31), 2, fill="#8b9181", outline=DARK)
d.rounded_rectangle((28, 12, 36, 28), 2, fill="#686e62", outline=RIM)
img.save(HERE / "soda_fountain.png")

cup, p = canvas(15, 16)
p.polygon([(0,3),(14,3),(12,13),(11,15),(4,15),(3,13)],
          "#edceac", outline="#a4866e")
p.polygon([(2,5),(13,5),(12,9),(3,10)], RED)
p.line((4,7,8,7), "#df927b")
p.ellipse((0,0,14,5), PAPER, outline="#967e68")
p.ellipse((2,1,12,3), "#c8ad8e")
p.line((4,1,10,1), "#b4977c")
cup.save(HERE / "fountain_cup.png")
# The receiving cup hides the inserted cup below the front half of its rim.
p.rectangle((0, 0, 14, 2), fill=(0, 0, 0, 0))
p.pieslice((0, 0, 14, 5), 0, 180, fill=(0, 0, 0, 0))
p.arc((0,0,14,5), 0, 180, fill="#a4866e", width=2)
p.arc((1,0,13,4), 0, 180, fill=PAPER)
cup.save(HERE / "fountain_cup_nested.png")

lip, p = canvas(11, 9)
p.rounded_rectangle((0, 0, 10, 8), 2, fill=STEEL, outline=DARK)
p.line((1,1,9,1), "#d6d3be")
p.line((2,6,8,6), RIM)
lip.save(HERE / "cup_sleeve.png")

panel,p = canvas(23, 6)
p.rectangle((0,0,22,5),PAPER)
for x,color in ((3,WINE),(11,"#d29154"),(19,"#8a9e77")):
    p.ellipse((x-2,0,x+1,3),color)
    p.line((x-2,5,x+2,5),color)
panel.save(HERE / "soda_panel.png")
