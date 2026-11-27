"""Rebuild the authored commercial districts in IslandGame from their 32 px modules."""

import base64
import struct
from collections import Counter
from pathlib import Path

from functools import lru_cache

import numpy as np
from PIL import Image
from shapely.affinity import translate
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

from harbor_layout import FERRY_PLAN
from island_blocks import ORIGINS

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]


FLOOR_SOURCES = {12: ('boardwalk','harbor_boardwalk'), 41: ('promenade','commercial_paving/01_promenade'),
                 42: ('terrazzo','commercial_paving/02_terrazzo'), 43: ('transit','commercial_paving/03_transit'),
                 44: ('terrace','commercial_paving/04_terrace'), 45: ('market','commercial_paving/05_market'),
                 46: ('servicefloor','commercial_paving/06_service'), 77: ('quaylawn','managed_lawn/mown'),
                 83: ('gardensoil','planting_surfaces/damp')}


@lru_cache(None)
def atlas_footprint(source, cell):
    kind, texture = FLOOR_SOURCES[source]
    atlas = np.asarray(Image.open(PROJECT/'ground'/f'{texture}.png').convert('RGBA'))
    x,y = cell%8*32,cell//8*32
    alpha = atlas[y:y+32,x:x+32,3]
    if alpha.min()==255:
        return box(0,0,32,32)
    # Only the opaque parts of shaped tiles replace the floor beneath them.
    spans = []
    for row,mask in enumerate(alpha>=128):
        limits = np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
        spans.extend(box(int(l),row,int(r),row+1) for l,r in limits)
    return unary_union(spans)


class District:
    def __init__(self, name):
        self.name = name
        self.layers = []
        self.roads = []
        self.infill = []
        self.objects = []

    def asphalt(self, name, outline, lanes=2):
        # These irregular survey rings include turning heads and junction mouths.
        # Offset each curb by half the additional 8 px per travel lane.
        paved = Polygon(outline).buffer(4 * lanes, join_style='mitre')
        self.roads.append((name, list(paved.exterior.coords)[:-1]))

    def tiles(self, name, x, y, source, rows):
        self.layers.append((name, x, y, source, rows))

    def patch(self, name, x, y, source, width, height, pattern):
        self.tiles(
            name,
            x,
            y,
            source,
            [[pattern(a, b) for a in range(width)] for b in range(height)],
        )

    def slabs(self, name, x, y, width, height):
        def bond(a, b):
            phase = (a + b) % 2
            pair = (a + b) // 2
            tone = 1 if (pair + 2 * b) % 5 == 0 else 0
            return tone * 2 + phase

        self.patch(name, x, y, 41, width, height, bond)

    def court(self, name, x, y, source, width, height, breaks=()):
        def rim(a, b):
            if b == 0:
                return 5 if a == 0 else 6 if a == width - 1 else 1
            if b == height - 1:
                if a in breaks:
                    return 15 if source == 44 else 11
                return 8 if a == 0 else 7 if a == width - 1 else 3
            return 4 if a == 0 else 2 if a == width - 1 else 0

        self.patch(name, x, y, source, width, height, rim)

    def concrete(self, name, x, y, width, height):
        self.patch(
            name,
            x,
            y,
            46,
            width,
            height,
            lambda a, b: (2 if a % 3 == 0 else 0) + (1 if b % 2 == 0 else 0),
        )

    def prop(self, kind, x, y, name=None, parent=None, **properties):
        self.objects.append((name, kind, x, y, parent, properties))

    def hedge_run(self, kind, x, y, count):
        for i in range(count):
            piece = 6 if i == 0 else 8 if i == count - 1 else 0
            self.prop(kind, x + 32 * i, y, piece=piece, knee_high="true")

    def queue(self, x, y):
        for dx, dy in ((0, 0), (32, 0), (0, 24), (32, 24)):
            self.prop("QueuePost", x + dx, y + dy)
        for dy in (0, 24):
            self.prop("QueueBelt", x + 16, y + dy)
        self.prop("QueueReturn", x + 32, y + 12)


