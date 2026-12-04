"""Native-pixel Palm RX fixtures. Coordinates in each painter belong to that piece."""
from pathlib import Path
from PIL import Image, ImageDraw
from draw_interior import BRASS, CREAM, DEEP, JADE, MINT, WALNUT, bottle, cross

HERE = Path(__file__).resolve().parent
IVORY = "#e8d8b8"
CERAMIC = "#ab9e84"
ENAMEL = "#739c88"
WOOD = "#b38b66"
DARK_WOOD = "#6d5746"
STEEL = "#9ea89e"
STEEL_EDGE = "#657872"


def canvas(size):
    return Image.new("RGBA", size)


def low_shelf():
    image = canvas((84, 42))
    p = ImageDraw.Draw(image)
    p.rectangle((3, 5, 80, 39), fill="#aaa58e", outline=DARK_WOOD)
    # The two runs of shelving share a raised central spine.
    p.rectangle((4, 3, 79, 9), fill=IVORY, outline=CERAMIC)
    p.rectangle((4, 8, 79, 12), fill=ENAMEL, outline=DEEP)
    p.line((5, 9, 78, 9), fill=MINT)
    for top, bottom in ((13, 20), (29, 35)):
        p.rectangle((3, top, 80, bottom), fill=IVORY, outline=CERAMIC)
        p.line((4, bottom-2, 79, bottom-2), fill=CREAM)
        p.line((4, bottom, 79, bottom), fill="#958775")
    for x in (0, 78):
        p.polygon([(x,8),(x+3,1),(x+5,1),(x+5,38),(x,38)], fill=ENAMEL, outline=DEEP)
        p.line((x+1,10,x+1,35), fill=MINT)
        p.line((x+3,4,x+3,8), fill="#c4cfaa")
    p.rectangle((0,38,83,41), fill=WOOD, outline=DARK_WOOD)
    p.line((2,39,81,39), fill="#cfad85")
    return image


def workbench():
    image = canvas((163, 49))
    p = ImageDraw.Draw(image)
    p.rectangle((2,27,160,47), fill="#826851", outline=DARK_WOOD)
    p.rectangle((4,29,158,45), fill="#997c5e")
    p.rectangle((3,17,159,21), fill=MINT, outline=DEEP)
    p.rectangle((0,21,162,30), fill=ENAMEL, outline=DEEP)
    p.rectangle((1,21,161,27), fill=IVORY, outline=CERAMIC)
    p.line((2,26,160,26), fill=CREAM)
    p.rectangle((2,46,160,48), fill=WOOD, outline=DARK_WOOD)
    p.rounded_rectangle((9,21,40,26), radius=3, fill=STEEL, outline=STEEL_EDGE)
    p.line((13,22,36,22), fill="#6f7972")
    p.line((13,25,36,25), fill="#c4c6b2")
    p.point((29,24), fill=STEEL_EDGE)
    neck = [(5,22),(5,14),(7,11),(11,11),(13,13),(13,16)]
    p.line(neck, fill=STEEL_EDGE, width=3)
    p.line(neck, fill="#c8c9b5")
    p.line((3,22,7,22), fill=STEEL_EDGE)
    return image


def drawer_bank():
    image = canvas((154, 17))
    p = ImageDraw.Draw(image)
    p.rectangle((0,0,153,16), fill="#826b55", outline=DARK_WOOD)
    for row in range(2):
        for col in range(5):
            x, y = 2+col*30, 1+row*8
            p.rectangle((x,y,x+28,y+6), fill=WOOD, outline="#876c52")
            p.line((x+1,y+1,x+27,y+1), fill="#c9a17a")
            p.rectangle((x+3,y+2,x+9,y+4), fill=IVORY, outline="#a78e6c")
            p.line((x+15,y+4,x+20,y+4), fill=DARK_WOOD)
            p.line((x+16,y+3,x+19,y+3), fill=BRASS)
    # The left-middle tray is pulled forward far enough to expose its dividers.
    p.rectangle((32,1,60,5), fill="#79634c", outline=DARK_WOOD)
    for x in (40,50):
        p.line((x,2,x+1,4), fill="#c5a07a")
    p.rectangle((31,5,61,10), fill=WOOD, outline=DARK_WOOD)
    p.line((33,6,59,6), fill="#d6b18b")
    p.line((35,8,40,8), fill=IVORY)
    p.line((47,8,51,8), fill=BRASS)
    return image


