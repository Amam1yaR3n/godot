"""Native Ridge Arms counter illustrations. Coordinates describe independent vector cuts on a pixel grid."""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
# Ink, seam, shade, fabric, lit face, rim, identifying trim.
COLORS = {
    "b01": ("382c29","574337","735442","987658","b38c66","d2ac80","b99773"),
    "s12": ("1d2433","2d3445","354052","414f69","52627b","718098","637e80"),
    "d24": ("42372e","67503c","8d6a45","b68a4f","cba667","e5cb90","e6d7af"),
    "p30": ("202634","313548","42485b","505973","616c83","8897aa","b9a06b"),
    "r16": ("4c4237","6c5d46","938167","b7a184","cdb89a","e5d5b8","ac684e"),
    "c40": ("263b39","3c534b","527164","739586","97b1a0","b7cbbb","c5a66e"),
    "a55": ("2d3429","434b37","596349","737e5c","909775","aab194","baac7f"),
    "x08": ("373f48","515c61","788288","b8bdb4","d3d3c8","e7e4d5","b06f56"),
    "h90": ("313138","464751","60626a","7c8084","9a9fa0","bac1bf","b4a18b"),
}
COLORS = {k: tuple("#" + s for s in v) for k, v in COLORS.items()}


class Plate:
    """Draw flat panels and their material edges at native resolution."""
    def __init__(self, model):
        self.im = Image.new("RGBA", (192, 208))
        self.d = ImageDraw.Draw(self.im)
        self.p = COLORS[model]

    @staticmethod
    def xy(points):
        return [(round(96 + x * 1.56), round(9 + y * 1.55)) for x, y in points]

    def panel(self, pts, face=3, edge=1):
        self.d.polygon(self.xy(pts), fill=self.p[face], outline=self.p[edge])

    def line(self, pts, color, width=1):
        self.d.line(self.xy(pts), fill=self.p[color], width=width)

    def dot(self, x, y, r=2):
        (cx, cy), = self.xy([(x,y)])
        self.d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=self.p[1])
        self.d.ellipse((cx-r+1,cy-r+1,cx+r-1,cy+r-1),fill=self.p[6])
        self.d.point((cx-1,cy-1),fill=self.p[5])

    def mirror(self, pts, *colors):
        for side in (-1, 1):
            self.panel([(side*x,y) for x,y in pts], *colors)

    def pocket(self, x, y, w, h):
        self.panel([(x,y),(x+w,y),(x+w,y+h-3),(x+w-3,y+h),(x+3,y+h),(x,y+h-3)],2)
        self.line([(x+2,y+5),(x+2,y+h-4),(x+4,y+h-2),(x+w-4,y+h-2)],3)
        self.panel([(x-1,y),(x+1,y-2),(x+w-1,y-2),(x+w+1,y),(x+w-1,y+7),(x+w/2,y+10),(x+1,y+7)],4)
        self.line([(x+1,y),(x+w-2,y)],5)
        self.dot(x+w/2,y+6)

    def belt(self,y,width=38):
        for x in (-width, width-12):
            self.panel([(x,y+1),(x+12,y),(x+12,y+8),(x,y+9)],2)
            self.line([(x+2,y+3),(x+10,y+2)],3)
            self.panel([(x+5,y-1),(x+11,y-1),(x+11,y+9),(x+5,y+9)],4)
            self.line([(x+7,y+1),(x+7,y+7)],1,2)

    def stitch(self,x,y,count,dx=3,dy=0):
        for n in range(count):
            a,b=x+n*dx,y+n*dy
            self.line([(a,b),(a+dx*.42,b+dy*.42)],4)


