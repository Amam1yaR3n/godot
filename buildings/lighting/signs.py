"""Street-facing sign faces in building-local pixels and their lit ink palettes."""
from PIL import Image, ImageColor, ImageFilter
import numpy as np


# Each sign specifies its reflected hue, then a palette for its face.
# Each swatch pairs an original ink with the colour of its lit glass or lettering.
# Dark lettering on backlit panels is left open so its one-pixel strokes stay crisp.
SAILFISH = ("Shack", None, "6ed9d0", {"507d80": "4aabb5", "d8caa3": "caffed", "83aaa3": "8be5da"})
FUEL_BADGE = ("Canopy/Art", None, "ffaa72", {"f6e4be":"ffe9bb", "f1bd78": "ffd783", "efad8c": "ffab75", "d98672": "ef866d"})
ANIMATED_SIGNS = {
    "CoastalBarbershopFront": ["PoleBrackets/Stripes"],
    "CoastalBarbershopSide": ["PoleBrackets/Stripes"],
}

SIGNS = {
    "MagpieSilverFront": [("SilverShop", (-130,-83,130,-40), "eed4ad", {"e4cdad":"f2e2ba"})],
    "MorrowTrinketsFront": [("ResaleHall", (-130,-83,130,-40), "d8ba8c", {"e3ceb0":"f2e2ba"})],
    "OrlaGoldFront": [("GoldHall", (-130,-83,130,-40), "f0c88a", {"d4ab69":"f2e2ba"})],
    "TavenFront": [
        ("Watchmaker", (-57,-56,51,-18), "f5d29a", {"eed09a":"f6d69b", "c39b60":"cba76c", "eaddbd":"8c775b"}),
    ],
    "BeachPalmRxFront": [
        ("Dispensary", (-40,-44,44,-25), "ffda9e", {"f4dfb7":"ffe7b7"}),
        ("Dispensary", (-62,-77,-36,-52), "a3e4bc", {"67a583":"a5edbf"}),
    ],
    "PalmRxFront": [
        ("Pharmacy", (-42, -45, 42, -27), "ffda9e", {"f4dfb7":"ffe7b7"}),
        ("Pharmacy", (-40, -82, -15, -56), "a3e4bc", {"67a583":"a5edbf"}),
    ],
    "BayPantryFront": [
        ("Pantry", (-50, -54, 50, -27), "ffd58a", {"ffe8b7": "ffdfa8", "dd9d50": "ffb66c"}),
    ],
    "RioCinemaFront": [
        ("RioSign", None, "55e8cb", {"f3e2be": "bcfff1", "54817c": "267571", "ca8c78": "fc806f", "dc9c83": "ffa68a"}),
        ("Marquee", None, "ffad64", {"f3e2be": "ffdfae", "c9bca1": "f7d5a1", "f6dc9d": "fff3ce", "927454": "cb7659", "9c795c": "cc7a5c"}),
    ],
    "CoastalBarbershopFront": [
        ("Shop", (-52, -31, 7, -13), "9ae2d0", {"f5e3b9": "ceffe6", "ba9d77": "8aba97"}),
        ("PoleBrackets", (4, -27, 17, -14), "84e9ff", {"eddfbf": "c9f5ff", "fff0d0": "f1fffc"}),
    ],
    "LaundromatFront": [
        ("DrumSign", (-61, -56, -25, -26), "e79aee", {"cc8d77": "965782", "fff1ce": "fff2fc", "ecdfc3": "e9c5ff"}),
    ],
    "BikeRentalFront": [
        ("WheelSign", (10, -66, 53, -32), "8ce5b6", {"c79d67": "ffc375", "9e805a": "bb8454", "49645f": "326c68", "efe1c1": "c8ffdc"}),
    ],
    "SurfShopFront": [
        ("Shop", (-55, -34, 3, -22), "69d9e2", {"e5bf85": "8bdbe1", "8ca993": "e4fffb"}),
    ],
    "ConchaBakeryFront": [("Facade*", (-83,-57,34,-24), "f2c8b2", {"f2e2c7":"ffe7cd", "e7b89c":"ffd2ac"})],
    "CubanBakeryFront": [
        ("Facade1", (-85, -48, 36, -28), "ffad64", {"fae9c9": "ffd3a0", "ebc684": "ffad69"}),
    ],
    "DinerFront": [
        ("Facade1", (-130, -92, -9, -52), "ff7992", {"bf6957": "ac435b", "fff0d1": "ffe7bd", "eab457": "ffad51", "fff1b4": "fff5bf", "ffe4b8": "ffcfa0"}),
    ],
    "HardwareFlatsFront": [
        ("Building", (-84, -30, 71, -13), "ffc071", {"deb982": "f8be70", "f3d9a6": "ffe2a5"}),
    ],
    "SideBRecordsFront": [
        ("RecordShop", (-121,-105,25,-57), "f2bd9e", {"f2dfba":"ffe0bb","c59499":"f5b8b4"}),
    ],
    "TallySalvageFront": [
        ("Building", (-16,-32,57,-9), "eac296", {"f1d8a9":"ffddab","ecd09d":"eac08a"}),
    ],
    "BrassBallPawnFront": [
        ("Pawnshop", (-20,-46,50,-20), "f7c69d", {"f5e0b9":"ffe6b9","e4c399":"f7c799"}),
    ],
    "ShellGalleryFront": [
        ("Gallery", (-7,-26,64,-7), "eac99b", {"f5e3c4":"ffe5be","c7a67a":"ddbe90"}),
    ],
    "BayExchangeFront": [
        ("BankCanopy", (-46,-17,32,9), "ffc697", {"f6e3be":"ffddad","edcf9f":"f7c792","ead4b0":"f8c894"}),
    ],
    "CityBankFront": [
        ("BankingHall", (-67,-38,42,-6), "e0bf91", {"f2dba8":"ffe0a8"}),
    ],
    "CoveSavingsFront": [
        ("Branch", (-40,-51,22,-16), "bfe4bc", {"f7e4ba":"ecffe0","dfc89e":"d3e8b3","d8ba89":"f3cf97"}),
        ("Branch", (34,-12,48,2), "8bcfd6", {"8caeb1":"9bd6d6","dbe0ba":"eaf4cc"}),
    ],
    "ApexCentralFront": [
        ("Workshop", (5,-40,94,-10), "ffd8a2", {"efdbaf":"ffe6bc","ddc097":"f1d19f"}),
    ],
    "ApexLagoonFront": [
        ("Workshop", (5,-40,95,-10), "c9ebcd", {"efdbaf":"fff1ce","c6c8a8":"d5dfbc"}),
    ],
    "ApexHarborFront": [
        ("Workshop", (5,-40,94,-10), "ffd0a5", {"efdbaf":"ffe7b7","dab074":"ffc88d","b9ac93":"e2c7aa"}),
    ],
    "ApexRidgeFront": [
        ("Workshop", (5,-39,94,-10), "ffdcac", {"efdbaf":"ffe9bf","c9bfa3":"eed7ac"}),
    ],
    "ApexCustomsFront": [
        ("Workshop", (4,-39,92,-11), "ffd1a0", {"f6e0b7":"ffe4bc","c98369":"fa9c79","d6c19c":"e9c19d"}),
    ],
    "AutoRepairSide": [
        ("Office", (-35,32,48,51), "ffb285", {"f4dfb4":"ffdeb0", "ba8067":"e69677"}),
    ],
    "AutoRepairFront": [
        ("Workshop", (-6,-55,74,-35), "ffb285", {"f4dfb4":"ffdeb0", "ba8067":"e69677"}),
    ],
    "SouvenirShopFront": [
        ("RoofAndLobster", (-59, -30, 7, -14), "f68ba3", {"b57561": "9b5269", "fff0cd": "ffdfda", "ecd4a8": "ed94a2"}),
    ],
    "BeachSnackKioskFront": [
        ("Kitchen", (-24, -81, 25, -61), "ffaf56", {"dd9b61": "ffbf69", "e5a264": "f99e43", "dc925a": "ec813e", "f3d7a2": "ffe1a5", "f6ddb0": "fff0bc"}),
    ],
    "BaitCharterShackFront": [SAILFISH],
    "BaitCharterShackSide": [SAILFISH],
    "BaitCharterShackBack": [SAILFISH],
    "GasStationFront": [FUEL_BADGE,
        ("Store/Art", (-124, -84, -28, -59), "ffbd86", {"ffeaca": "ffecd2", "f1bd78": "ffd68d", "efad8c": "ffac7c"}),
    ],
    "GasStationSide": [FUEL_BADGE],
    "GasStationBack": [FUEL_BADGE],
    "DockFishMarketFront": [
        ("ColdStore", (-37, -40, 8, -25), "69ded8", {"f4e2be": "a3f6ef", "c1c5ad": "68cdc6", "a2aa99": "44afb5"}),
    ],
    "BayviewHospitalFront": [("StairTower", None, "b8ecdf", {"f5e5bd":"e2ffed"}),
                            ("Reception", None, "b8edeb", {"52797b":"b9f8f3"}),
                            ("EmergencyCanopy", None, "ffb69b", {"f6dbb1":"ffe1ac"})],
    "CountySheriffFront": [("Portico", None, "f3d597", {"f2dfb0":"ffe8ae","e9c77e":"f8d994"})],
    "PixelPierFront": [("GameHall", None, "eac3e5", {"eaa28d":"ffc4ab", "f4dfb0":"ffebbc", "f3d7a3":"c5e9fd", "90b7b4":"93d4df"})],
    "HeronPuttFront": [("TicketHut", (-87,-69,-24,-44), "ffccae", {"a76762":"ffc3a0", "cc9386":"f9c0b1"})],
    "EightBallFront": [("BilliardRoom", None, "e1ebb7", {"f5e4bd":"eaffe0", "f6dda9":"ffdb98"})],
    "SloopTavernFront": [("Taproom", None, "ffd292", {"f7dfbc":"ffe9bb", "eac68a":"f5dba1", "f2db9e":"ffdc9e", "dab88a":"edc08f"})],
    "HeadlandRangeFront": [("Clubhouse", (-29,-45,51,-13), "f7d291", {"f3dfb1":"ffe6a9", "e5ce9e":"e9d6a6"})],
    "UpstairsGymFront": [
        ("TrainingHall", (-74,-25,13,-10), "abef84", {"f6e7c1":"d6ffad", "e5c88d":"ddf694"}),
    ],
    "CoastalBarbershopSide": [
        ("PoleBrackets", None, "84e9ff", {"eddfbf": "c9f5ff", "fff0d0": "f1fffc"}),
    ],
    "ProduceMarketBack": [("Grocery", (4,-40,93,-17), "c9ecb0", {"f1dfac":"e6ffc4", "e5a254":"ffbf74"})],
    "ProduceMarketFront": [
        ("Grocery", (-76, -59, -45, -32), "ffac54", {"e7a15e": "ffa448", "f5c781": "ffde87", "7d935e": "a4d87a"}),
    ],
    "RewornFront": [
        ("ThriftShop", (-42,-47,42,-17), "edc1a6", {"f7e6bf":"ffe6c6", "eac69c":"ffd6a7", "ebc9a0":"ffdcad"}),
    ],
    "DayshiftFront": [
        ("Outfitter", (-50,-52,52,-23), "efcb92", {"dcb36d":"ffd394", "f2d192":"ffe0b0"}),
    ],
    "MarlinLiquorsFront": [
        ("Shop", (-77,-50,77,-25), "ffce9b", {"f0ddb6":"ffe3b6"}),
        ("Shop", (-33,-85,41,-51), "9bdfd6", {"62908c":"8cd2c9", "88aba3":"c5e7ce"}),
    ],
    "PalmArcadeFront": [
        ("WestWing", (-198,-14,-122,8), "ffe0af", {"f5e3bc":"ffe7c1", "e4bc83":"e6bc8b"}),
    ],
    "PalmPressFront": [
        ("Coffeehouse", (-65,-55,65,-30), "ffe2ad", {"f8e8c9":"ffe7bf", "cea26e":"f8c887"}),
    ],
    "TideTerraceFront": [
        ("DiningRooms", (-65, -34, 65, -8), "e6d7a8", {"f5e3bb":"ffe4b2", "e5bd91":"ffcc9e"}),
    ],
    "RedRoostFront": [
        ("Kitchen", (-78, -85, -32, -23), "ffd098", {"f9e6c6":"ffddaf", "f2c478":"ffce87"}),
        ("Kitchen", (-26, -36, 78, -14), "ffb28a", {"ffedcb":"ffe4bd"}),
    ],
    "GullBurgerFront": [
        ("Restaurant", (-57, -76, 57, -26), "ffbf70", {"e9bb67": "ffce82", "f7d992": "ffe2ad"}),
    ],
    "FreshSupermarketFront": [
        ("Market", (-72, -53, 72, -15), "cfdd9c", {"f5e2b8": "e1eac2", "ba6351": "ff8d6c"}),
    ],
    "CitrusMarketFront": [
        ("MarketAwning", (-22, -17, 23, 3), "ffad50", {"dc984e": "ffa147", "8d9c78": "a7d380", "e6ceb0": "e4d5a3"}),
    ],
    "CornerBooksFront": [
        ("ReadingRooms", (31, 1, 50, 14), "b998ec", {"535d74": "616399", "f3dfbe": "f5e4ff"}),
    ],
    "CornerMartFront": [
        ("Shop", None, "ffcf92", {"f8e3b8": "ffeec6", "ad594b": "d9795e", "fff0cc": "fff4da"}),
    ],
    "IbisClubBack": [("StageRoof", None, "ffc59c", {"f4dbac":"ffe2b1"})],
    "IbisClubFront": [
        ("Marquee", (-16, -57, 17, -23), "f9a2bb", {"567a70": "476683", "e6a48a": "ffa5be", "efc09e": "ffdcbb"}),
        ("Marquee", (-50, -24, 51, -8), "dc95d3", {"f9e6c6": "ecc4ee", "e9c782": "c885b6"}),
    ],
    "KayakRentalFront": [
        ("RentalHut", (-71, -37, -34, -26), "7cd9b8", {"eedbb8": "abe9ce", "b99166": "61bbac"}),
    ],
    "PalmNurseryFront": [
        ("Shop", (-64, -27, -24, -17), "96d27e", {"ebdbbc": "bce9a7", "779569": "57974f"}),
    ],
    "WalkupCoffeeFront": [
        ("CoffeeBar", (-56, -60, 56, -31), "ffe0a2", {"f7e3b7":"ffdfac", "f4d6a4":"fbd39e"}),
        ("CoffeeBar", (64, -21, 77, -7), "ffc383", {"a77a58": "906448", "f3dfbe": "ffe9af"}),
    ],
    "WalkupCoffeeBack": [
        ("CoffeeBar", (-56, -60, 56, -31), "ffe0a2", {"f7e3b7":"ffdfac", "f4d6a4":"fbd39e"}),
        ("CoffeeBar", (-77, -63, -64, -50), "ffc383", {"a77a58": "906448", "f3dfbe": "ffe9af"}),
    ],
    "RidgeArmsFront": [
        ("TimberShop", (-32,-64,33,-27), "e4b27d", {"d8b382":"c99e71", "ae754e":"e3b67a"}),
    ],
    "CoralCornerFront": [
        ("Homes", (24,-37,74,-22), "f4b8a4", {"f5dab9":"ffdbb6"}),
    ],
    "PhaseElectronicsFront": [
        ("Showroom", (-76,-46,73,-18), "ffd5a4", {"f4e1c1":"ffedc4", "dda05e":"ffba72"}),
        ("Showroom", (-71,-13,-28,9), "8bbfcc", {"93b4b6":"a0d7da", "7e9c9f":"77aeba", "e0d2ae":"ebe6c7"}),
    ],
    "LumaSalonFront": [
        ("Salon", (-76,-54,-18,-22), "f4be9c", {"f5e2b8":"ffe2b6", "f0cea1":"ffc7a7"}),
        ("Salon", (-2,-24,36,10), "e9c18e", {"f4ddab":"ffe3aa"}),
    ],
    "TerraceMallFront": [
        ("Mall", (146, 15, 234, 33), "f7d494", {"f5dfae":"ffe7ac", "e7c990":"f8d484"}),
        ("Mall", (-34, -146, 35, -133), "77dccb", {"527b74": "376f79", "faf0d4": "cafff0", "e4c58c": "dfaa72"}),
    ],
    "ShopRowFront": [
        ("Building", (-19, -49, 20, -28), "ffb771", {"e8bc76": "ffc889", "be9569": "ef9e6b", "65887c": "8be5cf"}),
    ],
    "SportFlagshipFront": [
        ("Flagship", (32, -47, 98, -14), "86d7ff", {"f3dfbe": "a8e4ff"}),
    ],
    "CoastMotorsFront": [
        ("Showroom", (34,-33,107,-9), "9edac8", {"f3dfb4":"cfeadc","e1c394":"d9c9a6"}),
        ("HandoverRoof", (126,-20,198,-5), "c2e1bb", {"f6e5c5":"ecf9c7"}),
    ],
    "DecoBeachHotelFront": [
        ("HotelSignTower", (-13, -115, 14, -27), "62d9c9", {"638982": "226d74", "f4e8ce": "afffef", "deca99": "e9b377"}),
    ],
    "MotelFront": [
        ("Reception/Art", (-189, -42, -166, 23), "ff998a", {"d78271": "a95a69", "fff0cf": "ffded2", "e99b83": "fd9d89"}),
    ],
    "HarborIcePlantFront": [
        ("IceMachine", (-45, -6, -16, 7), "82dcff", {"f1e7cd": "b3f2ff"}),
    ],
}


