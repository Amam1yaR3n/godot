"""Draw the shore palm at map resolution. The origin on the ground is (30, 151)."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (138, 156)
tree = Image.new("RGBA", SIZE)
pen = ImageDraw.Draw(tree)
bark_edge = "#766155"
bark_dark = "#967966"
bark = "#bd9a7e"
bark_light = "#d5b596"

# The stem grows almost vertically at the foot and straightens again at the crown.
trunk = [(18,150),(21,147),(23,142),(24,131),(27,120),(32,108),(40,95),
         (48,83),(56,69),(60,57),(62,46),(69,44),(70,51),(67,63),(62,76),
         (55,89),(47,101),(39,113),(34,125),(32,137),(32,143),(34,147),
         (39,150),(36,152),(30,153),(23,152),(19,152)]
pen.polygon(trunk, fill=bark)
pen.polygon([(28,150),(28,139),(30,125),(35,114),(41,103),(49,90),
             (57,74),(64,55),(65,47),(69,45),(69,53),(64,70),(58,83),
             (48,100),(39,113),(34,125),(32,138),(33,145),(38,150),(32,151)],
            fill=bark_dark)
pen.polygon([(22,148),(25,141),(26,132),(29,121),(35,108),(45,93),
             (52,81),(57,71),(55,79),(49,90),(41,102),(33,116),
             (29,127),(27,139),(25,146)], fill=bark_light)
for x, y, width in [(24,133,7),(29,118,7),(38,102,7),(47,88,8),
                    (54,76,7),(60,63,5),(62,55,5)]:
    pen.line([(x,y),(x+2,y+2),(x+width-2,y+3),(x+width,y+3)], fill=bark_dark)
    pen.line([(x+1,y+2),(x+3,y+3)], fill=bark_light)

pen.line(trunk + trunk[:1], fill=bark_edge)

# Each frond has its own arched upper edge, cut lower edge, and lit fold.
# Far leaves are painted first. Gaps along the silhouette stay transparent.
back = ("#53624f", "#788861", "#94a475")
middle = ("#53634c", "#8b9a61", "#adb878")
sun = ("#606b4e", "#a2ad69", "#c3c881")
deep = ("#516451", "#798e64", "#9ba973")
crown_mask = Image.new("1", SIZE)
mask_pen = ImageDraw.Draw(crown_mask)


def frond(colors, upper, lower, fold):
    outline, base, light = colors
    shape = upper + lower
    pen.polygon(shape, fill=base)
    pen.polygon(upper + fold, fill=light)
    pen.line(shape + shape[:1], fill=outline)
    mask_pen.polygon(shape, fill=1)


frond(middle,
      [(68,46),(64,32),(58,19),(51,11),(43,7),(36,6),(30,7),(26,10)],
      [(36,10),(41,13),(36,13),(42,17),(48,20),(41,18),(45,23),(53,28),
       (49,27),(54,34),(61,37),(63,43)],
      [(38,8),(45,10),(53,16),(59,23),(63,34)])
frond(back,
      [(67,44),(70,30),(78,18),(87,11),(95,9),(102,10),(108,14)],
      [(99,14),(94,17),(100,17),(96,21),(88,23),(92,23),(86,28),
       (81,30),(85,29),(80,36),(73,40),(70,46)],
      [(96,11),(88,14),(81,20),(74,31)])
frond(deep,
      [(69,46),(56,33),(45,25),(35,21),(25,21),(17,24),(10,30),(6,36),(4,42)],
      [(11,37),(18,34),(15,38),(23,35),(29,30),(27,35),(35,32),(40,28),
       (39,33),(47,34),(54,38),(52,38),(64,44)],
      [(14,29),(24,24),(33,23),(43,26),(54,34)])
frond(middle,
      [(68,46),(79,34),(92,26),(104,23),(115,24),(125,29),(131,35),(134,43)],
      [(128,39),(124,35),(126,40),(118,37),(112,32),(115,39),(107,36),
       (102,32),(103,37),(96,36),(88,37),(91,38),(80,41),(73,46)],
      [(127,33),(118,28),(110,26),(102,26),(91,30),(79,36)])
frond(deep,
      [(70,47),(86,44),(99,44),(114,48),(124,55),(130,65),(132,76)],
      [(126,70),(120,61),(122,68),(115,63),(111,56),(112,62),(104,58),
       (99,53),(98,57),(89,53),(80,50),(75,51)],
      [(126,61),(119,54),(109,49),(97,47),(86,46)])
frond(middle,
      [(66,45),(51,39),(39,38),(28,40),(17,45),(10,52),(5,61),(3,72)],
      [(9,65),(15,56),(13,64),(20,59),(26,50),(24,57),(31,53),(37,46),
       (36,51),(44,48),(50,44),(49,48),(57,46)],
      [(8,58),(16,49),(28,43),(39,40),(50,41)])

# Fruit forms sit below the leaf bases, with one partly behind the other.
for x,y,r in [(70,54,5),(62,57,5)]:
    pen.ellipse((x-r,y-r,x+r,y+r), fill="#77805a", outline="#64654c")
    pen.ellipse((x-r+1,y-r+1,x+r-2,y+r-2), fill="#aeb174")
    pen.rectangle((x-2,y-3,x,y-2), fill="#d4c98a")

frond(sun,
      [(67,46),(60,41),(52,41),(42,46),(35,53),(29,63),(26,74),(26,83)],
      [(31,77),(35,67),(34,76),(42,69),(45,60),(44,66),(51,61),(54,54),
       (53,59),(59,55),(61,50),(63,52)],
      [(29,69),(34,59),(42,50),(51,45),(58,44)])
frond(sun,
      [(68,47),(76,43),(85,43),(96,48),(104,56),(109,65),(112,75),(111,84)],
      [(106,77),(102,67),(103,75),(97,69),(93,59),(93,66),(86,61),
       (82,54),(82,58),(76,54),(74,50)],
      [(107,65),(101,56),(94,50),(86,47),(78,46)])

tree.save(HERE / "coconut_palm.png")

# Flatten the spread of the crown onto the map and displace it southeast from
# the stem foot, using the same sun direction and shadow colour as street props.
shadow = Image.new("RGBA", (156,72))
shade = ImageDraw.Draw(shadow)
ink = (67,61,73,74)
shade.polygon([(17,38),(29,34),(49,35),(68,36),(84,36),(88,41),
               (66,41),(48,39),(34,39),(26,42),(19,41)], fill=ink)
for x in range(SIZE[0]):
    for y in range(SIZE[1]):
        if crown_mask.getpixel((x,y)):
            shadow.putpixel((x+15,round(39+(y-46)*0.54)),ink)
shadow.save(HERE / "coconut_palm_shadow.png")
