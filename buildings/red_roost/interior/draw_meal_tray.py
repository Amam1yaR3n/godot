from service_pixels import canvas, HERE, RED, WINE, PAPER, CREAM, GOLD, CRUST, TOAST

empty, t = canvas(35, 12)
t.rounded_rectangle((0,1,34,11),3,fill=RED,outline=WINE)
t.rounded_rectangle((3,2,31,8),2,fill="#ac6052",outline="#9b584e")
t.line((4,10,30,10), "#d88c77")
for x in (1,33):
    t.line((x,5,x,6), "#865048")
empty.save(HERE / "empty_tray.png")

img,d = canvas(35, 22)
img.alpha_composite(empty, (0,10))
d.polygon([(4,13),(28,12),(31,16),(29,18),(4,18)],PAPER)
# Lidded drink sits behind the carton of fries.
d.line((26,5,27,0),WINE)
d.polygon([(21,6),(31,6),(29,14),(23,14)],RED,outline=WINE)
d.rectangle((23,9,29,11), PAPER)
d.rounded_rectangle((20,4,32,7),1,fill=PAPER,outline="#ae947b")
d.line((23,5,29,5), CREAM)
# Open carton lid, two pieces of chicken, then the nearer folded side.
d.polygon([(4,6),(16,6),(17,10),(4,12)], CREAM, outline="#a98969")
d.line((6,7,13,7), PAPER)
for x,y in ((5,10),(11,9)):
    d.rounded_rectangle((x,y,x+6,y+5),2,fill=CRUST,outline=TOAST)
    d.line((x+2,y+1,x+4,y+1), GOLD)
d.polygon([(3,13),(18,13),(16,18),(6,18)],PAPER,outline="#a37d65")
d.line((7,17,15,17),RED)
# Paper sleeve leaves the three uneven fry tips visible.
for x,y in ((19,8),(22,7),(25,9)):
    d.line((x,y,x+1,14),CRUST,width=2)
    d.line((x,y,x,y+2),GOLD)
d.polygon([(18,12),(27,12),(26,18),(20,18)], RED, outline=WINE)
d.line((20,13,25,13),CREAM)
img.save(HERE / "meal_tray.png")
