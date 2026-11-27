from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER

from PIL import ImageDraw

def parasol(name, back, sun, front, hem):
    p = Prop(126,98,(81,71))
    d = p.d
    p.panel((74,65,86,73),"#a99d88",3,"#d9c9ae","#968d80")
    d.rectangle((79,11,83,68),fill=STEEL,outline=INK)
    d.line((80,12,80,65),fill=SILVER)
    d.line([(80,34),(64,19)],fill=INK,width=4)
    roof = ImageDraw.Draw(p.overhead)
    roof.polygon([(7,12),(39,4),(67,12),(75,31),(2,31)],fill=back,outline=INK)
    roof.polygon([(7,12),(39,4),(2,30)],fill=sun)
    roof.polygon([(39,5),(74,30),(3,30)],fill=front)
    roof.line([(7,12),(39,5),(67,12)],fill=hem)
    roof.rectangle((2,30,75,35),fill=hem,outline=INK)
    roof.line((4,31,73,31),fill=front)
    roof.line([(39,8),(43,5),(78,5),(81,9),(81,14)],fill=INK,width=4)
    roof.line([(39,7),(44,4),(77,4),(80,7)],fill=SILVER,width=2)
    p.cast_outline=[(19,62),(81,62),(98,74),(96,82),(24,82),(16,76)]
    p.save(name,(12,8))

parasol("LinenTerraceParasol","#cfbfa5",PAPER,CREAM,"#bda88d")
parasol("ClayTerraceParasol","#b77962","#dfa88a","#ca8970","#a86c5a")
