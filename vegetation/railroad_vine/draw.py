"""Dune vine with cleft hoof-shaped leaves and a single folded funnel."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(59,29))
d=ImageDraw.Draw(im)
d.line([(2,21),(12,18),(23,20),(31,21),(43,17),(50,17),(56,12)], fill="#806b63",width=2)
d.line([(32,20),(42,16),(48,16)],fill="#ae8b77")
def hoof(x,y,side):
    def path(points):
        return [(x+dx*side,y+dy) for dx,dy in points]
    d.line(path([(0,3),(0,0),(2,-2)]),fill="#797e53")
    d.polygon(path([(0,1),(-3,0),(-6,-3),(-6,-6),(-4,-8),(-2,-8),(0,-5),
                     (2,-8),(5,-8),(7,-6),(7,-3),(4,0)]),fill="#88965f",outline="#65734f")
    d.line(path([(-4,-6),(-2,-5),(0,-2),(1,0)]),fill="#afba7f")
    d.line(path([(6,-5),(4,-4),(2,-2)]),fill="#98a96e")
hoof(9,17,1)
hoof(23,18,-1)
hoof(36,18,1)
d.line([(13,18),(12,21),(8,24)],fill="#777e54")
d.polygon([(13,19),(15,20),(14,24),(11,26),(9,25),(8,24),(7,26),(4,25),(4,22),(8,20)], fill="#91a06c",outline="#667854")
d.line([(54,14),(54,11),(57,8)],fill="#88965f",width=2)
d.line([(17,17),(18,12)],fill="#788955",width=2)
d.polygon([(12,8),(14,5),(17,5),(19,4),(22,5),(25,8),(24,11),(21,13),(18,15),(14,13),(12,11)],fill="#b97f9a",outline="#88677b")
d.polygon([(13,8),(15,6),(18,7),(19,11),(17,10)],fill="#d49aae")
d.polygon([(19,10),(23,7),(24,8),(22,10)],fill="#d7a3b6")
d.line([(15,11),(18,10),(20,11)], fill="#975f7e")
d.point((19,10),fill="#e2bead")
im.save(HERE/"sprite.png")

# Non-flowering terminal growth. The thin branch tips keep the sand visible
# between young folded leaves and a mature notched pair at the crown.
def draw_runner():
    image = Image.new("RGBA", (59, 29))
    pen = ImageDraw.Draw(image)
    pen.line([(3, 11), (8, 14), (14, 14), (19, 17), (25, 19),
              (31, 18), (37, 15), (43, 15), (48, 13)], fill="#887265")
    pen.line([(15, 15), (19, 18), (25, 20), (30, 19)], fill="#ac8f74")
    pen.line([(23, 18), (25, 16), (26, 13)], fill="#768158")
    pen.polygon([(27, 15), (23, 14), (21, 12), (20, 8), (21, 6), (23, 6),
                 (26, 9), (28, 5), (31, 5), (33, 7), (32, 11), (30, 13)],
                fill="#92a16c", outline="#697952")
    pen.line([(22, 8), (24, 9), (26, 12)], fill="#b2bd82")
    pen.line([(31, 7), (30, 10), (28, 12)], fill="#a2b075")
    pen.line([(17, 16), (15, 19), (11, 20)], fill="#79865d")
    pen.polygon([(13, 19), (15, 19), (14, 22), (11, 23), (9, 22),
                 (8, 24), (5, 23), (6, 20), (9, 18)],
                fill="#92a572", outline="#697b54")
    pen.line([(7, 21), (9, 20), (12, 20)], fill="#afbd84")
    pen.line([(38, 15), (39, 12), (43, 9)], fill="#89955f")
    pen.line([(40, 12), (43, 11), (45, 9)], fill="#a2ae72")
    pen.line([(5, 12), (4, 10), (2, 9)], fill="#a4ad78")
    image.save(HERE / "runner.png")

draw_runner()
