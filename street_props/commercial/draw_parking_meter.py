from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, TEAL, WOOD, DARK

p = Prop(38,51,(13,44))
d = p.d
p.panel((5,4,19,43),"#4b6176",3,"#a7adb1","#535e69")
p.panel((3,2,20,9),CREAM,3,PAPER,WOOD)
d.line((9,12,9,19),fill=PAPER,width=2)
d.line([(10,12),(14,12),(15,13),(15,15),(14,16),(10,16)],fill=PAPER,width=2)
d.polygon([(7,22),(17,22),(16,27),(6,27)],fill=SILVER,outline=INK)
d.line((9,24,14,24),fill=TEAL)
d.rectangle((8,30,16,32),fill=DARK)
d.rectangle((10,31,14,34),fill=CREAM)
d.rectangle((4,41,21,45),fill=STEEL,outline=INK)
p.save("ParkingPayStation",(14,7))
