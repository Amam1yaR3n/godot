from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, TEAL, CORAL, DARK

def box(p, x, y, color):
    p.panel((x,y,x+16,y+14),color,3,CREAM if color==CORAL else SILVER,STEEL)
    d=p.d
    d.line((x+1,y+6,x+15,y+6),fill=INK)
    d.arc((x+4,y+7,x+12,y+13),180,360,fill=PAPER)
    d.line((x+4,y+12,x+12,y+12),fill=PAPER)

p = Prop(72,51,(31,42))
d = p.d
for x in (13,49):
    d.ellipse((x-7,28,x+7,42),fill=INK)
    d.ellipse((x-4,31,x+4,39),fill=SILVER,outline=STEEL)
    d.ellipse((x-2,33,x+2,37),fill=STEEL)
d.line((27,33,29,43),fill=INK,width=2)
d.polygon([(4,30),(8,22),(23,21),(27,25),(27,30),(38,30),(42,16),(46,17),
           (48,23),(43,31),(39,35),(24,35),(21,31),(8,30)],fill=CREAM,outline=INK)
d.line([(10,26),(15,25),(22,27)],fill=TEAL,width=2)
d.line((28,31,38,31),fill=STEEL)
d.pieslice((41,25,58,35),180,330,fill=CREAM,outline=INK)
d.rounded_rectangle((16,17,31,22),2,fill=TEAL,outline=INK)
box(p,2,5,CORAL)
d.line([(39,6),(43,10),(44,16)],fill=INK,width=2)
d.ellipse((36,3,41,8),fill=SILVER,outline=INK)
d.line((37,14,46,13),fill=INK,width=2)
d.ellipse((43,11,50,18),fill=CREAM,outline=INK)
p.save("DeliveryScooterEast",(46,9))

p = Prop(47,55,(22,46))
d = p.d
d.rounded_rectangle((19,31,25,51),3,fill=INK)
d.line((28,35,33,46),fill=INK,width=2)
box(p,13,2,TEAL)
d.rounded_rectangle((15,17,29,27),3,fill=DARK)
for x,tip in [(11,8),(31,34)]:
    d.line((x,23,tip,15),fill=INK,width=2)
    d.ellipse((tip-2,12,tip+2,16),fill=SILVER,outline=INK)
d.line((6,22,37,22),fill=DARK,width=3)
d.rounded_rectangle((13,23,31,41),4,fill=CREAM,outline=INK)
d.line([(16,33),(20,31),(25,33),(29,31)],fill=TEAL,width=2)
d.rounded_rectangle((16,18,28,25),3,fill=CREAM,outline=INK)
d.rectangle((19,20,25,23),fill="#a7c3bf")
d.rounded_rectangle((17,36,27,44),3,fill=CREAM,outline=INK)
p.save("DeliveryScooterSouth",(17,22))