def boxed_medicine():
    image = canvas((66, 13))
    p = ImageDraw.Draw(image)
    def package(x, bottom, width, height, stripe):
        y = bottom - height
        p.rectangle((x,y,x+width-1,bottom), fill=IVORY, outline="#857966")
        p.line((x+1,y+1,x+width-2,y+1), fill=CREAM)
        p.line((x+1,bottom-2,x+width-2,bottom-2), fill=stripe, width=2)
    for x in (0,7,14):
        package(x,12,6,11,JADE)
    for x in (24,36):
        package(x,12,11,7,"#b57662")
    for base in (12,6):
        package(51,base,15,5,"#c99a55")
    return image


def dressings():
    image = canvas((63, 12))
    p = ImageDraw.Draw(image)
    for x in (0,14):
        p.rounded_rectangle((x,3,x+12,11), radius=3, fill="#d8c9af", outline="#8a7c68")
        p.ellipse((x,1,x+12,8), fill=CREAM, outline="#9b8b76")
        p.ellipse((x+3,3,x+9,6), fill="#d8c6a8", outline="#b29c80")
        p.line((x+5,4,x+7,4), fill=DARK_WOOD)
    p.rectangle((32,1,62,11), fill=WOOD, outline=WALNUT)
    for x,y in ((39,0),(36,2),(34,4)):
        p.rectangle((x,y,x+18,y+6), fill="#e5dbbc", outline="#718677")
        p.line((x+2,y+1,x+16,y+1), fill=MINT)
    p.polygon([(32,8),(54,8),(60,5),(62,5),(62,11),(32,11)], fill="#bc926a", outline=WALNUT)
    p.line((35,9,52,9), fill="#d9b385")
    return image


def counting_tray():
    image = canvas((25, 12))
    p = ImageDraw.Draw(image)
    p.polygon([(1,8),(10,0),(13,0),(24,9),(24,11),(20,10),(3,11)], fill=ENAMEL, outline=DEEP)
    p.polygon([(4,8),(11,2),(20,8)], fill="#567d6a")
    p.line((5,9,19,9), fill=MINT)
    for x,y in ((10,6),(13,4),(16,6)):
        p.line((x,y,x+1,y), fill=CREAM)
    p.line((1,11,8,7), fill=WALNUT, width=2)
    p.line((2,10,5,8), fill=BRASS)
    p.line((6,8,10,6), fill="#c7cbbb", width=2)
    return image


def pen_cradle():
    image = canvas((28, 10))
    p = ImageDraw.Draw(image)
    p.rounded_rectangle((0,1,27,9), radius=2, fill="#729582", outline=DEEP)
    p.rectangle((4,2,23,6), fill="#456a5d")
    for x in (1,24):
        p.line((x,5,x+1,2,x+2,2), fill=IVORY)
    p.line((2,7,25,7), fill=MINT)
    p.line((2,8,25,8), fill=BRASS)
    return image


def enamel_dish():
    image = canvas((23, 13))
    p = ImageDraw.Draw(image)
    p.ellipse((1,2,21,12), fill="#b8b59c", outline="#787e6c")
    p.ellipse((0,0,22,10), fill=CREAM, outline=DEEP)
    p.ellipse((2,1,20,9), fill=IVORY, outline=MINT)
    p.arc((4,2,18,8), 185, 290, fill=CREAM)
    return image


def bag_station():
    image = canvas((24, 19))
    p = ImageDraw.Draw(image)
    p.rectangle((0,11,23,18), fill=WOOD, outline=WALNUT)
    for x,y in ((5,0),(3,3),(1,6)):
        p.polygon([(x+1,y),(x+11,y),(x+12,14),(x,14)], fill="#c39867", outline="#846749")
        p.rectangle((x,y+1,x+11,y+3), fill="#d6ad7d", outline="#a7825a")
    cross(p,7,11,2,1,DEEP,None)
    p.ellipse((15,9,22,14), fill=MINT, outline=DEEP)
    p.ellipse((17,10,20,12), fill=WALNUT)
    p.line((1,15,22,15), fill="#dbb58a")
    p.rectangle((18,13,20,17), fill=ENAMEL)
    p.point((19,15), fill=CREAM)
    return image


