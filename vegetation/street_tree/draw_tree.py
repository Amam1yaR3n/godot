"""Draw the street tree and its interchangeable square wells at map resolution."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

LEAF_INK = "#425747"
DEEP, SHADE, GREEN, SUN, TIP = "#526954", "#69805e", "#829662", "#a0ae70", "#b8be81"
BARK_INK, BARK_DARK, BARK, BARK_LIGHT = "#585346", "#796754", "#a08969", "#bba17c"


def draw_tree():
    body = Image.new("RGBA", (86, 88))
    d = ImageDraw.Draw(body)
    # A narrow, high fork leaves sky between the branches below the pruned crown.
    d.polygon([(35,84),(39,78),(39,66),(36,61),(29,55),(22,53),(18,47),
               (21,45),(26,50),(29,50),(26,43),(29,42),(34,51),(39,55),
               (36,43),(40,42),(43,53),(44,59),(48,56),(53,48),(54,42),
               (58,42),(57,50),(64,43),(67,45),(62,52),(54,57),(47,65),
               (46,75),(47,80),(51,84),(46,85),(41,84)], fill=BARK_DARK)
    d.polygon([(37,83),(40,78),(41,65),(38,59),(32,54),(25,52),(21,48),
               (29,51),(32,50),(40,57),(38,46),(42,54),(43,62),(48,59),
               (57,52),(51,59),(45,66),(44,78),(46,83),(42,82)], fill=BARK)
    d.line([(40,79),(42,73),(42,65),(39,59),(34,55)], fill=BARK_LIGHT)
    ink_silhouette(body, BARK_INK)

    leaves = Image.new("RGBA", body.size)
    d = ImageDraw.Draw(leaves)
    # The entire crown shares one outer edge. Interior clusters meet in colour
    # rather than a dark line around every lobe.
    d.polygon([(2,33),(5,29),(5,25),(10,20),(13,20),(14,15),(18,11),
               (22,11),(25,7),(31,7),(35,3),(41,2),(46,2),(50,5),(55,4),
               (60,6),(62,9),(66,8),(73,12),(75,17),(78,19),(79,24),
               (77,27),(81,30),(81,33),(84,36),(83,42),(80,44),(80,47),
               (74,50),(72,53),(66,54),(62,52),(58,54),(52,53),(49,55),
               (42,56),(38,53),(34,54),(30,51),(25,52),(22,55),(17,54),
               (14,51),(10,51),(7,47),(7,44),(3,43),(1,39)],fill=DEEP)
    d.polygon([(4,32),(8,25),(12,21),(17,21),(20,16),(26,14),(30,12),
               (35,13),(37,8),(45,6),(51,6),(54,5),(60,7),(63,10),(69,11),
               (74,14),(75,20),(79,22),(77,29),(73,32),(67,32),(66,36),
               (58,38),(55,42),(49,42),(47,45),(40,46),(36,43),(31,43),
               (28,40),(24,41),(20,46),(14,47),(13,44),(8,45),(7,41),
               (3,40)],fill=SHADE)
    # Back-left dome and the smaller sun-facing shelf at the lower left.
    d.polygon([(8,25),(14,21),(15,16),(19,12),(24,12),(26,8),(32,8),
               (36,4),(46,3),(49,6),(54,5),(58,7),(56,11),(52,13),
               (51,19),(48,21),(48,24),(43,26),(39,25),(36,29),(30,28),
               (29,31),(24,32),(20,30),(16,31),(18,27),(13,26)],fill=GREEN)
    d.polygon([(14,22),(16,16),(21,13),(25,14),(27,9),(32,9),
               (37,5),(44,4),(46,5),(41,8),(41,10),(36,10),(33,14),
               (30,15),(28,13),(25,17),(21,18),(20,21)],fill=SUN)
    d.polygon([(2,34),(6,30),(8,26),(13,23),(17,23),(19,25),(24,25),
               (27,28),(30,29),(30,33),(26,35),(24,38),(20,37),(17,40),
               (13,39),(11,42),(8,39),(4,40)],fill=GREEN)
    d.polygon([(5,33),(9,27),(12,26),(15,24),(18,25),(16,28),(13,28),
               (11,31),(9,31),(7,34)],fill=SUN)
    # Right dome and the overlapping low centre cluster.
    d.polygon([(48,22),(51,17),(54,14),(57,11),(64,10),(67,9),(71,12),
               (74,15),(73,18),(77,20),(77,24),(74,24),(72,28),(67,27),
               (64,30),(59,29),(56,31),(53,28),(48,28)],fill=GREEN)
    d.polygon([(52,21),(55,16),(59,13),(62,13),(65,11),(70,12),
               (67,14),(63,15),(62,18),(58,18),(56,21)],fill=SUN)
    d.polygon([(30,39),(32,34),(36,32),(38,29),(42,28),(45,25),(50,26),
               (53,29),(57,30),(58,33),(61,34),(63,38),(60,42),(56,42),
               (55,46),(51,46),(47,49),(42,47),(38,48),(36,45),(32,45)],fill=SHADE)
    d.polygon([(32,38),(35,33),(40,31),(42,28),(48,26),(52,29),(56,31),
               (56,34),(59,36),(56,38),(53,37),(50,40),(46,39),(43,42),
               (39,40),(36,41),(36,38)],fill=GREEN)
    d.polygon([(35,36),(37,33),(41,32),(44,29),(49,28),(47,31),
               (44,32),(42,35),(39,34),(37,37)],fill=SUN)
    d.polygon([(63,39),(67,35),(72,35),(74,31),(78,29),(81,33),(81,36),
               (78,38),(75,38),(73,41),(70,40),(67,43),(63,43)],fill=SHADE)
    # Small pairs of overlapping leaves follow the slope of each mass.
    for x,y,color in [(30,18,SUN),(22,22,SUN),(12,34,SUN),(40,13,SUN),
                      (64,22,SUN),(49,34,SUN),(71,36,GREEN),(19,42,GREEN),
                      (45,46,GREEN),(55,19,SUN),(36,7,TIP)]:
        d.polygon([(x-2,y+1),(x-1,y-1),(x+2,y-2),(x+1,y),(x,y+1)], fill=color)
    ink_silhouette(leaves, LEAF_INK)
    body.alpha_composite(leaves)
    body.save(HERE / "tree.png")

    # Project the actual leaf silhouette southeast across the flush tree well.
    shadow = Image.new("RGBA", (86, 32))
    d = ImageDraw.Draw(shadow)
    for y in range(leaves.height):
        for x in range(leaves.width):
            if leaves.getpixel((x, y))[3]:
                sy = round((y - 2) * 0.49)
                d.point((x, sy), fill=(67, 61, 73, 64))
    shadow.save(HERE / "shadow.png")


def draw_wells():
    for material in ("grate", "soil"):
        image = Image.new("RGBA", (36, 22))
        d = ImageDraw.Draw(image)
        if material == "grate":
            d.rectangle((0,0,35,21), fill="#525952")
            d.rectangle((1,1,34,20), fill="#7d8375")
            d.line((1,1,34,1), fill="#9a9d8b")
            d.rectangle((3,3,32,18), outline="#626b61")
            d.line((18,2,18,19), fill="#515b53")
            for y in (5,9,13,16):
                for left,right in ((5,14),(21,30)):
                    d.line((left,y+1,right,y+1), fill="#919586")
                    d.line((left,y,right,y), fill="#48524e")
            d.ellipse((10,5,25,16), fill="#939789")
            d.ellipse((11,6,24,15), fill="#49564e")
            d.ellipse((12,7,23,14), fill="#756751")
            for x,y in ((2,2),(33,2),(2,19),(33,19)):
                d.point((x,y), fill="#acac97")
        else:
            d.rectangle((0,0,35,21), fill="#928775")
            d.rectangle((1,1,34,20), fill="#c5b8a3")
            d.rectangle((2,2,33,18), fill="#88735b")
            d.rectangle((3,4,32,18), fill="#ac906d")
            d.line((3,19,32,19), fill="#d6c8af")
            for x,y in ((5,7),(9,13),(28,6),(26,15),(14,16)):
                d.line((x,y,x+2,y), fill="#927a5e")
                d.point((x+1,y-1), fill="#bda27a")
        image.save(HERE / (material + ".png"))


if __name__ == "__main__":
    draw_tree()
    draw_wells()
