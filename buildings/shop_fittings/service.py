from pixel_parts import (
    Piece,
    canvas,
    board,
    native_frame,
    INK,
    TRIM,
    CREAM,
    LIGHT,
    FRAME,
    GLINT,
    CORAL,
    JADE,
    GOLD,
    WOOD,
    OAK,
    BROWN,
    TEAL,
    RED,
    COAL,
    LEAF,
)


def sealed_carton():
    image, d = canvas(21, 20)
    kraft, seam = "#c29a72", "#82644d"
    d.polygon([(0,2),(1,0),(18,0),(20,2),(20,18),(18,19),(1,19),(0,18)],
              kraft, seam)
    d.polygon([(1,5),(1,2),(2,1),(18,1),(19,2),(19,5)], "#deba8d")
    d.line((1,6,19,6), "#977456")
    d.line((2,3,18,3), "#b39470")
    d.polygon([(9,1),(12,1),(13,5),(10,5)], "#f1d5a0")
    d.rectangle((10,6,13,10), fill="#e4c99b")
    d.rectangle((2,10,8,15), fill="#f0ddbc", outline="#9a795c")
    d.line((4,12,7,12), "#8b755f")
    d.point((4,14), "#b69067")
    d.line((18,7,18,17), "#ac815e")
    for x in (14,16):
        d.line((x,14,x,16), "#a18262")
    d.line((2,18,17,18), "#b08865")
    return image


def open_carton():
    image, d = canvas(29, 26)
    edge = "#88684e"
    d.polygon([(4,10),(8,5),(21,5),(24,10),(24,24),(22,25),(5,25)],
              "#bd926b", edge)
    d.polygon([(5,10),(8,5),(20,5),(23,10),(20,15),(8,15)], "#82654e",edge)
    d.polygon([(8,6),(5,2),(7,0),(18,0),(21,5)],"#d0a883",edge)
    d.line((8,1,17,1),"#efcda0")
    d.polygon([(6,7),(6,12),(2,16),(0,12)],"#dfb68c",edge)
    d.polygon([(21,6),(25,9),(28,12),(26,16),(22,13)],"#d2a37b",edge)
    d.line((6,23,22,23),"#ac815d")
    d.rectangle((7,18,14,22), fill="#efddbc",outline="#9a795c")
    d.line((9,20,12,20),"#997a5b")
    return image


def carton_flap():
    image,d = canvas(25, 9)
    d.polygon([(2,0),(21,0),(24,5),(23,7),(0,8),(0,6)],"#d6ae86","#8b6d53")
    d.line((3,1,20,1),"#ebc89c")
    d.line((2,7,22,6),"#bb906d")
    return image


def supply_bottle():
    image,d = canvas(6,10)
    d.rounded_rectangle((1,0,4,2),1,fill="#799da0",outline="#536d70")
    d.polygon([(1,3),(4,3),(5,5),(5,8),(4,9),(1,9),(0,8),(0,5)],
              "#80a9aa","#4d7175")
    d.line((1,5,1,7),"#bdd1ba")
    d.rectangle((2,6,4,7), fill="#e5d7ac")
    return image


def crate_back(color, light, edge, inside):
    image,d = canvas(26,15)
    d.polygon([(0,5),(3,0),(22,0),(25,5),(24,13),(22,14),(2,14)],
              color,edge)
    d.polygon([(2,5),(4,2),(21,2),(23,5),(21,8),(3,8)],inside,edge)
    d.line((4,1,21,1),light)
    d.line((3,5,5,3),light)
    return image


def crate_face(color,light,edge):
    image,d = canvas(26,9)
    d.rounded_rectangle((0,0,25,8),1,fill=color,outline=edge)
    d.line((1,1,24,1),light)
    d.rounded_rectangle((9,2,16,4),1,fill=edge)
    d.line((10,4,15,4),light)
    for x in (3,6,19,22):
        d.line((x,3,x,6),edge)
    d.line((2,7,23,7),color)
    return image


def crate(color,light,edge,inside):
    image = crate_back(color,light,edge,inside)
    image.alpha_composite(crate_face(color,light,edge),(0,6))
    return image


def hand_truck():
    image,d = canvas(25,48)
    rim,red,lit = "#814e46","#af6554","#d09477"
    for x in (0,18):
        d.rounded_rectangle((x,32,x+6,44),2,fill="#566360",outline="#424d4a")
        d.line((x+1,35,x+1,41),"#79837b")
        d.ellipse((x+2,37,x+5,40),fill="#b7b9a7",outline="#6c7971")
    d.line((4,39,20,39),"#69746c",width=2)
    d.rounded_rectangle((4,0,20,40),4,outline=rim,width=3)
    d.line([(5,34),(5,6),(7,2),(17,2),(19,6),(19,34)],red)
    d.line((8,1,16,1),lit)
    d.line((5,6,5,24),lit)
    for y in (13,24,34):
        d.rectangle((6,y,18,y+2), fill=rim)
        d.line((7,y,17,y), lit)
    d.polygon([(4,40),(20,40),(24,44),(24,46),(22,47),(2,47),(0,46),(0,44)],
              "#a9ad9d","#707b71")
    d.line((2,44,22,44),"#d2d1bc")
    return image


