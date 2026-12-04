from service_pixels import canvas, HERE, RED, WINE, PAPER, CREAM, STEEL, RIM, DARK

img,d = canvas(52, 44)
d.rectangle((3,38,48,43),RIM,outline=DARK)
d.rectangle((1,9,50,40),CREAM,outline="#8e7969")
d.rectangle((4,11,47,39),RED,outline=WINE)
d.rounded_rectangle((7,13,44,23),1,fill="#4e6359",outline="#454f48")
d.polygon([(8,15),(42,15),(43,20),(9,20)], "#718678")
d.line((9,21,42,21),"#9bb09b")
d.rectangle((6,25,45,38),CREAM,outline="#a5846c")
d.line((26,26,26,37),"#b4987b")
for x in (23,29):
    d.line((x,28,x,31),RIM)
d.polygon([(0,8),(3,0),(48,0),(51,8),(51,11),(0,11)],PAPER,outline="#947f6b")
d.polygon([(4,8),(6,2),(46,2),(47,8)],STEEL,outline=RIM)
d.line((2,10,49,10),CREAM)
img.save(HERE / "tray_return.png")
