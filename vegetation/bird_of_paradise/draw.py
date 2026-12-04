"""Four paddle leaves, a separate peduncle, orange sepals and blue tongue."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(49,54))
d=ImageDraw.Draw(im)
edge,mid,lit="#49695b","#74947c","#a1b18a"
for stalk in [[(20,48),(18,34),(15,25)],[(20,48),(25,39),(31,32)],[(19,48),(16,40),(9,35)]]:
    d.line(stalk, fill=edge,width=3)
    d.line(stalk, fill="#94a47e")
for contour,vein in [
    ([(15,29),(9,23),(7,17),(7,9),(9,3),(12,4),(16,10),(16,15),(18,13),(19,21),(18,27)],[(10,6),(14,15),(16,26)]),
    ([(29,35),(29,30),(32,24),(38,20),(45,18),(46,21),(42,26),(38,27),(40,28),(35,32)],[(43,21),(36,26),(31,32)]),
    ([(13,39),(8,37),(4,33),(4,30),(2,28),(1,24),(6,25),(13,30),(15,35)],[(4,26),(10,31),(14,37)]),
    ([(20,48),(23,42),(28,39),(35,38),(39,40),(33,41),(28,44)],[(23,44),(30,40),(35,39)])]:
    d.polygon(contour,fill=mid,outline=edge)
    d.line(vein,fill=lit)
d.line([(20,47),(22,31),(24,21),(29,16)],fill="#607e62",width=3)
d.line([(20,46),(22,29),(25,20)],fill="#9baa7b")
d.polygon([(25,20),(27,15),(33,14),(45,11),(39,16),(32,18)],fill="#6e9085",outline="#566c67")
d.line([(28,15),(34,14),(43,12)],fill="#c88573")
for points in [[(29,15),(24,11),(22,5),(26,8),(31,14)],[(31,14),(28,7),(28,1),(32,7),(33,12)],[(33,13),(33,7),(36,4),(35,11)]]:
    d.polygon(points,fill="#d99a5e",outline="#b97d51")
d.line([(30,12),(29,5)],fill="#ebba72")
d.line([(32,14),(36,10),(40,8)], fill="#716d94",width=2)
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
ImageDraw.Draw(sh).polygon([(13,48),(20,46),(37,43),(46,45),(42,48),(23,51)],fill=(62,70,55,47))
sh.save(HERE/"shadow.png")