def old_market():
    d = District("OldMarket")
    d.prop("CitrusMarketFront", -10408, 8424)
    d.prop("CoralRowFront", -10110, 8482)
    d.prop("CoralCornerFront", -9856, 8482)
    d.prop("BayResidencesFront", -10418, 8197)
    d.prop("RioFoodHallBack", -9855, 8844)
    d.slabs("MarketWalk", -10560, 8502, 25, 3)
    d.court("CitrusStalls", -10560, 8470, 45, 10, 2, (2, 6))
    d.tiles("StallPins", -10542, 8487, 57, [[0, 1, -1, -1, 0, 1], [3, 2, -1, -1, 3, 2]])
    d.tiles("MarketPower", -10478, 8494, 57, [[12]])
    d.tiles("RetailSills", -10189, 8506, 48, [[0, -1, -1, 3]])
    d.tiles("CornerSill", -9871, 8503, 48, [[0]])
    d.tiles("MarketCap", -9760, 8566, 47, [[1]])
    d.tiles("MarketEndStone", -10560, 8566, 54, [[4]])
    d.slabs("ResidentsFrontWalk", -10546, 8225, 8, 2)
    d.tiles("ApartmentDoor", -10436, 8233, 48, [[1, 2]])
    # Keep the existing zebra and both warning pads on the OldMarket carriageway.
    d.tiles("NorthLandingCuts", -10064, 8568, 50, [[0, -1, 4]])
    d.tiles("SouthLandingCuts", -10064, 8679, 50, [[6, -1, 2]])
    d.tiles("ExistingNorthWarning", -10032, 8569, 21, [[6]])
    d.prop("MastArmSignal", -10062, 8586, name="MarketCrossing")
    d.prop("PedestrianSignal", 0, 0, parent="MarketCrossing")
    d.prop("DrinkDisplayRack", -10494, 8502)
    d.prop("DeliveryScooterEast", -10246, 8505)
    d.prop("ShortFestoon", -10201, 8574)
    d.prop("WaveBannerLamp", -10546, 8584)
    d.prop("Frangipani", -10268, 8582)
    d.tiles("MarketTreeGrate", -10284, 8566, 53, [[5]])
    d.prop("ParcelLockers", -9861, 8573)
    d.prop("DualStreamBin", -9810, 8574)
    d.prop("IslandWayfinder", -10099, 8575)
    d.prop("Frangipani", -9976, 8496)
    d.tiles("CornerTreeGrate", -9992, 8480, 53, [[0]])
    d.prop("StreetBench", -9943, 8575)
    # The cycle corral is east of the service-lane mouth and beside the bus stop.
    d.tiles("ServiceLaneCrossing", -9744, 8567, 19, [[5]])
    d.slabs("StationApproach", -9708, 8513, 7, 1)
    d.tiles(
        "StationWalk",
        -9460,
        8476,
        43,
        [[4, 0, 0, 8, 0, 16, 12], [4, 0, 0, 0, 0, 16, 12], [4, 0, 0, 0, 0, 16, 12]],
    )
    # The corner follows OldMarket's north shoulder outside the recessed bus bay.
    d.infill.append(
        (
            "StationCorner",
            [
                (-9526, 8514),
                (-9410, 8514),
                (-9382, 8569),
                (-9407, 8620),
                (-9440, 8609),
                (-9460, 8604),
                (-9480, 8598),
                (-9505, 8595),
                (-9526, 8592),
            ],
        )
    )
    d.tiles("StationGuide", -9268, 8476, 21, [[1], [1], [5]])
    d.tiles("StationBoardingGuide", -9524, 8540, 21, [[3, 0, 0, 0, 0, 0, 0, 0]])
    d.tiles("BusBoardingPad", -9524, 8568, 21, [[6]])
    d.tiles("CycleCorral", -9456, 8497, 32, [[0, 1, 1, 1, 3, 2]])
    d.prop("CycleHireTerminal", -9443, 8515)
    for x, k in [
        (-9410, "DockWithBike"),
        (-9366, "EmptyCycleDock"),
        (-9320, "DockWithBike"),
    ]:
        d.prop(k, x, 8515)
    d.prop("ArrivalScreenFront", -9550, 8505)
    d.prop("ArrivalScreenSide", -9277, 8492)
    d.slabs("SquareCrossingPath", -10048, 8681, 12, 2)
    d.court("FoodHallPlaza", -10016, 8745, 45, 10, 2, (1, 6))
    d.prop("StreetLamp", -9726, 8706)
    d.concrete("LoadingLane", -9696, 8681, 2, 9)
    d.concrete("LoadingApron", -9990, 8870, 10, 3)
    d.tiles("ServiceMouth", -9696, 8681, 52, [[8, 12]])
    d.tiles("LoadingStripes", -9964, 8890, 32, [[4, 5, 5, 6]])
    d.tiles("KitchenThreshold", -9978, 8879, 51, [[4, 8, 12]])
    d.tiles("LoadingWear", -9930, 8902, 58, [[1, -1, 3]])
    d.prop("LoadedStockCage", -9942, 8878)
    d.prop("EmptyStockCage", -9817, 8883)
    d.prop("DeliveryScooterSouth", -9756, 8895)
    # The highway cinema is close to the player's start. Leave the continuous
    # walking strip on the kerb side of the queue and the ticket window clear.
    d.tiles("CinemaCourt", -10872, 9211, 42, [[0, 1, 2, 0, 1, 2], [13, 3, 3, 7, 1, 0]])
    d.tiles("CinemaMat", -10807, 9197, 48, [[1, 2]])
    d.tiles("CinemaLenses", -10865, 9241, 59, [[0, -1, 0, -1, 0]])
    d.tiles("CinemaInspect", -10760, 9227, 56, [[1]])
    d.queue(-10750, 9218)
    d.prop("DuplexLightbox", -10851, 9238)
    d.prop("SunBannerLamp", -10698, 9329)
    d.prop("PickupSign", -10670, 9322)
    d.prop("PickupCurbMark", -10665, 9339)
    # Keep the market crossing and bus boarding strip clear between the rows.
    for x in (-10460, -10316, -10172, -9884, -9684):
        d.prop("NarrowStreetTree", x, 8582)
    d.prop("LeanRail", -9471, 8517)
    d.tiles("BusDoorMarks", -9517, 8572, 93, [[0, 1]])
    d.prop("TelecomCabinet", -9806, 8878)
    d.tiles("ServiceLids", -9904, 8899, 95, [[0, 1]])
    for x in (-10528, -10336):
        d.hedge_run("RoundedHedge", x, 8272, 2)
    d.prop("HouseNumberPier", -10460, 8271, house_number=28)
    d.prop("TwinMailboxes", -10373, 8271)
    return d