def maintenance():
    img, d = canvas(14, 41)
    d.line((9, 0, 4, 33), BROWN, width=3)
    d.line((9, 1, 5, 30), OAK)
    d.rectangle((3, 30, 8, 33), TEAL, outline=FRAME)
    for x, y in ((0, 39), (3, 40), (6, 39), (10, 40), (13, 38)):
        d.line([(5, 33), ((x + 5) // 2, 36), (x, y)], TRIM, width=3)
        d.line([(5, 33), ((x + 5) // 2, 36), (x, y - 1)], CREAM)
    mop = Piece("Mop", img, (10, 4))
    img, d = canvas(24, 19)
    d.arc((4, 0, 21, 16), 180, 355, FRAME, width=2)
    d.polygon([(1, 6), (22, 6), (20, 17), (18, 18), (5, 18), (3, 16)], TEAL, FRAME)
    d.ellipse((0, 4, 23, 10), GLINT, outline=FRAME)
    d.ellipse((3, 5, 16, 8), COAL, outline=TEAL)
    d.rounded_rectangle((14, 4, 22, 11), 2, fill=CORAL, outline=RED)
    for x in (16, 18, 20):
        d.line((x, 6, x, 8), RED)
    bucket = Piece("WringerBucket", img, (20, 7))
    img, d = canvas(16, 24)
    d.polygon([(6, 0), (12, 0), (15, 22), (12, 22), (9, 7), (4, 22), (0, 23), (4, 3)], GOLD, BROWN)
    d.polygon([(5, 1), (11, 1), (12, 22), (0, 22)], "#ddba72", BROWN)
    d.line((6, 3, 9, 3), BROWN)
    d.polygon([(7, 8), (10, 15), (3, 15)], LIGHT, BROWN)
    d.point((7, 13), RED)
    d.line((3, 19, 10, 19), BROWN)
    return [mop, bucket, Piece("WetFloorSign", img, (14, 6))]


JADE_CRATE = ("#829b86", "#b1bf9f", "#526e60", "#586f62")
CORAL_CRATE = ("#b97966", "#dfaa87", "#895f51", "#936c5a")


def return_bottle(glass, shade, glint):
    image,d = canvas(6,14)
    d.rectangle((2,0,3,4), fill=shade)
    d.line((2,1,3,1), "#d4bb8c")
    d.polygon([(2,4),(3,4),(4,6),(5,8),(5,12),(4,13),(1,13),(0,12),(0,8),(1,6)],
              glass,shade)
    d.line((1,8,2,6),glint)
    d.line((1,9,1,11),glint)
    return image


def service_parts():
    return [
        Piece("ShippingFlap", carton_flap()),
        Piece("SupplyBottle", supply_bottle()),
        Piece("CoralCrate", crate(*CORAL_CRATE)),
        Piece("BottleCrateBack", crate_back(*JADE_CRATE)),
        Piece("BottleCrateRail", crate_face(*JADE_CRATE[:3])),
        Piece("CellarGreenBottle", return_bottle("#67846a","#456352","#a3b29a")),
        Piece("CellarAmberBottle", return_bottle("#a47b56","#75573f","#d9aa76")),
    ]


def service():
    closed = sealed_carton()
    stacked, _ = canvas(31, 37)
    empty = crate(*JADE_CRATE)
    nested, _ = canvas(26, 23)
    bottled, _ = canvas(27, 34)
    bottles = (
        ("CoralCrate", 0, 19),
        ("BottleCrateBack", 0, 7),
        ("CellarGreenBottle", 2, 0), ("CellarAmberBottle", 10, 0), ("CellarGreenBottle", 18, 0),
        ("CellarAmberBottle", 4, 4), ("CellarGreenBottle", 12, 4), ("CellarAmberBottle", 19, 4),
        ("BottleCrateRail", 0, 13),
    )
    open_stock = (("SupplyBottle", 6, 3), ("SupplyBottle", 13, 3), ("SupplyBottle", 18, 7),
                  ("SupplyBottle", 10, 8), ("ShippingFlap", 2, 12))
    dolly = hand_truck()
    result = [
        Piece("SealedCarton", closed, (19, 8)),
        Piece("OpenCarton", open_carton(), (20, 9), stock=open_stock),
        Piece("StackedCartons", stacked, (28, 10), stock=(("SealedCarton", 1, 17), ("SealedCarton", 6, 0))),
        Piece("EmptyCrate", empty, (24, 8)),
        Piece("NestedCrates", nested, (24, 8), stock=(("EmptyCrate", 0, 8), ("EmptyCrate", 0, 0))),
        Piece("BottleCrates", bottled, (25, 9), stock=bottles),
        Piece("HandTruck", dolly, (17, 10)),
        Piece("LoadedHandTruck", dolly, (20, 11), stock=(("SealedCarton", 2, 22),)),
    ]
    for state in ("Empty", "Loaded"):
        img = native_frame("street_props/commercial/" + state + "StockCage_Art.png")
        result.append(Piece(state + "StockCage", img, (24, 11)))
    result.extend(maintenance())
    return result