# These mounted signs keep their printed front as their building turns. Move the
# emissive ink bounds by the same projected mount displacement as the artwork.
MOUNTED_SIGNS = {
    "CornerMart": ("Shop", (0, 31)),
    "BikeRental": ("WheelSign", (31, 31)),
    "Laundromat": ("DrumSign", (-43, 33)),
    "RioCinema": ("RioSign", (-44, 31)),
    "SurfShop": ("Shop", (-26, 32)),
    "BeachSnackKiosk": ("Kitchen", (0, -5)),
    "Diner": ("Facade1", (-70, 32)),
    "CubanBakery": ("Facade1", (-25, 75)),
    "ProduceMarket": ("Grocery", (-62, 50)),
    "Motel": ("Reception/Art", (-178, 89)),
}

for building, (layer, (mx, my)) in MOUNTED_SIGNS.items():
    original = next(entry for entry in SIGNS[building + "Front"] if entry[0] == layer)
    _, bounds, hue, palette = original
    for view, (x, y) in (("Back", (-mx, -my)), ("Side", (-my, mx))):
        shifted = None
        if bounds:
            l, t, r, b = bounds
            dx, dy = x - mx, round(.6 * y) - round(.6 * my)
            shifted = (l + dx, t + dy, r + dx, b + dy)
        # Some facades are cut into narrow Y-sorted strips through the sign.
        match = "Facade*" if layer == "Facade1" else layer
        SIGNS.setdefault(building + view, []).append((match, shifted, hue, palette))

