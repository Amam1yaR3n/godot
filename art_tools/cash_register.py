"""Narrow-counter version of the customer-side till in buildings/shop_fittings/art."""
from typing import NamedTuple
from PIL import Image, ImageDraw


class Housing(NamedTuple):
    outline: str
    face: str
    lit: str
    seam: str
    vents: str
    plinth: str
    foot: str
    rail: str
    base_shadow: str


ENAMEL = Housing("#74695b", "#dec9a9", "#f1dfbf", "#bca68a", "#ae9a82",
                 "#78978c", "#526b64", "#afbc9e", "#6b897d")
AGED_IRON = Housing("#453c36", "#746457", "#97846f", "#63564a", "#5e5147",
                    "#5d584e", "#443f38", "#ad9474", "#544b42")
OXBLOOD = Housing("#71483f", "#a76251", "#ca8a74", "#8d5549", "#864e44",
                  "#845347", "#67483d", "#c59e63", "#744c41")
SATIN_BRASS = Housing("#735a40", "#b28b53", "#d5b77b", "#9e784a", "#88693f",
                      "#8f714b", "#604d3b", "#d4b57b", "#806346")


def compact_register(opening, empty=False, *, trim, housing=ENAMEL):
    # Same two-screen-pixel pitch as CashRegister.tscn. The top margin is drawer travel.
    im = Image.new("RGBA", (36, 39))
    d = ImageDraw.Draw(im)
    rim, enamel, light = housing.outline, housing.face, housing.lit
    frame, dark = housing.foot, "#435a54"
    slide = round(9 * opening)
    top = 9 - slide
    if slide:
        d.rounded_rectangle((2, top, 33, 25), 2, fill=housing.plinth, outline=frame)
        d.rectangle((4, top+2, 31, 24), fill=dark)
        for x in (11, 18, 24):
            d.line((x, top+2, x, 23), fill="#879688")
        if not empty:
            for x,y,c in ((6,3,"#b9bcb0"),(5,6,"#caccbb"),(13,4,"#c79a7b"),(20,3,"#d9b879")):
                d.rectangle((x,top+y+1,x+2,top+y+2), fill="#8b8168")
                d.line((x,top+y,x+2,top+y), fill=c)
            d.rectangle((26, top+2, 30, top+9), fill="#a9bb92")
            d.line((27, top+5, 29, top+5), fill="#788d71")
            d.line((26, top+8, 30, top+8), fill="#d0cdb0")

    # The two feet and the case do not move with the drawer.
    for x in (3, 28):
        d.rectangle((x,35,x+4,38), fill=frame)
    d.rounded_rectangle((0,27,35,36), 2, fill=housing.plinth, outline=frame)
    d.line((2,31,33,31), fill=housing.rail)
    d.line((3,35,32,35), fill=housing.base_shadow)

    # Paper emerging from the printer, behind the sloping enamel cover.
    d.polygon([(23,18),(23,13),(25,12),(27,13),(29,12),(30,13),(30,19)],
              fill="#f4e6c9", outline="#a39780")
    d.line((25,15,28,15), fill="#c9bca2")
    d.polygon([(21,20),(23,17),(30,17),(32,19),(32,23),(21,23)], fill=enamel, outline=rim)
    d.line((24,18,29,18), fill=light)
    d.line((23,20,30,20), fill="#9b8b75")

    d.polygon([(1,25),(4,21),(6,20),(29,20),(32,22),(34,25),(34,29),
               (32,31),(3,31),(1,29)], fill=enamel, outline=rim)
    d.polygon([(3,25),(6,21),(28,21),(32,24),(32,25)], fill=light)
    d.line((4,30,31,30), fill=housing.seam)
    for x in (5, 8, 11):
        d.line((x,27,x,28), fill=housing.vents)

    d.rectangle((9,17,13,21), fill=trim, outline=rim)
    d.rounded_rectangle((2,9,21,17), 1, fill=enamel, outline=rim)
    d.rectangle((4,10,19,16), fill=dark)
    for x in (6, 12, 16):
        d.rectangle((x,11,x+2,15), outline="#c2d0ae")
    d.point((10,15), fill="#c2d0ae")
    return im
