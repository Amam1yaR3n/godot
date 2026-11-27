from pixel_prop import Prop, INK, STEEL, SILVER, PAPER

def post(p,x,y):
    d = p.d
    d.rectangle((x-2,y-2,x+2,y+1),fill=STEEL,outline=INK)
    d.rectangle((x-1,y-21,x+1,y-2),fill=SILVER,outline=INK)
    d.point((x,y-20),fill=PAPER)

def panel(kind):
    p = Prop(55,43,(23,33))
    d = p.d
    if kind == "End":
        post(p,23,33)
        p.save("WindbreakEnd",(4,4))
        return
    if kind == "Corner":
        d.rectangle((39,4,42,28),fill=(126,171,167,110),outline=STEEL)
        d.line((40,6,40,15),fill=SILVER)
    d.rectangle((5,14,40,30),fill=(111,166,163,79))
    for y in (13,30):
        d.rectangle((5,y,40,y+2),fill=SILVER,outline=STEEL)
    d.line((5,20,40,20),fill=(229,228,204,202),width=2)
    d.line((12,18,16,15),fill=(228,237,220,109))
    post(p,5,33)
    feet = [(17,-5,4,14)] if kind=="Corner" else []
    p.save("Windbreak"+kind,(36,3),extra_feet=feet)

for style in ["Straight","Corner","End"]:
    panel(style)
