from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, TEAL, DARK

p = Prop(47,54,(15,46))
d = p.d
p.panel((4,40,24,47),SILVER,2)
p.panel((6,3,21,43),CREAM,3,PAPER,"#acb4aa")
d.polygon([(15,8),(11,13),(14,13),(12,16),(18,11),(15,11)],fill=TEAL)
d.rectangle((8,17,19,23),fill=DARK)
d.line((10,19,15,19),fill="#92c5bd")
d.rectangle((7,25,20,26),fill="#81ad98")
d.rounded_rectangle((13,28,18,39),2,fill=DARK)
cable=[(22,13),(26,15),(29,21),(29,36),(27,40),(22,41),(17,38),(16,34)]
d.line(cable,fill=INK,width=3)
d.line(cable,fill=STEEL)
d.polygon([(15,29),(18,29),(18,32),(16,35),(14,33)],fill=PAPER,outline=INK)
p.save("VehicleCharger",(17,9))

p = Prop(57,64,(28,4))
d = p.d
d.line([(3,60),(3,4),(53,4),(53,60)],fill=CREAM,width=2)
d.rounded_rectangle((17,25,39,43),3,fill="#80a99c")
d.rectangle((21,31,27,35),fill=PAPER)
for x in (22,26):
    d.line((x,28,x,31),fill=PAPER)
d.line([(24,35),(24,38),(27,39)],fill=PAPER,width=2)
d.polygon([(35,28),(29,35),(33,35),(30,40),(37,32),(33,32)],fill=PAPER)
p.save("ChargeBayPaint",ground=True,shadow=False)
