from service_pixels import canvas, HERE, RED, WINE, PAPER, CREAM, GOLD, CRUST, TOAST

frame, d = canvas(78, 27)
d.rounded_rectangle((0,0,77,26),2,fill=WINE,outline="#754941")
d.rectangle((2,1,75,24),RED)
d.line((3,1,74,1),"#d58e76")
d.rectangle((2,3,75,24),CREAM,outline=WINE)
frame.save(HERE / "menu_board.png")

insert, d = canvas(72, 20)
d.rectangle((0,0,71,19), PAPER)
for x in (23,48):
    d.line((x,1,x,18), "#dfcbae")
# Flat printed silhouettes, with a single accent for the crisp coating.
d.line((4,15,11,10),TOAST,width=3)
d.line((4,14,11,9),CREAM,width=2)
d.polygon([(7,11),(9,7),(14,3),(17,3),(20,6),(20,9),(15,13),(10,14)],CRUST,outline=TOAST)
d.line((10,9,15,5), GOLD, width=2)
d.polygon([(28,7),(44,7),(42,16),(39,17),(31,16)],RED,outline=WINE)
d.polygon([(31,9),(41,9),(39,15),(33,15)],"#f3d9b2")
for x,y in ((29,5),(34,3),(38,4)):
    d.rounded_rectangle((x,y,x+5,y+4),2,fill=CRUST,outline=TOAST)
d.line((30,9,43,9), CREAM)
d.polygon([(33,11),(36,12),(39,10),(38,13),(36,14)],WINE)
d.line((56,5,57,1),RED)
d.polygon([(52,6),(61,6),(60,16),(54,16)],RED,outline=WINE)
d.rectangle((51,5,61,6),CREAM,outline=TOAST)
d.line((54,11,60,11),PAPER,width=2)
for x,y in ((61,7),(63,5),(65,7),(67,6)):
    d.line((x,y,x+1,12),CRUST,width=2)
    d.point((x,y), GOLD)
d.polygon([(60,10),(69,10),(68,16),(62,17)],RED,outline=WINE)
insert.save(HERE / "menu_insert.png")