def draw(model):
    a = Plate(model)
    # Inner vest body: shoulder tips, outer armhole and hem are model-specific.
    profile = {
        "b01": (25,36,43,36,112), "s12": (26,38,44,31,112),
        "d24": (27,43,47,44,115), "p30": (28,43,46,43,112),
        "r16": (22,32,43,33,96), "c40": (25,41,44,43,111),
        "a55": (24,42,48,45,114), "x08": (20,32,42,32,99),
        "h90": (25,45,48,48,116),
    }[model]
    neck,shoulder,ribs,waist,hem=profile
    half=[(0,10),(neck-7,9),(neck,3),(shoulder,7),(shoulder+1,13),
          (shoulder-3,21),(shoulder-5,35),(shoulder-4,44),(ribs,53),
          (ribs-2,67),(waist-1,84),(waist,hem-7),(waist-3,hem-3),(waist-11,hem),(0,hem+1)]
    a.panel(half+ [(-x,y) for x,y in reversed(half[1:-1])],3,0)
    # Left shoulders catch the light; right fabric side rolls into shade.
    a.mirror([(neck,4),(shoulder,8),(shoulder-1,13),(neck-3,10)],4,3)
    a.panel([(ribs-1,53),(ribs-3,69),(waist-2,85),(waist-1,hem-8),(waist-7,hem-4),
             (waist-10,hem-3),(ribs-9,65)],2,2)
    a.line([(-shoulder,9),(-shoulder+4,22),(-shoulder+6,36),(-shoulder+5,44),(-ribs+2,53)],4,2)
    a.line([(-waist+3,hem-6),(-waist+10,hem-3),(0,hem-2),(waist-10,hem-3)],2,2)
    # A bound edge turns into the dark interior of each armhole. The strip stays
    # on the body side of the cut, with a narrow light roll on the left edge.
    for side in (-1,1):
        def edge_path(coords):
            return [(side*x,y) for x,y in coords]
        binding=[(shoulder,12),(shoulder-3,22),(shoulder-5,35),(shoulder-4,44),(ribs,53),
                 (ribs-3,54),(shoulder-8,46),(shoulder-9,36),(shoulder-7,23),(shoulder-3,12)]
        a.panel(edge_path(binding),2,1)
        if side < 0:
            a.line(edge_path([(shoulder-4,14),(shoulder-8,27),(shoulder-9,36),(shoulder-7,44)]),4)
    deep={"b01":47,"s12":34,"h90":25,"r16":26,"x08":25}.get(model,29)
    nh=[(0,11),(neck-6,10),(neck,4),(neck-2,15),(neck-5,deep-7),(neck-11,deep-2),(0,deep)]
    if model=="b01": nh=[(0,11),(neck-7,9),(neck,4),(neck-5,17),(0,deep)]
    a.panel(nh+[(-x,y) for x,y in reversed(nh[1:-1])],1,0)
    a.line([(-neck+3,12),(-neck+7,15),(0,17),(neck-8,15),(neck-3,12)],2,2)

    if model=="b01":
        for s in (-1,1):
            a.panel([(s*24,5),(s*33,10),(s*29,22),(s*34,25),(s*5,46),(s*15,25)],4,2)
            a.line([(s*30,11),(s*26,21),(s*29,24)],5)
            a.panel([(s*5,69),(s*12,64),(s*30,65),(s*37,71),(s*33,84),(s*7,85)],3,1)
            a.line([(s*9,82),(s*28,82)],4)
            for y in (75,94):
                a.panel([(s*27,y),(s*39,y-2),(s*39,y+3),(s*26,y+6)],2)
                a.line([(s*28,y+1),(s*35,y)],4)
            a.line([(s*25,6),(s*20,20),(s*2,48),(s*2,103),(s*8,111)],2,3)
            a.line([(s*26,8),(s*22,20),(s*5,48)],4)
            a.line([(s*32,90),(s*15,94)],1,3)
            a.line([(s*32,91),(s*16,95)],4)
        a.line([(-26,35),(-20,39),(-14,44)],4)
        a.line([(10,102),(13,104),(26,99)],2)
        a.panel([(-30,48),(-17,40),(-9,53),(-23,63)],6,1)
        for x,y in [(-29,49),(-25,46),(-21,44),(-16,44),(-13,49),(-14,55),(-19,59),(-25,60),(-28,55)]:
            a.line([(x-1,y-1),(x+1,y+1)],1)
        for y in (53,71,89): a.dot(0,y,3)
        a.panel([(-5,113),(0,106),(5,113)],0,0)
        # Remove the tiny gap between front tails.
        a.d.polygon(a.xy([(-4,114),(0,108),(4,114)]),fill=(0,0,0,0))
        a.stitch(-26,106,7)
    elif model=="s12":
        for s in (-1,1):
            a.panel([(s*41,53),(s*32,62),(s*28,77),(s*27,87),(s*31,102),
                     (s*30,108),(s*28,106),(s*23,95),(s*22,84),(s*23,75),(s*28,62)],6,2)
        a.panel([(-28,39),(-19,34),(-10,36),(-18,39),(-28,49)],4,3)
        a.line([(-25,6),(-23,21),(-18,30),(-10,35),(0,37),(12,35),(20,30),(25,11)],4,2)
        a.line([(-30,106),(-16,109),(15,109),(30,106)],4)
    elif model=="d24":
        a.mirror([(22,4),(42,8),(39,23),(27,22),(18,19)],2)
        a.panel([(-41,43),(-23,40),(23,40),(41,43),(42,49),(22,47),(-22,47),(-42,49)],6,2)
        a.line([(-40,45),(-21,42),(20,42),(39,44)],5)
        a.panel([(-23,48),(22,48),(30,55),(30,63),(23,68),(-24,68),(-31,63),(-31,55)],3,1)
        a.line([(-27,56),(-22,50),(19,50)],4,2)
        for x in (-25,24):
            for y in (54,63): a.dot(x,y)
        a.pocket(-36,82,28,25); a.pocket(8,82,28,25)
        a.panel([(-44,62),(-29,65),(29,65),(44,62),(43,76),(28,80),(-28,80),(-43,76)],2)
        a.panel([(-9,65),(10,65),(10,78),(-9,78)],5)
        a.panel([(-5,68),(6,68),(6,75),(-5,75)],2)
        a.line([(-1,71),(8,71)],6,2)
        a.stitch(-18,53,9)
        for x in (-31,31):
            a.dot(x,16,3)
            a.line([(x-3,18),(x+2,19)],3)
        for x in (-31,14): a.line([(x,94),(x+3,97),(x+3,103)],4,2)
    elif model=="p30":
        a.mirror([(25,6),(41,10),(40,16),(24,13)],5,2)
        a.pocket(-32,48,25,23); a.pocket(7,48,25,23)
        a.panel([(15,32),(21,30),(27,32),(26,38),(21,43),(16,39)],6,1)
        a.line([(17,33),(21,32),(25,33)],5)
        a.line([(17,36),(20,39),(24,34)],3)
        a.line([(-25,59),(-25,67),(-16,67)],4)
        a.line([(14,59),(14,67),(23,67)],4)
        for y in (80,97):
            a.panel([(-28,y),(-23,y-4),(23,y-4),(28,y),(27,y+9),(-27,y+9)],3)
            a.line([(-24,y-2),(22,y-2)],4)
            a.belt(y,44)
    elif model=="r16":
        a.mirror([(20,4),(32,7),(29,24),(19,27),(15,22)],2)
        a.mirror([(21,10),(30,12),(29,17),(20,15)],5)
        for s in (-1,1):
            a.d.polygon(a.xy([(s*31,46),(s*50,45),(s*50,93),(s*31,91)]),fill=(0,0,0,0))
            for y in (55,75):
                a.panel([(s*27,y),(s*39,y-3),(s*43,y-2),(s*43,y+4),(s*27,y+8)],2)
                a.line([(s*37,y-1),(s*40,y-1),(s*40,y+4)],4)
        a.panel([(-20,25),(19,25),(32,38),(34,70),(26,91),(17,96),(-19,96),(-30,89),(-34,69),(-32,39)],3,0)
        a.panel([(-17,30),(16,30),(26,41),(28,69),(23,85),(16,89),(-18,89),(-25,83),(-28,69),(-26,42)],4,2)
        a.line([(-24,43),(-16,32),(14,32)],5,2)
        a.panel([(19,74),(31,71),(30,78),(18,81)],6,2)
        a.stitch(-18,92,12)
        for x in (-22,22):
            a.dot(x,41); a.dot(x,81)
        a.line([(-20,82),(-15,86),(6,86)],3,2)
    elif model=="c40":
        for y in (88,68,48):
            a.panel([(-39,y),(-19,y+5),(18,y+5),(39,y),(42,y+14),(36,y+19),
                     (17,y+23),(0,y+24),(-19,y+22),(-37,y+18),(-42,y+14)],3)
            a.line([(-39,y+3),(-20,y+8),(0,y+10),(18,y+8)],4,3)
            a.dot(-34,y+13); a.dot(34,y+13)
        a.panel([(-31,25),(-19,29),(18,29),(31,25),(34,39),(28,51),(15,61),
                 (3,65),(-8,64),(-22,58),(-32,45)],3)
        a.line([(-28,31),(-17,34),(11,34)],4,3)
        a.panel([(-27,36),(-20,36),(-25,43),(-28,44)],4,4)
        for x in (-28,28):
            a.panel([(x-4,8),(x+4,8),(x+5,28),(x+2,36),(x-5,35)],4,1)
            a.dot(x,31,3)
        a.dot(0,59)
        a.line([(-32,79),(-21,83),(-12,84)],4,2)
        a.line([(-34,99),(-24,102),(-15,103)],4,2)
    elif model=="a55":
        a.belt(68,46); a.belt(81,45)
        a.panel([(-32,82),(31,82),(34,100),(23,111),(-23,111),(-34,101)],2)
        a.line([(-29,91),(-19,101),(21,101)],4,2)
        a.panel([(-24,24),(24,24),(35,34),(36,69),(27,84),(-24,86),(-36,75),(-36,37)],3,0)
        a.panel([(-21,29),(20,29),(30,38),(30,67),(23,76),(-22,78),(-30,71),(-30,40)],4,2)
        a.line([(-28,39),(-20,31),(18,31)],5,2)
        a.panel([(19,21),(27,19),(25,92),(21,99),(17,93)],3,1)
        a.panel([(17,49),(27,48),(27,56),(17,57)],6,1)
        a.line([(19,52),(24,52)],1,2)
        a.stitch(21,30,5,0,3)
        for x in (-24,23):
            for y in (37,70): a.dot(x,y)
        a.line([(-28,63),(-26,73),(-20,76)],3)
        a.mirror([(24,5),(39,8),(36,22),(26,25),(19,20)],2)
        for x in (-29,29):
            a.panel([(x-4,12),(x+5,13),(x+4,19),(x-5,18)],6)
            a.line([(x-2,15),(x+2,15)],1)
    elif model=="x08":
        a.mirror([(20,5),(32,8),(29,33),(22,42),(15,27)],1,0)
        for y in (59,77): a.belt(y,39)
        a.panel([(-21,24),(-9,28),(12,28),(23,23),(35,37),(33,67),(23,88),
                 (10,98),(-13,97),(-27,86),(-35,64),(-35,40)],3,0)
        a.panel([(-21,26),(-11,31),(11,31),(21,26),(14,49),(-13,53),(-28,41)],4,3)
        a.panel([(-28,42),(-13,55),(-9,87),(-22,83),(-31,63)],3,2)
        a.panel([(-11,54),(15,50),(28,41),(27,66),(17,84),(-7,88)],4,3)
        a.line([(-24,34),(-15,44),(-10,45)],5,3)
        a.mirror([(19,6),(26,6),(30,11),(24,22),(17,27),(13,24),(19,15)],4,2)
        for x in (-22,22): a.dot(x,20)
        a.panel([(25,80),(34,75),(35,82),(27,89),(23,88)],6)
        a.line([(27,84),(32,80)],1,2)
    elif model=="h90":
        a.d.rectangle((0,round(9+86*1.55),191,207),fill=(0,0,0,0))
        a.panel([(-18,81),(18,81),(22,108),(15,119),(-16,119),(-22,108)],3)
        a.line([(-15,113),(-12,116),(13,116)],4,2)
        for s in (-1,1):
            def side(pts,*col):
                a.panel([(x*s,y) for x,y in pts],*col)
            side([(24,81),(37,78),(46,101),(43,108),(27,116),(17,108)],2)
            side([(6,87),(23,85),(28,108),(18,120),(5,118)],3)
            for y in (69,55):
                side([(9,y),(30,y-4),(41,y-9),(43,y+7),(32,y+13),(12,y+15)],3)
                a.dot(s*35,y+6)
            side([(8,29),(29,20),(42,28),(40,47),(25,59),(13,62),(5,52)],3)
            side([(10,31),(28,23),(39,29),(37,35),(23,33)],4,3)
            for x in (17,22,27):
                a.line([(s*x,44),(s*(x+3),39)],1,2)
            side([(12,2),(22,5),(27,10),(26,22),(16,31),(8,28),(9,21),(19,15),(19,9),(12,7)],4)
            a.dot(s*14,25)
        a.panel([(-6,32),(5,32),(8,38),(7,91),(3,99),(-3,99),(-8,91),(-8,39)],3)
        a.line([(-5,37),(-5,88)],4,2)
        for y in (40,63,83): a.dot(0,y)
    if model in ("p30","d24","b01","s12","c40"):
        # Inner neckline binding has a visible underside, especially on navy cloth.
        a.line([(-neck+5,14),(-neck+9,15),(0,18),(neck-9,15)],1,2)
    if model=="s12":
        a.line([(-23,7),(-21,18),(-18,23)],4)
        a.line([(-21,103),(-16,105),(-4,105)],2)
    if model=="h90":
        a.mirror([(10,97),(21,93),(24,106),(18,115),(12,117)],3,2)
        for s in (-1,1):
            a.line([(s*12,98),(s*19,96),(s*21,104)],4)
            a.dot(s*17,111)
            a.line([(s*13,53),(s*16,56),(s*23,52)],4)
    # Restore a continuous one-texel silhouette around all connected pieces and openings.
    alpha=a.im.getchannel("A")
    inner=alpha.filter(ImageFilter.MinFilter(3))
    border=Image.new("RGBA",a.im.size,a.p[0])
    a.im.paste(border,mask=ImageChops.subtract(alpha,inner))
    return a.im


if __name__ == "__main__":
    for model in COLORS:
        folder=HERE/model
        folder.mkdir(exist_ok=True)
        draw(model).save(folder/"counter.png")
