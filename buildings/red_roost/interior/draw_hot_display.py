from service_pixels import canvas, HERE, STEEL, RIM, DARK, BRASS, BRASS_SHADE

img, d = canvas(82, 47)
for x in (3,75):
    d.rectangle((x,2,x+2,40), STEEL, outline=RIM)
    d.rectangle((x,43,x+3,46), DARK)
d.rounded_rectangle((2,0,79,4),1,fill=STEEL,outline=RIM)
d.line((4,1,76,1), "#d7d4bf")
d.polygon([(0,41),(3,37),(78,37),(81,41),(81,44),(79,45),(2,45),(0,44)], STEEL, outline=RIM)
d.rectangle((4,38,77,40), "#c8c7ad")
d.line((2,42,79,42), "#e2dcc3")
for x in (3,75):
    d.line((x,38,x+3,38), DARK)
img.save(HERE / "hot_display.png")

lamp, p = canvas(32, 23)
p.rounded_rectangle((13,0,18,4), 1, fill=BRASS, outline=BRASS_SHADE)
p.rectangle((14,3,17,8), fill=BRASS, outline=BRASS_SHADE)
p.rounded_rectangle((11,7,20,10), 2, fill="#be9863", outline="#90714e")
p.polygon([(1,18),(3,14),(9,10),(13,8),(18,8),(24,11),(28,14),(30,18),
           (29,20),(3,20)], fill="#caa16a", outline="#8d7151")
p.polygon([(4,17),(7,13),(12,10),(14,10),(10,14),(8,17)], "#e3c28b")
p.polygon([(23,12),(27,15),(29,18),(24,18)], "#b48c59")
p.ellipse((0,16,31,22), fill="#b78e60", outline="#886e50")
p.ellipse((2,17,29,20), fill="#edd5a2", outline="#c2a172")
p.line((11,18,19,18), "#fae7be")
lamp.save(HERE / "warming_lamp.png")
