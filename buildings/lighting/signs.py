"""Street-facing sign faces in building-local pixels and their lit ink palettes."""
from PIL import Image, ImageColor, ImageFilter
import numpy as np


# Each sign specifies its reflected hue, then a palette for its face.
# Each swatch pairs an original ink with the colour of its lit glass or lettering.
# Dark lettering on backlit panels is left open so its one-pixel strokes stay crisp.
SAILFISH = ("Shack", None, "6ed9d0", {"507d80": "4aabb5", "d8caa3": "caffed", "83aaa3": "8be5da"})
FUEL_BADGE = ("Canopy/Art", None, "ffaa72", {"f1bd78": "ffd783", "efad8c": "ffab75", "d98672": "ef866d"})
ANIMATED_SIGNS = {
    "CoastalBarbershopFront": ["PoleBrackets/Stripes"],
    "CoastalBarbershopSide": ["PoleBrackets/Stripes"],
}

SIGNS = {
    "RioCinemaFront": [
        ("RioSign", None, "55e8cb", {"f3e2be": "bcfff1", "54817c": "267571", "ca8c78": "fc806f", "dc9c83": "ffa68a"}),
        ("Marquee", None, "ffad64", {"f3e2be": "ffdfae", "c9bca1": "f7d5a1", "f6dc9d": "fff3ce", "927454": "cb7659", "9c795c": "cc7a5c"}),
    ],
    "CoastalBarbershopFront": [
        ("Shop", (-50, -28, 4, -17), "66d9ed", {"eddfbf": "bdf2ed", "889b8b": "549dab"}),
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
    "CubanBakeryFront": [
        ("Facade1", (-85, -48, 36, -28), "ffad64", {"fae9c9": "ffd3a0", "ebc684": "ffad69"}),
    ],
    "DinerFront": [
        ("Facade1", (-114, -78, -25, -53), "ff7992", {"bf6957": "ac435b", "fff0d1": "ffe7bd", "eab457": "ffad51", "fff1b4": "fff5bf"}),
    ],
    "HardwareFlatsFront": [
        ("Building", (-84, -30, 71, -13), "ffc071", {"deb982": "f8be70", "f3d9a6": "ffe2a5"}),
    ],
    "AutoRepairFront": [
        ("Workshop", (-3, -53, 73, -37), "ff966e", {"ae6354": "934d40", "fff0ca": "ffdaa0", "d29173": "fb996d"}),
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
    "GasStationFront": [FUEL_BADGE],
    "GasStationSide": [FUEL_BADGE],
    "GasStationBack": [FUEL_BADGE],
    "DockFishMarketFront": [
        ("ColdStore", (-37, -40, 8, -25), "69ded8", {"f4e2be": "a3f6ef", "c1c5ad": "68cdc6", "a2aa99": "44afb5"}),
    ],
    "UpstairsGymFront": [
        ("TrainingHall", (-58, -21, 0, -10), "abef84", {"71887d": "47774e", "f3dfbe": "c5ff9c"}),
    ],
    "CoastalBarbershopSide": [
        ("PoleBrackets", None, "84e9ff", {"eddfbf": "c9f5ff", "fff0d0": "f1fffc"}),
    ],
    "ProduceMarketFront": [
        ("Grocery", (-76, -59, -45, -32), "ffac54", {"e7a15e": "ffa448", "f5c781": "ffde87", "7d935e": "a4d87a"}),
    ],
    "FreshSupermarketFront": [
        ("Market", (-44, -40, 45, -17), "c9e897", {"f3dfbe": "d8f1af", "b86a50": "ff8964"}),
    ],
    "CitrusMarketFront": [
        ("MarketAwning", (-22, -17, 23, 3), "ffad50", {"dc984e": "ffa147", "8d9c78": "a7d380", "e6ceb0": "e4d5a3"}),
    ],
    "CornerBooksFront": [
        ("ReadingRooms", (31, 1, 50, 14), "b998ec", {"535d74": "616399", "f3dfbe": "f5e4ff"}),
    ],
    "CornerMartFront": [
        ("Shop", (-19, -32, 20, -17), "a3db90", {"f3dfbe": "c6e9af", "ca806f": "ca7053"}),
    ],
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
        ("CoffeeBar", (64, -21, 77, -7), "ffc383", {"a77a58": "906448", "f3dfbe": "ffe9af"}),
    ],
    "WalkupCoffeeBack": [
        ("CoffeeBar", (-77, -63, -64, -50), "ffc383", {"a77a58": "906448", "f3dfbe": "ffe9af"}),
    ],
    "TerraceMallFront": [
        ("Mall", (-34, -146, 35, -133), "77dccb", {"527b74": "376f79", "faf0d4": "cafff0", "e4c58c": "dfaa72"}),
    ],
    "ShopRowFront": [
        ("Building", (-19, -49, 20, -28), "ffb771", {"e8bc76": "ffc889", "be9569": "ef9e6b", "65887c": "8be5cf"}),
    ],
    "SportFlagshipFront": [
        ("Flagship", (40, -45, 88, -23), "86d7ff", {"f3dfbe": "a8e4ff"}),
    ],
    "CoastMotorsFront": [
        ("Showroom", (40, -26, 105, -13), "72d0f5", {"55686e": "3d657f", "e6ceb0": "bceeff"}),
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


def sign_emission(scene_name, layer_name, art, origin):
    core = None
    emitters = []
    for layer, bounds, hue, palette in SIGNS.get(scene_name, ()):
        if layer_name != layer:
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
