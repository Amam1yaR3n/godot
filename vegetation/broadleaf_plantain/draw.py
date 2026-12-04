"""Five differently foreshortened leaves and the two cylindrical spikes."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im = Image.new("RGBA", (30, 24))
d = ImageDraw.Draw(im)
rim, fold, mid, light = "#5c7053", "#788e62", "#92a56e", "#afbc88"
for outline, vein, fill in [
    ([(14,17),(8,14),(5,10),(6,8),(9,8),(12,10)],[(8,10),(11,13)],fold),
    ([(14,17),(16,12),(20,9),(23,9),(24,11),(21,14),(17,16)],[(17,14),(22,11)],mid),
    ([(14,17),(8,16),(4,17),(1,20),(3,21),(8,21),(12,19)],[(4,19),(8,18),(12,17)],mid),
    ([(14,17),(21,15),(25,16),(28,19),(27,21),(23,21),(18,19)],[(17,17),(22,17),(26,19)],fold),
    ([(14,16),(17,18),(16,21),(13,23),(10,22),(10,20)],[(12,21),(14,18)],mid),
]:
    d.polygon(outline,fill=fill,outline=rim)
    d.line(vein,fill=light)
for root, knee, tip in [((13,16),(11,9),(9,1)),((15,16),(18,10),(20,5))]:
    d.line([root,knee,tip],fill="#717c55")
    d.line([knee,tip],fill="#7e7952",width=2)
    d.point(tip,fill="#aca573")
    d.point((tip[0],tip[1]+2),fill="#b4ac7c")
im.save(HERE / "sprite.png")