def bottle_carrier():
    image = canvas((35, 21))
    p = ImageDraw.Draw(image)
    p.rectangle((0,10,34,20), fill="#a38260", outline=DARK_WOOD)
    handle = [(1,13),(1,6),(5,2),(9,1),(26,1),(30,2),(33,6),(33,12)]
    p.line(handle, fill=DARK_WOOD, width=3)
    p.line(handle, fill="#d0a778")
    for x,w,h in ((3,6,13),(11,6,11),(20,5,9)):
        bottle(p,x,17,w,h)
    p.rectangle((27,12,32,16), fill="#957252", outline=WALNUT)
    p.rectangle((0,17,34,20), fill=WOOD, outline=WALNUT)
    p.line((2,18,32,18), fill="#d3af7f")
    return image


def first_aid_cabinet():
    image = canvas((20, 20))
    p = ImageDraw.Draw(image)
    p.rounded_rectangle((0,0,18,19), radius=2, fill="#c9bda3", outline=DARK_WOOD)
    p.line((2,1,16,1), fill=CREAM)
    p.rounded_rectangle((1,3,17,17), radius=1, fill=IVORY, outline="#a49379")
    cross(p,9,10,4,1,JADE,None)
    for y in (6,13):
        p.line((1,y,1,y+2), fill="#997a4c")
    p.rectangle((16,9,19,11), fill=BRASS, outline="#857052")
    return image


def dial_scale():
    image = canvas((25, 40))
    p = ImageDraw.Draw(image)
    for x in (3,19):
        p.rectangle((x,36,x+3,39), fill=WOOD, outline=DARK_WOOD)
    p.polygon([(3,27),(21,27),(24,33),(24,37),(0,37),(0,33)], fill=ENAMEL, outline=DEEP)
    p.line((2,34,22,34), fill=MINT)
    for y in (30,32):
        p.line((4,y,20,y), fill=DEEP)
    p.rectangle((10,12,14,27), fill=ENAMEL, outline=DEEP)
    p.line((11,16,11,25), fill=MINT)
    p.ellipse((3,0,21,17), fill="#caba9d", outline=DARK_WOOD)
    p.ellipse((5,1,19,15), fill=CREAM, outline="#a69e88")
    for x,y in ((7,8),(8,5),(12,3),(16,5),(17,8),(12,13)):
        p.point((x,y), fill=DEEP)
    p.line((12,9,14,4), fill="#aa6251")
    p.point((12,9), fill=WALNUT)
    return image


def pedal_bin():
    image = canvas((17, 22))
    p = ImageDraw.Draw(image)
    p.rectangle((4,18,6,21), fill=STEEL_EDGE)
    p.rectangle((11,18,13,21), fill=STEEL_EDGE)
    p.rounded_rectangle((1,4,15,19), radius=3, fill="#8a9a8e", outline="#566961")
    p.line((3,7,3,15), fill="#afb7a4")
    p.line((13,8,13,16), fill="#74867b")
    p.ellipse((0,1,16,8), fill=ENAMEL, outline=DEEP)
    p.arc((2,2,14,6), 180, 310, fill="#c2c8ac")
    p.line((6,0,10,0), fill=STEEL_EDGE)
    p.rectangle((6,17,11,20), fill=STEEL_EDGE, outline=DEEP)
    p.line((7,18,10,18), fill="#c2c3ad")
    return image


def bake():
    shelf = low_shelf()
    shelf.alpha_composite(boxed_medicine(), (9, 5))
    shelf.alpha_composite(dressings(), (10, 21))

    prep = workbench()
    prep.alpha_composite(drawer_bank(), (4, 30))
    prep.alpha_composite(counting_tray(), (53, 15))
    prep.alpha_composite(bottle_carrier(), (116, 6))

    displays = canvas((99, 26))
    displays.alpha_composite(enamel_dish(), (1, 12))
    displays.alpha_composite(pen_cradle(), (24, 14))
    displays.alpha_composite(bag_station(), (69, 0))

    atlas = canvas((256, 96))
    for sprite, origin in (
        (shelf, (0, 0)), (prep, (87, 0)), (displays, (0, 52)),
        (first_aid_cabinet(), (102, 52)), (dial_scale(), (125, 52)),
        (pedal_bin(), (153, 52)),
    ):
        atlas.alpha_composite(sprite, origin)
    atlas.save(HERE / "pharmacy_fittings.png")


if __name__ == "__main__":
    bake()