def atlantic():
    d = District("AtlanticStrand")
    d.prop("PalmArcadeFront", 4635, 708)
    d.prop("ShellGalleryFront", 4880, 691)
    d.prop("TideTerraceFront", 4750, 1148)
    # Join the south footway of Atlantic to the commercial court via a walk
    # between the hotel and the surf-shop approach. Keep StrandAccess clear.
    d.slabs("HotelCrossingLink", 4272, 441, 3, 1)
    d.slabs("AtlanticEntry", 4352, 437, 2, 11)
    d.slabs("ArcadePromenade", 4352, 725, 22, 3)
    d.slabs("StrandSidewalk", 5056, 797, 2, 5)
    d.tiles("StrandLanding", 5056, 765, 52, [[0, 12]])
    d.prop("IslandWayfinder", 4985, 786)
    d.prop("FootRinse", 5074, 913)
    d.tiles("ArcadeEntryBorder", 4352, 437, 47, [[0, 0]])
    d.tiles("ArcadeSills", 4479, 740, 48, [[0, -1, 3, -1, -1, -1, -1, 4]])
    d.tiles("GallerySill", 4878, 716, 48, [[0]])
    d.tiles("GalleryDrain", 4831, 736, 55, [[12, 4, 14]])
    d.tiles("GalleryCover", 4912, 753, 56, [[2]])
    d.prop("BeachDisplayRack", 4572, 765)
    d.prop("DuplexLightbox", 4904, 765, face=1)
    d.prop("SunBannerLamp", 4500, 796)
    d.prop("LongFestoon", 4660, 786)
    d.prop("Frangipani", 4848, 792)
    d.tiles("StreetTreeGrate", 4832, 776, 53, [[5]])
    d.prop("StreetBench", 4935, 794)
    d.prop("DualStreamBin", 4997, 790)
    # This narrow boardwalk descends to the dining deck, bends parallel to
    # the shore and terminates on dry sand short of the spring tide waterline.
    d.tiles("ArcadeWoodJoin", 4736, 789, 49, [[2, 6]])
    d.patch("ShoreSpine", 4736, 821, 12, 2, 6, lambda a, b: 33 + (a + b) % 2)
    d.patch("TerraceSideWalk", 4576, 981, 12, 5, 2, lambda a, b: 33 + (a + b) % 2)
    d.patch("TerraceWestWalk", 4576, 1045, 12, 2, 5, lambda a, b: 33 + (a + b) % 2)
    d.court("TideDiningCourt", 4608, 1205, 44, 9, 3, (1, 6))
    d.tiles("TerraceWoodLip", 4608, 1190, 49, [[0, 12]])
    d.prop("OpenCafeTable", 4660, 1254, facing=2)
    d.prop("OpenCafeTable", 4698, 1254, facing=3)
    d.prop("LinenTerraceParasol", 4716, 1251)
    d.prop("OpenCafeTable", 4811, 1250)
    d.prop("ClayTerraceParasol", 4851, 1249)
    d.prop("OpenCafeTable", 4629, 1270, facing=2)
    for x in (4650, 4686, 4823):
        d.prop("WindbreakStraight", x, 1292)
    d.prop("WindbreakCorner", 4858, 1292)
    d.prop("WindbreakEnd", 4876, 1282)
    d.prop("GelatoCart", 4668, 1209)
    d.prop("ShortFestoon", 4783, 1221)
    d.prop("WaveBannerLamp", 4790, 1334)
    d.tiles("DeckDrain", 4640, 1277, 55, [[12, 4, 0, 0, 0, 0, 14]])
    d.tiles("SandAtGardenGate", 4768, 1269, 58, [[7]])
    d.patch("LookoutDeck", 4704, 1301, 12, 3, 2, lambda a, b: 33 + (a + b) % 2)
    d.tiles("DeckBrassSill", 4704, 1285, 49, [[2, 2, 2]])
    d.tiles("StrandMiles", 4752, 829, 60, [[1]])
    d.tiles("TurnMile", 4610, 1139, 60, [[5]])
    d.tiles("LookoutMile", 4720, 1331, 60, [[9]])
    d.tiles("LookoutLenses", 4704, 1338, 59, [[14, 4, 12]])
    # Leave the sand mat clear at the west end of the lookout deck.
    d.prop("TimberRail", 4749, 1362)
    for x in (4614, 4680):
        d.prop("CrossBraceRail", x, 982)
    d.prop("StreetBench", 4601, 1002)
    d.prop("RoyalPalm", 4547, 1011)
    d.prop("RoyalPalm", 4822, 907)
    d.prop("IslandWayfinder", 4788, 983)
    d.prop("TowelRail", 4720, 1321)
    d.prop("LifebuoyStand", 4786, 1354)
    d.tiles("SandInDeckSeams", 4704, 1333, 96, [[0, 1, 2]])
    d.tiles("BeachAccessMat", 4704, 1347, 97, [[0], [8]])
    for x, y in ((4830, 1274), (4895, 1255), (4940, 1226)):
        d.prop("LowSeaOats", x, y)
        d.prop("MediumSeaOats", x + 14, y - 7, bends_left="true")
        d.prop("TallSeaOats", x + 28, y - 11)
    for x, y in ((4884, 1184), (4918, 1162), (4952, 1154)):
        d.prop("CreepingSaltScrub", x, y)
    return d


