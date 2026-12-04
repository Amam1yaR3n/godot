from service_pixels import canvas, HERE, STEEL, RIM, DARK

img, d = canvas(59, 17)
d.polygon([(0,11),(3,5),(55,5),(58,11),(58,16),(0,16)],STEEL,outline=DARK)
d.line((3,6,54,6), "#dbd9c5")
for x in (4,24):
    d.polygon([(x,11),(x+2,6),(x+16,6),(x+17,11)],"#a69b80",outline="#70766b")
    d.rectangle((x+3,8,x+15,10), "#938468")
    for u in (4,8,12):
        d.line((x+u,8,x+u+1,9), "#b7b29b")
    d.line((x+2,11,x+16,11), "#d6d3bc")
    d.line((x+8,6,x+11,2),STEEL,width=2)
    d.line((x+10,3,x+13,0),"#434b45",width=3)
    d.line((x+11,2,x+13,0),"#787e71")
for x in (45,49,53):
    d.line((x,7,x+1,10), RIM)
d.line((1,12,57,12), "#e0ddc8")
d.rectangle((2,14,56,15), "#9fa497")
img.save(HERE / "twin_fryer.png")
