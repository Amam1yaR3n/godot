"""Blue-green ribbed cactus with an upright elbow and basal offset."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(38,54))
d=ImageDraw.Draw(im)
edge,shade,base,lit="#536b64","#708b81","#89a498","#a8b8a2"
d.polygon([(13,41),(14,35),(20,33),(23,30),(23,22),(24,18),(27,16),
           (30,17),(32,20),(32,32),(30,35),(22,39),(17,43)],fill=shade,outline=edge)
d.polygon([(16,37),(24,33),(26,30),(25,20),(27,18),(28,19),(28,32),(25,35),(18,39)],fill=base)
d.line([(26,30),(26,21),(27,19)],fill=lit)
d.polygon([(8,46),(7,40),(7,9),(8,5),(11,2),(15,2),(18,5),(19,8),(19,38),(18,45),(15,48),(10,48)],fill=shade,outline=edge)
d.polygon([(8,8),(11,4),(13,3),(12,8),(12,46),(10,46),(8,43)],fill=lit)
d.polygon([(13,4),(15,4),(17,7),(17,42),(15,46),(12,47),(12,8)],fill=base)
for x,y in [(10,11),(15,15),(10,21),(16,26),(10,33),(15,38),(27,24),(29,30)]:
    d.point((x,y),fill="#c2c7b1")
d.rounded_rectangle((16,34,22,48),radius=3,fill=base,outline=edge)
d.line([(18,46),(18,38),(19,36)],fill=lit)
d.line((21,39,21,45),fill=shade)
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
ImageDraw.Draw(sh).polygon([(8,47),(13,45),(30,41),(36,42),(35,45),(22,50),(12,50)],fill=(65,68,54,53))
sh.save(HERE/"shadow.png")