def headland():
    d = District("HeadlandExchange")
    d.prop("BayExchangeFront", 7578, -7143)
    d.prop("WaveGarageBack", 7340, -6656)
    d.prop("CoastMotorsFront", 7708, -6674)
    d.prop("TerraceMallFront", 8152, -6734)
    d.slabs("ExchangeWalk", 7416, -7129, 16, 4)
    d.tiles("ExchangeBorder", 7896, -7065, 47, [[1], [1]])
    d.tiles("ExchangeDoors", 7547, -7096, 48, [[1, 2]])
    d.tiles("ExchangeCover", 7460, -7033, 56, [[1]])
    d.prop("IslandWayfinder", 7664, -7017)
    d.prop("WaveBannerLamp", 7492, -7011)
    d.prop("ParkingPayStation", 7810, -7019)
    d.prop("PickupSign", 7869, -7017)
    d.prop("PickupCurbMark", 7864, -6999)
    # A through aisle serves the south-facing garage arm and the motor showroom.
    # The north branches meet the existing shoulder at the same elevation.
    d.asphalt(
        "HarborServiceAisle",
        [
            (6976, -6891),
            (7064, -6891),
            (7064, -6858),
            (7168, -6858),
            (7184, -6850),
            (7184, -6560),
            (7464, -6560),
            (7464, -6891),
            (7558, -6891),
            (7558, -6560),
            (7954, -6560),
            (7968, -6546),
            (7968, -6474),
            (7954, -6460),
            (6990, -6460),
            (6976, -6474),
        ],
    )
    d.tiles("ChargingEntrance", 6974, -6885, 52, [[0, 8, 12]])
    d.tiles("GarageEntrance", 7463, -6885, 52, [[0, 8, 12]])
    d.tiles("ExitYield", 7510, -6863, 31, [[0]])
    d.concrete("GarageApron", 7276, -6592, 4, 2)
    d.concrete("ShowroomApron", 7647, -6619, 10, 2)
    d.slabs("ShowroomFrontage", 7648, -6624, 10, 1)
    d.tiles("ShowroomDoor", 7678, -6636, 48, [[0]])
    d.tiles("GarageBayJoint", 7276, -6560, 51, [[4, 8, 8, 12]])
    for bay_number, x in enumerate((7095, 7157), 12):
        d.prop("VehicleCharger", x, -6843)
        d.prop("ChargeBayPaint", x, -6833)
        d.prop("WornWheelStop" if bay_number == 12 else "WheelStop", x, -6823)
        d.prop("BayNumberSign", x - 23, -6823, bay_number=bay_number)
    d.prop("ParkingPlantingIsland", 7199, -6800)
    d.prop("ParkingPayStation", 7070, -6772)
    d.prop("DeliveryScooterSouth", 7885, -6594)
    d.prop("DualStreamBin", 7816, -6600)
    d.slabs("HeadlandPedestrianWalk", 7566, -6888, 2, 10)
    d.tiles("ExchangeCrossing", 7558, -6997, 19, [[7], [7], [7]])
    d.tiles("ExchangeCrossingEnd", 7558, -6923, 19, [[7]])
    d.tiles("ExchangeNorthWarning", 7558, -7029, 21, [[6]])
    d.tiles("ExchangeSouthWarning", 7558, -6891, 21, [[6]])
    d.tiles("ExchangeCurbCuts", 7526, -6888, 50, [[6, -1, 2]])
    d.prop("IslandWayfinder", 7664, -6874)
    d.prop("SunBannerLamp", 7648, -6575)
    d.prop("Frangipani", 7724, -6575)
    d.tiles("ShowroomTreeGrate", 7708, -6591, 53, [[5]])
    d.tiles("CustomerParking", 7650, -6560, 25, [[1, 2, 3, 4, 3, 5, 7]])
    d.prop("YardCarport", 7721, -6508)
    d.prop("ParkedPickup", 7795, -6522, facing=2)
    d.prop("ParkingPayStation", 7891, -6541)
    d.prop("StreetBench", 7930, -6544)
    # Continue the showroom promenade along the mall. The central aisle meets
    # the open stair, while the tree and bench sit outside the walking line.
    d.slabs("MallPromenade", 7872, -6588, 16, 2)
    d.slabs("MallFrontWalk", 7904, -6620, 15, 1)
    d.prop("WaveBannerLamp", 7925, -6540)
    d.prop("StreetBench", 8042, -6542)
    d.prop("Frangipani", 8082, -6544)
    d.tiles("MallWestTreeGrate", 8066, -6560, 53, [[5]])
    d.prop("StreetBench", 8264, -6542)
    d.prop("Frangipani", 8288, -6544)
    d.tiles("MallEastTreeGrate", 8272, -6560, 53, [[5]])
    d.prop("SunBannerLamp", 8356, -6540)
    return d


