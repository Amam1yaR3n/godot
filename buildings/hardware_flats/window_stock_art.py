"""Four stocked bays for the original 93 by 28 pegboard opening."""
from PIL import Image, ImageDraw
from window_stock import goods, on_shelf, prop


def cabinet(tone):
    window = Image.new("RGBA", (93, 28), tone)
    pen = ImageDraw.Draw(window)
    for x in range(3, 92, 5):
        for y in range(3, 22, 5):
            pen.point((x, y), "#827867")
    pen.rectangle((0, 25, 92, 27), fill="#896e56")
    pen.line((0, 25, 92, 25), fill="#d9bc90")
    return window


def windows():
    marine = cabinet("#9b9886")
    on_shelf(marine, prop("street_props/marina/LifeRing.png", 4), 3, 24)
    on_shelf(marine, prop("street_props/working_dock/coil.png", 4), 31, 24)
    on_shelf(marine, prop("street_props/marina/coastal/AnglingPier_BaitBox.png"), 72, 24)

    garden = cabinet("#ab9c7c")
    on_shelf(garden, prop("street_props/front_yard/hose_reel.png"), 5, 24)
    spade = prop("street_props/beach_life/sand_spade.png")
    for left in (32, 45):
        on_shelf(garden, spade, left, 22)
    for left in (64, 77):
        on_shelf(garden, goods("HangingPouch"), left, 18)

    electrical = cabinet("#9e9a8c")
    for left, name in ((3,"CableCard"),(16,"CableCard"),(32,"BatteryCard"),(45,"BatteryCard")):
        on_shelf(electrical, goods(name), left, 15)
    for left, baseline in ((64,24),(77,24),(71,17)):
        on_shelf(electrical, goods("FlatCarton"), left, baseline)
    ImageDraw.Draw(electrical).line((3, 3, 54, 3), fill="#706b60")

    # A small workshop window pairs loose hand tools with boxed stock.
    repair = cabinet("#ad957b")
    d = ImageDraw.Draw(repair)
    for x in (8, 21):
        d.rectangle((x+1,7,x+4,22), "#b58658", "#6f5a48")
        d.polygon([(x-4,4),(x+4,4),(x+8,8),(x+4,7),(x+3,9),(x-4,9)],
                  "#c6c6b7", "#625c51")
    for x in (38, 50):
        d.line((x,10,x-2,21), fill="#655c50", width=4)
        d.line((x,10,x-2,21), fill="#d1cebb", width=2)
        d.line([(x-4,4),(x-4,8),(x,11),(x+4,8),(x+4,4)], fill="#e3d9c2", width=2)
    for x in (65, 78):
        on_shelf(repair, goods("TallCarton"), x, 24)
    return [marine, garden, electrical, repair]