for view, bounds in (("Back", (-14, -166, 15, -68)), ("Side", (-53, -128, -33, -39))):
    layer, _, hue, palette = SIGNS["DecoBeachHotelFront"][0]
    SIGNS["DecoBeachHotel" + view] = [(layer, bounds, hue, palette)]


SIGNS["HighwaySavingsFront"] = SIGNS["BluffSavingsFront"] = SIGNS["CoveSavingsFront"]


def sign_emission(scene_name, layer_name, art, origin):
    core = None
    emitters = []
    for layer, bounds, hue, palette in SIGNS.get(scene_name, ()):
        if layer_name != layer and not (layer == "Facade*" and layer_name.startswith("Facade")):
            continue
        if core is None:
            core = np.zeros((art.height, art.width, 4), dtype=np.uint8)
        left, top = origin
        region = (0, 0, art.width, art.height)
        if bounds:
            x, y, r, b = bounds
            region = (max(0, x-left), max(0, y-top), min(art.width, r-left), min(art.height, b-top))
        x, y, r, b = region
        if x >= r or y >= b:
            continue
        source = np.asarray(art.crop(region))
        dest = core[y:b, x:r]
        lit_pixels = np.zeros(source.shape[:2], dtype=bool)
        for ink, lit in palette.items():
            matches = np.all(source == (*ImageColor.getrgb("#" + ink), 255), axis=2)
            lit_pixels |= matches
            dest[matches] = (*ImageColor.getrgb("#" + lit), 255)

        if lit_pixels.any():
            emitters.append((left+x, top+y, lit_pixels, "#" + hue))

    if core is None or not core[:, :, 3].any():
        return None, []
    face = Image.fromarray(core)
    # Blur premultiplied colours so neighbouring red and blue tubes cast their
    # own hue. Clip bounced light to this sprite's visible architecture.
    bounce = face.convert("RGBa").filter(ImageFilter.GaussianBlur(2.4)).convert("RGBA")
    alpha = np.minimum(np.asarray(bounce.getchannel("A")) // 2, np.asarray(art.getchannel("A")))
    bounce.putalpha(Image.fromarray(alpha))
    return Image.alpha_composite(bounce, face), emitters