def exchange_extension():
    d = District("ExchangeAvenue")
    # The western return joins the existing garage aisle. The eastern mouth
    # meets the highway's west shoulder, keeping traffic out of the mall plaza.
    d.asphalt("ExchangeAvenue", [(6978,-6462),(7062,-6462),(7062,-6102),
              (8498,-6102),(8498,-6018),(7002,-6018),(6978,-6042)])
    d.slabs("AvenueNorthWalk", 7070, -6142, 45, 1)
    d.slabs("WestFootway", 7070, -6460, 1, 10)
    d.prop("CornerOfficesFront", 7322, -6256)
    d.slabs("ClockTowerApron", 7162, -6218, 10, 1)
    d.prop("WaveBannerLamp", 7108, -6124)
    d.prop("StreetBench", 7182, -6129)
    d.prop("CityBankFront", 7672, -6254)
    d.slabs("BankForecourt", 7506, -6216, 11, 1)
    d.prop("BusinessHotelFront", 8034, -6278)
    d.asphalt("HotelDropoff", [(7800,-6102),(7834,-6162),(7865,-6190),(8186,-6190),
              (8224,-6162),(8258,-6102),(8207,-6102),(8176,-6142),(7876,-6142),(7852,-6102)], lanes=1)
    d.roads.append(("HotelTaxiBay", [(7940,-6143),(8130,-6143),(8104,-6112),(7966,-6112)]))
    d.slabs("HotelThreshold", 7852, -6212, 12, 1)
    d.asphalt("StudioStreet", [(6980,-6035),(7062,-6035),(7062,-5734),
              (8498,-5734),(8498,-5654),(7002,-5654),(6980,-5676)])
    d.roads.append(("StudioVanBay", [(7270,-5647),(7430,-5647),(7400,-5596),(7300,-5596)]))
    d.slabs("StudioFootway", 7070, -5774, 45, 1)
    d.prop("CoastTelevisionFront", 7352, -5878)
    d.slabs("StudioEntrance", 7150, -5836, 13, 1)
    d.prop("ConventionHallFront", 7846, -5878)
    d.court("ConventionForecourt", 7566, -5860, 42, 18, 2, (7,8,9))
    d.prop("IslandWayfinder", 7548, -5756)
    d.prop("DuplexLightbox", 8052, -5758)
    for y in (-6412, -6156):
        d.prop("WestArmLamp", 7086, y)
    # Lamps keep their cadence across the avenue except at the hotel drive.
    for x in (7332, 7780, 8452):
        d.prop("StreetLamp", x, -6124)
    for x in (7220, 7444, 7668, 8340):
        d.prop("MidAgeStreetTree", x, -6124)
    for x in range(7140, 8460, 384):
        d.prop("ResidentialShortArm", x, -5756)
    for x in (7236, 7428, 7620, 8004, 8196, 8388):
        d.prop("OpenCrownTree", x, -5756)
    d.tiles("BankDrain", 7444, -6144, 98, [[0, 0, 0, 0]])
    d.tiles("BankDrainEnds", 7444, -6144, 71, [[0, -1, -1, 1]])
    d.prop("TroughSideCap", 7632, -6207)
    d.prop("TroughMiddleEW", 7650, -6207)
    d.prop("TroughMiddleEW", 7682, -6207)
    d.prop("TroughSideCap", 7700, -6207)
    return d


def retail_walk():
    d = District("CapeRetailWalk")
    # A pedestrian street one block off Cape Cross. Both ends reach the
    # existing road so a walk through the shops can form part of a loop.
    d.slabs("WestEntrance", 9032, -6390, 2, 8)
    d.slabs("ShopWalk", 9032, -6166, 48, 3)
    d.slabs("EastEntrance", 10504, -6390, 2, 8)
    d.prop("CapeMartCorner", 9196, -6204)
    d.prop("CornerMartFront", 9196, -6204)
    d.prop("WaveBannerLamp", 9114, -6163)
    d.prop("StreetBench", 9170, -6090)
    d.prop("CornerBooksFront", 9396, -6210)
    d.slabs("BooksEntry", 9306, -6178, 6, 1)
    d.prop("SportFlagshipFront", 9640, -6216)
    d.prop("FreshSupermarketFront", 9940, -6225)
    d.slabs("FlagshipApron", 9522, -6182, 8, 1)
    d.slabs("GroceryApron", 9775, -6182, 10, 1)
    d.concrete("GroceryDelivery", 9978, -6390, 3, 4)
    d.prop("WalkupCoffeeFront", 10199, -6199)
    d.slabs("CoffeeApron", 10123, -6182, 5, 1)
    d.prop("UpstairsGymFront", 10393, -6210)
    d.slabs("GymLanding", 10280, -6180, 7, 1)
    # A repeated furnishing strip occupies the south edge of the promenade.
    for x in range(9474, 10450, 320):
        d.prop("WaveBannerLamp", x, -6088)
    for x in range(9186, 10450, 192):
        if x == 9762:  # Keep the level space beside the bench free.
            continue
        d.prop("NarrowStreetTree", x, -6088)
    for x in (9250, 9442, 9634, 9826, 10018, 10210, 10402):
        d.prop("CushionTopiary", x, -6088)
        d.tiles(f"TopiaryWell{x}", x - 16, -6104, 79, [[0]])
    d.prop("BackedBenchWest", 9708, -6090)
    d.prop("BackedBenchEast", 9740, -6090)
    d.tiles("BenchCompanionBay", 9756, -6100, 92, [[0]])
    d.prop("TripleHoopRack", 9907, -6090)
    return d


def cape_residences():
    d = District("CapeResidences")
    # Join North Cross to Cape Cross around the east end of the retail walk.
    d.asphalt("ResidentialStreet", [(10510,-5536),(10510,-5898),(10537,-5930),
             (11842,-5930),(11842,-6432),(11906,-6432),(11906,-5895),
             (11881,-5866),(10574,-5866),(10574,-5536)], lanes=1)
    d.slabs("ResidentialFootway", 10504, -6066, 42, 4)
    d.slabs("RetailLink", 10504, -6090, 2, 3)
    d.prop("ShopfrontFlatsFront", 10792, -6068)
    d.prop("CourtyardRentalsFront", 11200, -6080)
    d.prop("UrbanTownhousesFront", 11589, -6071)
    d.prop("StreetBench", 11034, -5952)
    d.prop("Frangipani", 11803, -5958)
    for x in range(10630, 11800, 384):
        d.prop("ResidentialShortArm", x, -5950)
    for x in range(10726, 11750, 192):
        d.prop("MidAgeStreetTree", x - 20, -5950)
    # Hedges sit behind the footway, with a break opposite each entry.
    for x, count in ((10616, 4), (10826, 2), (10960, 2),
                     (11074, 3), (11248, 3), (11413, 3)):
        d.hedge_run("RoundedHedge", x, -6032, count)
    for x in (11552, 11639, 11721):
        d.prop("GlobeTopiary", x, -6032)
    d.prop("TwinMailboxes", 11367, -5950)
    return d


def quay_waterfront():
    d = District("QuayWaterfront")
    # Follow the inland side of the public buildings from Quay Lane to North Cross.
    d.asphalt("QuayApproach", [(5744,-6300),(5804,-6300),(5804,-6262),(5876,-6262),
             (5924,-6238),(5924,-5570),(6624,-5570),(6624,-5506),
             (5860,-5506),(5860,-5530),(5860,-6198),(5772,-6198),(5744,-6223)], lanes=1)
    d.asphalt("BayLink", [(5880,-5936),(6624,-5936),(6624,-5872),(5880,-5872)], lanes=1)
    for label, top, length in (("TerminalTaxiBay", -6224, 160), ("AquariumVendorBay", -6000, 96)):
        x = 5928
        d.roads.append((label, [(x-1,top-22),(x+52,top),(x+52,top+length),
                                (x-1,top+length+22)]))
        d.concrete(label, x, top, 2, length//32)
    d.roads.append(("TugLayby", [(6080,-5869),(6280,-5869),(6250,-5818),(6110,-5818)]))
    d.slabs("QuaySidewalk", 5770, -6140, 2, 18)
    d.slabs("NorthCrossWalk", 5830, -5610, 25, 1)
    d.slabs("ArtsEsplanade", 5112, -5602, 21, 2)
    d.court("StageCourt", 5168, -5654, 42, 16, 2, (5,6,7,8,9,10))
    d.prop("PerformingArtsFront", 5370, -5692)
    d.prop("IslandWayfinder", 5696, -5560)
    d.slabs("AquariumWalk", 5290, -6010, 15, 2)
    d.slabs("AquariumEastLink", 5764, -6010, 2, 2)
    d.prop("BayAquariumFront", 5530, -6052)
    d.prop("StreetLamp", 5752, -5980)
    d.prop("StreetBench", 5356, -5957)
    d.prop("FerryTerminalFront", *FERRY_PLAN)
    d.prop("GooseneckLamp", 5584, -6211)
    d.prop("PathLight", FERRY_PLAN[0]-249, FERRY_PLAN[1]-26)
    d.slabs("TerminalConcourse", 5330, -6267, 11, 2)
    d.slabs("BerthApproach", 5341, -6300, 1, 2)
    d.prop("IslandWayfinder", 5633, -6203)
    for y in (-6100, -5844, -5716):
        d.prop("EastArmLamp", 5840, y)
    for x in (5192, 5352, 5512, 5672):
        d.prop("ShieldedWalkLight", x, -5549)
    for x in (5272, 5432, 5592):
        d.prop("OpenCrownTree", x, -5549)
    for x in (5364, 5492, 5620):
        d.prop("ShieldedWalkLight", x, -6210)
    d.prop("LifebuoyStand", 5324, -6250)
    # The esplanade opens into a public garden. The central path runs
    # continuously from the quay paving through the gate to the south lawn.
    d.patch("QuayMownLawn", 5312, -5538, 77, 11, 5, lambda a, b: (a + 2 * b) % 3)
    d.slabs("GardenWalk", 5472, -5538, 1, 5)
    d.tiles("LawnValve", 5352, -5508, 94, [[0]])
    d.tiles("GardenBedSoil", 5552, -5490, 83, [[3, 11, 19]])
    d.tiles("GardenBrickEdging", 5536, -5506, 72, [[2, 0, 0, 3], [5, 0, 0, 4]])
    for x, kind in ((5564, "Agapanthus"), (5591, "DoubleAgapanthus"),
                    (5623, "PostbloomAgapanthus"), (5647, "SpentAgapanthus")):
        d.prop(kind, x, -5478)
    d.prop("RetainingCourse", 5577, -5444)
    d.prop("SittingCap", 5609, -5444)
    d.prop("SteppedEnd", 5641, -5444)
    d.prop("LawnSapling", 5356, -5459)
    d.prop("LawnSapling", 5422, -5459)
    d.tiles("ShadedPlanting", 5328, -5475, 80, [[2, 11], [12, 19]])
    d.tiles("LeafLitter", 5390, -5475, 85, [[0, 1]])
    d.prop("SingleRowFlowerBand", 5380, -5519, frame=2)
    d.prop("SingleRowFlowerBand", 5428, -5519, frame=2)
    d.prop("HalfRail", 5392, -5378)
    d.prop("TimberRail", 5416, -5378)
    d.prop("GardenGate", 5464, -5378, open="true")
    d.prop("HeightTransition", 5512, -5378)
    d.prop("HalfLowRail", 5560, -5378)
    d.tiles("GateScuff", 5455, -5379, 89, [[0, 1]])
    d.prop("RemovablePost", 5463, -5518)
    d.prop("RemovablePost", 5513, -5518)
    return d


def districts():
    sites = (old_market(), atlantic(), headland(), exchange_extension(), retail_walk(), cape_residences(), quay_waterfront())
    for d in sites:
        dx, dy = ORIGINS[d.name]
        d.layers = [(name, x+dx, y+dy, source, rows) for name,x,y,source,rows in d.layers]
        d.roads = [(name, [(x+dx,y+dy) for x,y in ring]) for name,ring in d.roads]
        d.infill = [(name, [(x+dx,y+dy) for x,y in ring]) for name,ring in d.infill]
        d.objects = [(name,k,x if parent else x+dx,y if parent else y+dy,parent,props)
                     for name,k,x,y,parent,props in d.objects]
    return sites


def public_road_outlines():
    for district in districts():
        for name, outline in district.roads:
            if name not in ('HotelDropoff', 'HotelTaxiBay', 'HarborServiceAisle'):
                yield district.name, outline


def chart_surfaces():
    """Public pedestrian areas and drivable yards at minimap scale."""
    sites = districts()
    for district in sites:
        for _, outline in district.infill:
            yield outline, "#d6ccaf"
        for _, x, y, source, rows in district.layers:
            if source not in (12, 41, 42, 43, 44, 45, 46):
                continue
            for j, row in enumerate(rows):
                for i, tile in enumerate(row):
                    if tile >= 0:
                        left, top = x + i * 32, y + j * 32
                        yield (
                            [
                                (left, top),
                                (left + 32, top),
                                (left + 32, top + 32),
                                (left, top + 32),
                            ],
                            "#d6ccaf",
                        )

    for district in sites:
        for _, outline in district.roads:
            yield outline, "#c9c4b2"


def travel_surface(sites):
    from build_map import ROADS, STREETS, main_street_lines
    streets = main_street_lines()
    roads = [streets[name].buffer(width/2, quad_segs=8) for name,width,_ in [ROADS[0], *STREETS]]
    # Parking bays and the garage yard have their own concrete pads on top of asphalt.
    paved_yards = {'HarborServiceAisle', 'TerminalTaxiBay', 'AquariumVendorBay',
                   'StudioVanBay', 'HotelTaxiBay', 'TugLayby'}
    roads.extend(Polygon(ring) for district in sites for name,ring in district.roads if name not in paved_yards)
    return unary_union(roads).buffer(1.5)


def fit_floor_tiles(ground, district, name, x, y, source, rows, curb, road):
    from build_map import coords, polygons
    # Keep whole atlas cells native. Cut only the cells that straddle a road edge,
    # retaining their original texture coordinates and transparent tile corners.
    bounds = box(x,y,x+32*max(map(len, rows)),y+32*len(rows))
    if not road.intersects(bounds):
        return rows
    fitted = [list(row) for row in rows]
    kind, _ = FLOOR_SOURCES[source]
    for b,row in enumerate(rows):
        for a,tile in enumerate(row):
            left, top = x+a*32, y+b*32
            if tile < 0 or not road.intersects(box(left,top,left+32,top+32)):
                continue
            cell = translate(atlas_footprint(source,tile), left, top)
            if not road.intersects(cell):
                continue
            fitted[b][a] = -1
            for i,part in enumerate(polygons(cell.difference(curb))):
                points = np.asarray(part.exterior.coords[:-1])
                uv = points - (left,top) + (32*(tile%8),32*(tile//8))
                ground.extend(['',f'[node name="{name}Cut{a}_{b}_{i}" type="Polygon2D" parent="{district}"]',
                               f'texture = ExtResource("{kind}")', f'metadata/ground_material = &"{kind}"',
                               f'polygon = PackedVector2Array({coords(points)})',
                               f'uv = PackedVector2Array({coords(uv)})'])
    return fitted


def write():
    from build_map import coords, polygons
    sites = districts()
    curb = travel_surface(sites)
    road = prep(curb)
    assets = {
        p.stem: p.relative_to(PROJECT)
        for folder in ("buildings", "vegetation", "street_props", "ground")
        for p in (PROJECT / folder).rglob("*.tscn")
    }
    kinds = sorted({obj[1] for d in sites for obj in d.objects})
    objects = ["[gd_scene format=3]", ""]
    for k in kinds:
        objects.append(
            f'[ext_resource type="PackedScene" path="res://{assets[k]}" id="{k}"]'
        )
    objects.extend(
        ["", '[node name="CommercialDistricts" type="Node2D"]', "y_sort_enabled = true"]
    )
    ground = [
        "[gd_scene format=4]",
        "",
        '[ext_resource type="PackedScene" path="res://world/main_island/CommercialSurfaceJoins.tscn" id="joins"]',
        '[ext_resource type="TileSet" path="res://ground/ground_tileset.tres" id="tiles"]',
        '[ext_resource type="Script" path="res://ground/commercial_paving/paver_light_layer.gd" id="lights"]',
        '[ext_resource type="Shader" path="res://world/main_island/frontage_paving.gdshader" id="floor"]',
        '[ext_resource type="Texture2D" path="res://ground/commercial_paving/03_transit.png" id="concrete"]',
        "",
        '[sub_resource type="ShaderMaterial" id="infill"]',
        'shader = ExtResource("floor")',
        "shader_parameter/tile_origin = Vector2(0, 32)",
        "",
        '[node name="CommercialPaving" type="Node2D"]',
        "texture_filter = 1",
    ]
    for kind,texture in FLOOR_SOURCES.values():
        ground.insert(2, f'[ext_resource type="Texture2D" path="res://ground/{texture}.png" id="{kind}"]')
    overlays = ['', '[node name="Details" type="Node2D" parent="."]']
    timber = {
        (x + a * 32, y + b * 32)
        for site in sites for _, x, y, source, rows in site.layers
        if source == 12
        for b, row in enumerate(rows)
        for a, cell in enumerate(row)
        if cell >= 0
    }
    for d in sites:
        for lines in (objects, ground):
            lines.extend(["", f'[node name="{d.name}" type="Node2D" parent="."]'])
        overlays.append(f'[node name="{d.name}" type="Node2D" parent="Details"]')
        objects.append("y_sort_enabled = true")
        counts = Counter()
        for name, kind, x, y, parent, properties in d.objects:
            counts[kind] += 1
            name = name or kind + (str(counts[kind]) if counts[kind] > 1 else "")
            group = d.name + ("/" + parent if parent else "")
            objects.extend(
                [
                    "",
                    f'[node name="{name}" parent="{group}" instance=ExtResource("{kind}")]',
                    f"position = Vector2({x}, {y})",
                ]
            )
            objects.extend(f"{key} = {value}" for key, value in properties.items())
        for name, outline in d.infill:
            for i,part in enumerate(polygons(Polygon(outline).difference(curb))):
                ground.extend(['',f'[node name="{name}{i or ""}" type="Polygon2D" parent="{d.name}"]',
                               'texture = ExtResource("concrete")','material = SubResource("infill")',
                               f'polygon = PackedVector2Array({coords(part.exterior.coords[:-1])})'])
        for name, x, y, source, rows in d.layers:
            if source == 12:
                # Atlas peering bits go clockwise from north. Continue the planks
                # through adjoining pieces and round only their outside edges.
                rows = [
                    [
                        sum(
                            1 << i
                            for i, (dx, dy) in enumerate(
                                ((0, -1), (1, 0), (0, 1), (-1, 0))
                            )
                            if (x + 32 * (a + dx), y + 32 * (b + dy)) in timber
                        )
                        for a in range(len(row))
                    ]
                    for b, row in enumerate(rows)
                ]
            if source in FLOOR_SOURCES:
                rows = fit_floor_tiles(ground, d.name, name, x, y, source, rows, curb, road)
            cols = {19: 4, 32: 4, 56: 3}.get(source, 8)
            cells = b"".join(
                struct.pack("<hhHHHH", a, b, source, n % cols, n // cols, 0)
                for b, row in enumerate(rows)
                for a, n in enumerate(row)
                if n >= 0
            )
            data = base64.b64encode(b"\0\0" + cells).decode()
            is_floor = source in FLOOR_SOURCES
            destination = ground if is_floor else overlays
            parent = d.name if is_floor else 'Details/'+d.name
            destination.extend(
                [
                    "",
                    f'[node name="{name}" type="TileMapLayer" parent="{parent}"]',
                    f"position = Vector2({x}, {y})",
                    'tile_set = ExtResource("tiles")',
                    f'tile_map_data = PackedByteArray("{data}")',
                ]
            )
            if source == 59:
                destination.append('script = ExtResource("lights")')
    ground.extend(["", '[node name="SurfaceJoins" parent="." instance=ExtResource("joins")]'])
    ground.extend(overlays)
    for filename, lines in [
        ("CommercialDistricts.tscn", objects),
        ("CommercialPaving.tscn", ground),
    ]:
        (HERE / filename).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    write()
    from build_chunks import bake
    bake()
