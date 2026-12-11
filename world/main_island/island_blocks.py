"""Full-size island survey. Coordinates are 32-pixel map units, north is up."""

# Distances in world pixels, starting at the outside of the paved shoulder.
FURNITURE_STRIP = 24
CLEAR_WALK = 48
WALK_EDGE = FURNITURE_STRIP + CLEAR_WALK

# Travel lanes on the main island. Shared links carry one stream at a time.
HIGHWAY_WIDTH = 190
MIN_TWO_LANE_WIDTH = 92
HIGHWAY_MEDIAN_OFFSET = 2.5
HIGHWAY_EDGE_INSET = 2
MARKED_STREETS = {'HarborRoad', 'MarketCross', 'ExchangeStreet', 'RetailCross', 'StrandRoad', 'LibraryAvenue'}
ACCESS_LANE_MAX_WIDTH = 54


def lane_centers(name, width):
    """Offsets on the right-hand half of the road, from the median to the curb."""
    if name == 'Highway':
        divider = width / 4
        return ((HIGHWAY_MEDIAN_OFFSET + divider) / 2, (divider + width/2 - HIGHWAY_EDGE_INSET) / 2)
    return (width/4,) if width >= MIN_TWO_LANE_WIDTH else (0,)


CROSSINGS = [
    ('HarborRoad',(337,750),True),('HarborRoad',(251,751),True),
    ('MarketCross',(296,770),False),('Highway',(299,775),True),
    ('Highway',(623,609),False),('RetailCross',(657,620),True),
    ('CivicRoad',(690,648),True),('Highway',(918,300),False),
    ('BeachStreet',(998,289),True),('StrandRoad',(1006.8,313),True),
    ('BayGardens',(472,714),True),('LighthouseLane',(944,247),True),
]
# Level crossings surveyed between existing public sidewalks, clear of parking
# bays, corner furniture and planted verges. True means the road runs east-west.
SIDEWALK_CROSSINGS = [(road, point, horizontal) for road, horizontal, sites in [
    ('Highway', True, [(171,775), (196.875,775), (317.5,775), (349.625,775),
            (367,775), (428.125,775), (443.125,775), (559.875,700),
            (583,700), (773,448), (824.875,448), (865,448),
            (890,448), (945.375,226)]),
    ('Highway', False, [(623,538.125), (623,574), (623,628), (623,656),
            (623,689.375), (918,244.5), (918,262), (918,283.5),
            (918,333.5), (918,394.25)]),
    ('NorthGardens', False, [(680,469)]),
    ('StrandRoad', True, [(926,313), (974,313), (1055.25,313)]),
    ('HarborRoad', True, [(183.5,751), (231,760), (270.75,729)]),
    ('HarborRoad', False, [(168,759.375), (359,758.625)]),
    ('MarketCross', False, [(296,737), (296,809.125)]),
    ('OrchardLane', True, [(320.375,811)]),
    ('MarshRoad', True, [(547.5,664)]),
    ('MarshRoad', False, [(558,610.625)]),
    ('RetailCross', True, [(679,620), (720.5,620)]),
    ('CivicRoad', True, [(642.375,648), (675.125,648), (705.625,648)]),
    ('CivicMews', True, [(672.125,672)]),
    ('BayTerrace', True, [(729.5,420), (767.5,420)]),
    ('CapeRoad', False, [(857,392.5)]),
    ('BeachStreet', True, [(1012.875,289)]),
    ('LighthouseLane', True, [(1005.5,268)]),
    ('SlipwayRow', True, [(180,818)]),
    ('SaltmeadowRoad', True, [(320.375,837)]),
    ('CitrusRoad', True, [(457.375,672)]),
    ('SouthMarketStreet', True, [(676.875,708)]),
    ('LibraryAvenue', True, [(649,577)]),
    ('CollegeDrive', False, [(742,500.5)]),
    ('LagoonRoad', True, [(868.125,485), (950.5,488)]),
    ('RidgeRoad', False, [(831,318.125)]),
    ('HeadlandRoad', True, [(883.375,197)]),
    ('WindwardRoad', False, [(1080,223.5)]),
    ('PalmBeachLane', True, [(1041.375,221)]),
] for point in sites]


# Streets terminate on the next centerline. District courts and quays supply their
# own service aisles and share these mouths with the public network.
STREETS = [
    ('HarborRoad', 98, [(168,775),(168,751),(199,751),(210,760),(237,760),(248,751),(263,751),(263,729),(310,729),(310,750),(359,750),(359,775)]),
    ('BoatyardLane', 58, [(263,729),(263,719),(235,719),(235,710)]),
    ('FishLane', 60, [(263,739.5),(291,739.5),(296,739.5)]),
    ('MarketCross', 92, [(296,729),(296,775),(296,811)]),
    ('ChapelGreen', 62, [(181,751),(181,766),(229,766),(229,760)]),
    ('OrchardLane', 58, [(195,775),(195,811),(347,811),(347,775)]),
    ('BayGardens', 73, [(359,750),(404,750),(440,714),(504,714),(518,711)]),
    ('PalmCourt', 58, [(430,775),(430,743),(459,714)]),
    ('MarshRoad', 92, [(529,700),(529,664),(558,664),(558,604)]),
    ('CanalLane', 60, [(545,664),(545,677),(585,677),(585,700)]),
    ('ExchangeStreet', 106, [(558,604),(623,604)]),
    ('RetailCross', 94, [(623,620),(726.1,620)]),
    ('CivicRoad', 92, [(623,648),(710,648),(710,636.7)]),
    ('CivicMews', 56, [(646,648),(646,672),(683,672),(683,648)]),
    ('NorthGardens', 92, [(623,546),(657,546),(680,523),(680,461)]),
    ('BayTerrace', 70, [(693,448),(693,420),(791,420),(819,448)]),
    ('GroveLane', 62, [(765,420),(765,448),(765,472),(864,472),(888,448)]),
    ('CapeRoad', 92, [(857,448),(857,295),(918,295)]),
    ('OrchardRise', 62, [(857,390),(890,390),(890,336),(918,336)]),
    ('StrandRoad', 94, [(918,313),(1060,313)]),
    ('BeachStreet', 92, [(918,289),(1037,289),(1060,312),(1060,313)]),
    ('BathhouseLane', 58, [(1009,289),(1009,314),(1009,323)]),
    ('LighthouseLane', 62, [(918,247),(964,247),(985,268),(1037,268),(1037,289)]),
    ('CapeGardens', 56, [(947,247),(947,222),(973,222)]),
]

# Branches on a filleted corner meet the actual curved centerline.
JUNCTIONS = {
    'BoatyardLane': [(0,'HarborRoad')], 'BayGardens': [(0,'HarborRoad')],
    'MarshRoad': [(0,'Highway')], 'BayTerrace': [(0,'Highway')],
    'LighthouseLane': [(-1,'BeachStreet')], 'CapeGardens': [(-1,'Highway')],
}

# Four hand-fitted groups share origins when streets run through adjoining blocks.
# The source coordinates in build_commercial are the original measured building plans.
MARKET = (0, 0)
QUAY = (-19008, 14208)
CENTER = (-9440, 10912)
STRAND = (6400, -5728)
ORIGINS = dict(OldMarket=MARKET, QuayWaterfront=QUAY, HeadlandExchange=CENTER,
               ExchangeAvenue=CENTER, CapeRetailWalk=CENTER, CapeResidences=CENTER,
               AtlanticStrand=STRAND)

# New shoreline around the west-facing ferry landing and the south-facing beach.
HARBOR_BANK = [(169,704,1),(177,709,1),(181,723,1),(190,733,1),(203,737,1),
               (213,737,1),(220,733,1),(221.5,730,0.6),(221.5,724,0.6),
               (221.5,717,0.6),(222,711,1),(232,703,1),(246,700,1),(259,700,1)]
BEACH_BAY = [(1102,240,2),(1107,269,3),(1106,292,4),(1098,315,5),
             (1084,335,6),(1067,348,11),(1047,354,18),(1028,351,24),
             (1009,349,25),(992,353,23),(978,363,16),(971,377,9),
             (978,392,4),(1004,404,2),(1026,413,2)]

# Sand extends seaward from the existing backdune and beach entrances. The
# southern apron joins the bathing beach to the mainland below the gallery.
STRAND_SANDBANK = [(1100,199),(1111,212),(1118,226),(1121,244),(1123,258),
                   (1127,271),(1134,285),(1137,305),(1130,324),(1116,346),
                   (1100,367),(1083,388),(1064,403),(1047,406),(1028,397),
                   (1009,391),(994,388),(981,386),(972,383),(963,376),
                   (974,357),(1008,334),(1056,323),(1085,304),(1095,277),
                   (1095,237),(1096,216)]

# The outside of the apron turns gradually south from the old sand spit.
# Its inland polygon overlaps both banks all the way through the former inlet.
STRAND_SOUTH_APRON = [(967,379),(986,377),(1015,382),(1040,390),(1066,398),
                      (1063,402.8),(1055,407),(1048,410.5),(1041.5,416),
                      (1036.8,423.5),(1033.5,434),(1029.5,445),(1024,448),
                      (1017,437),(1018,418),(1002,407),(982,403),(968,394)]

# Enter the existing bank below the bathing launch on its southwest tangent.
# A sheltered bight opens into the long lagoon beach. At the far end the
# sand turns south again, meeting the mangrove bank before its fishing pier.
LAGOON_STRAND = [(1038,406),(1046,410.4),(1044.6,413),(1041.5,417.5),
                 (1040.3,425),(1042.3,438),(1047.1,457),(1047.8,475),
                 (1042.8,494),(1032.8,514),(1017.7,534.2),(995,547.6),
                 (970,556.8),(946,561.2),(920,562.7),(893,564.0),
                 (870,569.4),(847,577.6),(825,587.2),(805,599.1),
                 (787,608.2),(768,614.2),(754,619.1),(746,625.5),
                 (742.2,633.7),(741,638.5),(737,640),
                 (736,586),(749,560),(775,534),(799,515),(829,507),
                 (880,506),(923,501),(966,493),(994,478),(1015,452)]

# Full street segments, including their corner returns, are the units for frontage,
# lighting, planting and review. Adjacent segments read the same public-road geometry.
PROFILES = {
    'quay': ('HarborRoad FishLane BoatyardLane', 'GooseneckLamp', 'SeaGrape', 336, 280),
    'oldtown': ('MarketCross ChapelGreen', 'GlobeLamp', 'LiveOak', 320, 285),
    'gardens': ('OrchardLane BayGardens PalmCourt CanalLane', 'ResidentialShortArm', 'SilkTree', 464, 350),
    'marsh': ('MarshRoad', 'ResidentialShortArm', 'SeaGrape', 480, 389),
    'center': ('ExchangeStreet RetailCross CivicRoad', 'WestArmLamp', 'MidAgeStreetTree', 240, 189),
    'civic': ('CivicMews NorthGardens', 'GlobeLamp', 'OpenCrownTree', 352, 283),
    'grove': ('BayTerrace GroveLane CapeRoad OrchardRise', 'ResidentialShortArm', 'LiveOak', 464, 372),
    'strand': ('StrandRoad BeachStreet BathhouseLane', 'GooseneckLamp', 'RoyalPalm', 304, 262),
    'cape': ('LighthouseLane CapeGardens', 'CourtyardLamp', 'Frangipani', 416, 321),
}

# A street's tenancy is shared by both sides. Distances are clear spaces between
# neighbouring lots; occasional greens and access breaks are added separately.
TENANCIES = {
    'HarborRoad': 'DockFishMarket HarborIcePlant HardwareFlats MarinaOffice ConchCottage HardwareFlats ShopRow',
    'BoatyardLane': 'MarinaOffice ConchCottage DockFishMarket HardwareFlats',
    'FishLane': 'HardwareFlats AutoRepair HarborIcePlant DockFishMarket',
    'MarketCross': 'IslandPostOffice BikeRental Laundromat CoastalBarbershop CourtyardApartments ConchCottage',
    'ChapelGreen': 'OldChapel ConchCottage CarportBungalow CourtyardApartments',
    'OrchardLane': 'CarportBungalow ConchCottage MobileHome PalmNursery CourtyardApartments',
    'BayGardens': 'ConchCottage MobileHome CarportBungalow CourtyardApartments PalmNursery',
    'PalmCourt': 'PalmNursery CarportBungalow MobileHome CourtyardApartments',
    'MarshRoad': 'HardwareFlats ConchCottage CarportBungalow',
    'CanalLane': 'CourtyardApartments ConchCottage MobileHome CarportBungalow',
    'ExchangeStreet': 'ShopfrontFlats CornerMart CubanBakery HardwareFlats CourtyardApartments',
    'RetailCross': 'ShopRow HardwareFlats CoastalBarbershop CourtyardRentals WalkupCoffee',
    'CivicRoad': 'CommunityClinic IslandPostOffice CourtyardApartments IslandBusStation ShopfrontFlats',
    'CivicMews': 'UrbanTownhouses CourtyardApartments HardwareFlats CarportBungalow',
    'NorthGardens': 'CourtyardApartments CarportBungalow ConchCottage',
    'BayTerrace': 'ConchCottage CourtyardApartments PalmNursery MobileHome',
    'GroveLane': 'CarportBungalow MobileHome ConchCottage',
    'CapeRoad': 'CarportBungalow ConchCottage CourtyardApartments',
    'OrchardRise': 'MobileHome ConchCottage CarportBungalow PalmNursery',
    'StrandRoad': 'BeachBathhouse SurfShop DecoBeachHotel BikeRental BeachSnackKiosk',
    'BeachStreet': 'KayakRental SouvenirShop Motel Diner SurfShop ConchCottage',
    'BathhouseLane': 'BeachPicnicPavilion BikeRental BeachSnackKiosk',
    'LighthouseLane': 'ConchCottage CarportBungalow PalmNursery CourtyardApartments',
    'CapeGardens': 'ConchCottage CarportBungalow MobileHome',
}

# Endpoints are projections on the continuous highway, shared by adjoining blocks.
HIGH_STREET = [
    ('BridgeApproach',(168,775),(267,775),'quay','HardwareFlats ConchCottage MarinaOffice'),
    ('MarketHighStreet',(267,775),(396,775),'oldtown','CubanBakery HardwareFlats CoastalBarbershop Diner ShopRow'),
    ('PalmHighStreet',(396,775),(548,700),'gardens','CarportBungalow ConchCottage PalmNursery CourtyardApartments'),
    ('MarshApproach',(548,700),(623,665),'marsh','ConchCottage MobileHome CarportBungalow'),
    ('CivicHighStreet',(623,665),(623,632),'civic','CourtyardApartments UrbanTownhouses IslandPostOffice'),
    ('CentralAvenue',(623,632),(623,586),'center','ShopfrontFlats CornerMart ShopRow CourtyardRentals'),
    ('CollegeGardens',(623,586),(623,518),'civic','CommunityClinic HardwareFlats CourtyardApartments'),
    ('BayHighStreet',(623,518),(828,448),'grove','ConchCottage CourtyardApartments PalmNursery CarportBungalow'),
    ('CapeHighStreet',(828,448),(918,329),'cape','CarportBungalow ConchCottage MobileHome'),
    ('BeachHighStreet',(918,329),(918,260),'strand','KayakRental SurfShop Motel SouvenirShop'),
    ('LightkeeperRoad',(918,260),(1014,160),'cape','CourtyardApartments ConchCottage CarportBungalow'),
]

# Outer neighborhoods share access with the original high streets. Each record
# keeps its survey, street furniture and tenancy together.
OUTER_STREETS = [
    ('SlipwayRow', 62, 'quay', 'HardwareFlats AutoRepair ConchCottage', [
        (168,751),(148,751),(137,762),(137,800),(149,818),(187,818),(195,807)]),
    ('SaltmeadowRoad', 68, 'gardens', 'ConchCottage MobileHome CarportBungalow', [
        (182,818),(211,837),(357,837),(384,822),(417,822),(447,800),(447,775)]),
    ('WaterTowerLane', 56, 'gardens', 'CarportBungalow CourtyardApartments', [(318,811),(318,837)]),
    ('CitrusRoad', 70, 'gardens', 'ProduceMarket CarportBungalow ConchCottage', [
        (380,750),(380,711),(399,694),(399,682),(410,672),(486,672),(513,692),(529,692)]),
    ('GrowersLane', 54, 'marsh', 'MobileHome HardwareFlats', [(455,672),(455,697),(480,714)]),
    ('SouthBankRoad', 70, 'marsh', 'CarportBungalow ConchCottage MobileHome', [
        (447,800),(478,800),(531,757),(568,757),(598,738),(645,738),(670,713),(670,672)]),
    ('ReedLane', 54, 'marsh', 'ConchCottage MobileHome', [(558,700),(558,725),(578,751)]),
    ('SouthMarketStreet', 76, 'oldtown', 'ShopfrontFlats Laundromat ShopRow', [
        (623,695),(650,695),(670,708),(689,708),(709,688),(709,648)]),
    ('FoundryRoad', 92, 'civic', 'HardwareFlats CornerOffices BayResidences UrbanTownhouses', [
        (558,604),(573,587),(573,539),(590,523),(623,523)]),
    ('LibraryAvenue', 94, 'center', 'CornerBooks BayResidences CornerOffices ShopfrontFlats', [
        (623,577),(657,577),(676,590),(708,590),(723,605),(723,620)]),
    ('TerraceStreet', 74, 'civic', 'CourtyardRentals UrbanTownhouses ShopfrontFlats', [
        (655,546),(655,577),(655,620)]),
    ('CollegeDrive', 72, 'civic', 'BayResidences CornerBooks UrbanTownhouses', [
        (676,590),(676,565),(706,535),(724,535),(742,517),(742,498)]),
    ('InletRoad', 62, 'grove', 'ConchCottage CarportBungalow', [
        (590,523),(590,487),(607,469),(607,451),(646,417),(677,417),(694,405),(727,405),(727,420)]),
    ('BluffLane', 56, 'grove', 'MobileHome ConchCottage', [(628,434),(646,450),(670,450),(680,466)]),
    ('LagoonRoad', 66, 'grove', 'CarportBungalow CourtyardApartments ConchCottage', [
        (742,498),(814,498),(841,485),(884,485),(912,488),(966,488),(993,464),(993,436),(970,413),(938,413),(918,398)]),
    ('LagoonClose', 54, 'gardens', 'ConchCottage CarportBungalow', [(866,472),(866,485)]),
    ('ShorebirdLane', 60, 'cape', 'CarportBungalow ConchCottage MobileHome', [
        (940,413),(940,445),(954,462),(954,488)]),
    ('RidgeRoad', 66, 'grove', 'ConchCottage MobileHome CarportBungalow', [
        (765,420),(765,398),(808,398),(831,375),(831,289),(851,270),(918,270)]),
    ('HeadlandRoad', 70, 'cape', 'CarportBungalow ConchCottage CourtyardApartments', [
        (831,316),(818,301),(821,281),(821,237),(846,212),(872,197),(913,197),(937,177),(970,177),(990,196)]),
    ('KeeperCross', 58, 'cape', 'ConchCottage CarportBungalow', [(881,197),(881,232),(899,247),(918,247)]),
    ('WindwardRoad', 70, 'cape', 'ConchCottage CourtyardRentals MobileHome', [
        (990,196),(1010,196),(1031,176),(1061,176),(1080,196),(1080,243),(1064,261),(1064,282),(1076,294),(1076,305),(1060,313)]),
    ('PalmBeachLane', 60, 'strand', 'ConchCottage CourtyardRentals SurfShop', [
        (1008,268),(1008,237),(1025,221),(1080,221)]),
    ('DuneCourt', 54, 'gardens', 'MobileHome ConchCottage CarportBungalow', [
        (1039,221),(1039,246),(1064,262)]),
]
for name, width, profile, tenants, points in OUTER_STREETS:
    STREETS.append((name, width, points))

JUNCTIONS.update({
    'SlipwayRow': [(0,'HarborRoad'),(-1,'OrchardLane')],
    'SaltmeadowRoad': [(0,'SlipwayRow'),(-1,'Highway')],
    'CitrusRoad': [(0,'BayGardens'),(-1,'MarshRoad')], 'SouthBankRoad': [(0,'SaltmeadowRoad')],
    'ReedLane': [(-1,'SouthBankRoad')], 'SouthMarketStreet': [(0,'Highway'),(-1,'CivicRoad')],
    'FoundryRoad': [(-1,'Highway')], 'LibraryAvenue': [(-1,'RetailCross')],
    'TerraceStreet': [(0,'NorthGardens')], 'CollegeDrive': [(0,'LibraryAvenue')],
    'InletRoad': [(0,'FoundryRoad')],
    'BluffLane': [(0,'InletRoad'),(-1,'NorthGardens')], 'LagoonClose': [(0,'GroveLane')],
    'ShorebirdLane': [(0,'LagoonRoad')], 'HeadlandRoad': [(-1,'Highway')],
    'KeeperCross': [(-1,'Highway')], 'WindwardRoad': [(0,'Highway')],
    'DuneCourt': [(-1,'WindwardRoad')],
})

STREET_PROFILES = {name: profile for profile, (names, *_) in PROFILES.items()
                   for name in names.split()}
STREET_PROFILES.update({name: profile for name, _, profile, _, _ in OUTER_STREETS})

# Curbside pullouts. Shared fleet entries are parked with their destination,
# clear of the travel lane, the pedestrian through route and the next junction.
BAKERY_PARKING = (304.21875, 775)
PARKING = [
    ('MarketHighStreet','Highway',(306,775),-1,('Pickup','MuscleCoupe')),
    ('MarketHighStreet','Highway',(328,775),1,('FullsizeSedan','DeliveryScooter','SportMotorcycle')),
    ('HarborRoad','HarborRoad',(264,729),-1,('MarinaCart','ReeferTruck')),
    ('FishLane','FishLane',(278,739.5),1,('FlatbedTow','DeliveryVan')),
    ('MarketCross','HarborRoad',(284,729),1,('IslandBus',)),
    ('CentralAvenue','ExchangeStreet',(570,604),1,('SheriffCruiser','ExecutiveSedan')),
    ('CivicRoad','CivicRoad',(696,648),-1,('BoxAmbulance','IslandFireEngine')),
    ('RetailCross','RetailCross',(669,620),1,('StretchLimo','Roadster','MidengineSupercar')),
    ('CivicRoad','CivicRoad',(660,648),1,('CompactSedan','FamilyMinivan')),
    ('CivicMews','CivicMews',(667,672),1,('RetroMicrocar','RefuseTruck')),
    ('StrandRoad','StrandRoad',(1019,313),1,('BeachATV','BeachCruiser')),
    ('BeachStreet','BeachStreet',(983,289),-1,('StationWagon','LuxurySUV')),
    ('MarketHighStreet','Highway',BAKERY_PARKING,-1,('StarterCar',)),
    ('MarketHighStreet','Highway',(313,775),-1,('CargoBicycle','SidecarMotorcycle','WoodenTrolley')),
    ('FishLane','FishLane',(265,739.5),-1,('BoatTow',)),
    ('FishLane','FishLane',(266,739.5),-1,('DirtBike','ShortJeep')),
    ('HarborRoad','HarborRoad',(193,751),1,('TipperTruck',)),
    ('ChapelGreen','ChapelGreen',(229,760),1,('IcePlantTractor','ElectricForklift')),
    ('HarborRoad','HarborRoad',(342,750),1,('StreetSweeper',)),
    ('MarketCross','MarketCross',(296,782),1,('PostalStepVan',)),
    ('WaterTowerLane','WaterTowerLane',(318,828),-1,('BucketTruck',)),
    ('BayGardens','BayGardens',(480,714),1,('NurseryTractor',)),
    ('CitrusRoad','CitrusRoad',(431,672),1,('MarketCargoBicycle',)),
    ('MarshRoad','MarshRoad',(541,664),-1,('CruiserMotorcycle',)),
    ('BeachStreet','BeachStreet',(937,289),-1,('Pedicab','CaboverCamper')),
    ('BeachStreet','BeachStreet',(970,289),-1,('GolfCart','ResidentialPostVan')),
    ('BeachStreet','BeachStreet',(990,289),1,('Lowrider',)),
    ('StrandRoad','StrandRoad',(1020,313),-1,('DuneBuggy',)),
    ('StrandRoad','StrandRoad',(1047,313),-1,('SurfVan',)),
]

# Small public places on the quieter streets. Coordinates in each planting plan
# run along the street and then away from it, starting at the back of the footway.
GREENS = [
    ('NetMendersYard','BoatyardLane',(246,719),1,'wood',[
        ('FishCleaningTable',-98,69),('StackedCrabPots',-97,109),('CoiledHawser',-49,115),
        ('WeatheredPile',-128,148),('WeatheredPile',126,148),('HarborFingerpost',114,12),
        ('FishingRodBucket',80,104),('ShortBench',84,71)]),
    ('ChapelGarden','ChapelGreen',(192,766),-1,'lawn',[
        ('LiveOak',-88,107),('SlabBench',-82,52),('DrinkingFountain',73,29),
        ('DoubleAgapanthus',88,85),('Agapanthus',109,103),('PicketFence',-115,165),
        ('PicketFence',-50,165),('PicketFence',50,165),('PicketFence',115,165),('CourtyardLamp',-47,25)]),
    ('NurseryCourt','BayGardens',(480,714),1,'gravel',[
        ('Kumquat',-99,71),('Kumquat',-53,110),('Hibiscus',79,92),
        ('Hibiscus',116,97),('GardenHose',107,133),('TimberFlowerBox',-91,22),
        ('PicnicTable',78,41),('GlobeLamp',-43,19),
        ('TimberBollard',-22,12),('TimberBollard',22,12)]),
    ('CanalCommon','CanalLane',(560,677),1,'lawn',[
        ('SilkTree',98,110),('PicnicTable',72,49),('DrinkingFountain',-52,27),
        ('CrossBraceRail',-99,165), ('CrossBraceRail',-33,165), ('CrossBraceRail',33,165), ('CrossBraceRail',99,165),
        ('SawPalmetto',-115,92),('BlueFescue',-70,108)]),
    ('CivicReadingCourt','CivicRoad',(673,648),-1,'brick',[
        ('TreeArcBench',-91,87),('OpenCrownTree',-91,91),('PerforatedBench',80,103),
        ('GlobeTopiary',103,38),('GlobeTopiary',-106,38),('GlobeLamp',48,24),
        ('TripleHoopRack',-42,128),('DualStreamBin',125,118)]),
    ('OrchardGreen','GroveLane',(803,472),1,'lawn',[
        ('LiveOak',-97,91),('Kumquat',80,118),('Kumquat',118,78),('PicnicTable',70,43),
        ('ShortBench',-21,48),('PicketFence',-115,165),('PicketFence',-50,165),
        ('PicketFence',50,165),('PicketFence',115,165)]),
    ('BeachBusCourt','BeachStreet',(1022,289),1,'stone',[
        ('BusStopFlag',-101,19),('PerforatedBench',-79,55),('CycleAFrame',6,57),
        ('CoconutPalm',98,119),('StreetLitterBin',-119,59),('FootRinse',-64,131),
        ('LowSeaOats',103,69),('GooseneckLamp',49,20)]),
    ('CapePicnicGreen','LighthouseLane',(935,247),1,'lawn',[
        ('SeaGrape',-100,112),('PicnicTable',-80,64),('PicnicTable',92,75),
        ('CrossBraceRail',-99,165), ('CrossBraceRail',-33,165), ('CrossBraceRail',33,165), ('CrossBraceRail',99,165),
        ('BroadSaltScrub',93,130),('HarborFingerpost',107,21)]),
]

# Public parcels use local tile coordinates: x along the horizontal frontage,
# depth inland from the sidewalk. The first path in each plan starts at the curb.
# Each planted strip has its own material and repeated planting rhythm.
PUBLIC_PARCELS = {
    'SlipwayStore': dict(road='SlipwayRow', gate=(168,818), side=-1, half=10.5, depth=13, floor='gravel',
        paths=[('concrete',2.5,[(0,-1),(0,9),(6,9)]), ('wood',2,[(-8,4),(-3,4),(-1,3)])],
        beds=[],
        objects=[('TrailerWinch',-6,6),
                 ('TrailerWinch',-3.5,6),('StackedCrabPots',-8,2),('StackedCrabPots',-6.4,2),
                 ('HandTruck',-4,2),('WeatheredPile',3,1),('WeatheredPile',8,1),
                 ('GooseneckLamp',2,4),('CoiledHawser',4,7),('FishCleaningTable',6,7),
                 ('CrabPot',7.7,7.1),('WeatheredPile',-8,12),('WeatheredPile',8,12)]),
    'CitrusNursery': dict(road='CitrusRoad', gate=(431,672), side=-1, half=13, depth=19, floor='gravel',
        paths=[('stone',1.7,[(0,-1),(0,16)]),('stone',1.3,[(-11,10),(11,10)])],
        beds=[('mulch',x,d,x+8,d+4.8,'Kumquat',2.8,2.4)
              for x in (-10.8,2.8) for d in (3,12)],
        objects=[('TimberFlowerBox',-2.6,1.2),('GardenHose',3,1.2),('HandTruck',-2.3,16),
                 ('PicnicTable',4,18),('PathLight',1.5,6),('PathLight',1.5,14)]),
    'LibrarySquare': dict(road='LibraryAvenue', gate=(641,577), side=-1, half=11, depth=15, floor='brick',
        paths=[('stone',2.4,[(0,-1),(0,13)]),('stone',1.7,[(-10,8),(10,8)])],
        beds=[('lawn',x,d,x+5,d+4,'ItalianCypress',2.5,4)
              for x in (-9,4) for d in (2.5,10)],
        objects=[('PerforatedBench',-6,7),('PerforatedBench',6,7),('SlabBench',-6,9.4),
                 ('SlabBench',6,9.4),('GlobeLamp',-2,2),('GlobeLamp',2,2),('GlobeLamp',-2,12),
                 ('GlobeLamp',2,12),('DrinkingFountain',2.5,5),('TripleHoopRack',-8,1)]),
    'LagoonCommon': dict(road='LagoonRoad', gate=(931,488), side=1, half=13, depth=15, floor='lawn',
        paths=[('gravel',1.8,[(0,-1),(0,3),(-2,5),(-7,5),(-9,8),(-7,11),(5,11),(8,8),(6,5),(-2,5)])],
        beds=[('mulch',-5,6.4,4,9.4,'BlueFescue',2,1.5)],
        objects=[('LiveOak',-10,3),('LiveOak',10,3),('SeaGrape',-10.7,12),('SeaGrape',10,12),
                 ('PicnicTable',-6,3.5),('PicnicTable',6,3.5),('ShortBench',-5,12.7),
                 ('ShortBench',4,12.7),('DrinkingFountain',2,2),('PathLight',-3,3.7),
                 ('PathLight',7,10.9),('PathLight',-8,10.9)]),
    'HeadlandGrove': dict(road='HeadlandRoad', gate=(892,197), side=-1, half=10, depth=14, floor='lawn',
        paths=[('gravel',1.5,[(0,-1),(0,3),(3,5),(3,8),(0,10),(-6,10)])],
        beds=[('litter',-9,2,-3,8,'SeaGrape',3,3),('litter',5,6,9,13,'SeaGrape',4,3.5)],
        objects=[('PicnicTable',-4,11.5),('PicnicTable',0,12.1),('ShortBench',5.2,4),
                 ('HarborFingerpost',1.3,1),('CourtyardLamp',-1.3,1),
                 ('BasaltCluster',-8,12.4),('BroadSaltScrub',-7,13.3)]),
}

# Three public entrances into the wooded interior between the bay and college.
# Route stations are in the island survey, so each end meets a real street.
BAY_WALKS = [
    [(680,493),(687,493),(695,486),(703,486),(711,481)],
    [(712,448),(712,461),(707,468),(707,475),(711,481)],
    [(711,481),(719,484),(723,492),(730,497),(737,502),(742,502)],
]
BAY_CLEARINGS = [
    ((695,482), [('LiveOak',-3,0),('LiveOak',1,-2),('SawPalmetto',2,1),
                 ('PicnicTable',0,2),('ShortBench',-2,2.6)]),
    ((716,469), [('SeaGrape',1,-2),('SeaGrape',-2,0),('SeaGrape',2,1),
                 ('SawPalmetto',3,2),('SawPalmetto',0,1)]),
    ((722,482), [('LiveOak',2,-1),('LiveOak',-1,-2),('PicnicTable',-1,1),
                 ('DrinkingFountain',1,2),('ShortBench',2,2)]),
    ((733,494), [('SeaGrape',2,-1),('SeaGrape',-1,-2),('SawPalmetto',0,1),
                 ('BroadSaltScrub',2,2)]),
]

# Building origins, deck centerlines and loose furniture share the island survey.
# Short branches meet service counters, stairs and open bays at the sand level.
BEACH_COURTS = {
    'BathingTerrace': dict(
        buildings=[('BeachSnackKiosk','Front',(1015,334.5)), ('BeachPicnicPavilion','Front',(1020.2,335.2))],
        walks=[[(1009,332),(1017.6,332),(1017.6,337),(1015,337),(1015,335.5)],
               [(1017.6,337),(1020.7,337),(1020.7,335.8)]],
        decks=[(1013,334.6,1022.1,337.5)],
        props=[('ChalkMenu',1013,336),('StreetLitterBin',1022.6,337.1),
               ('PathLight',1017,330.9),('CourtyardLamp',1012.5,337.15),('PicnicTable',1022.9,334.2)]),
    'SportsBathhouse': dict(
        buildings=[('BeachBathhouse','Front',(1037,347))],
        walks=[[(1046,343),(1044.3,343),(1044.3,349.3),(1037,349.3),(1037,347.85)]],
        decks=[(1034.6,347.1,1041.2,350.1)],
        props=[('TowelRail',1040.1,347.7),('FootRinse',1040.2,348.8),
               ('ShortBench',1035.2,349.3),('CourtyardLamp',1039.6,350.1)]),
    'BoardRentalLanding': dict(
        buildings=[('KayakRental','Front',(1095,330))],
        walks=[[(1112,339),(1109,337.6),(1094,337.6),(1092.9,336),(1092.9,331.05)]],
        decks=[(1091.7,330.5,1096.8,332.1)],
        props=[('CourtyardLamp',1091.9,331.65),('TowelRail',1091,332.2),('FootRinse',1091,333.4),('HarborFingerpost',1104.2,336.5)]),
    'NorthDuneShelter': dict(
        buildings=[('BeachPicnicPavilion','Front',(1108,242))],
        walks=[[(1111,239),(1111,243.5),(1108.5,243.5),(1108.5,242.55)]],
        decks=[(1106.3,241.6,1110.2,243.9)],
        props=[('DrinkingFountain',1110.5,241),('ShortBench',1105.4,243.5)]),
    'SouthPicnicDeck': dict(
        buildings=[('BeachPicnicPavilion','Side',(1058,386))],
        walks=[[(1054,389.5),(1054,386.4),(1057.55,386.4)]],
        decks=[(1055.5,384.9,1059.2,387.1)],
        props=[('PicnicTable',1057.4,388.2),('StreetLitterBin',1054.9,388.3),('PathLight',1056,385.2)]),
    'NorthSwimClub': dict(
        buildings=[('BeachBathhouse','Front',(1108,225))],
        walks=[[(1111,239),(1107,239),(1107,228),(1108,227),(1108,225.85)]],
        decks=[(1105.6,224.3,1110.5,227.6)],
        props=[('TowelRail',1104.9,227.15),('FootRinse',1105.4,228),
               ('ShortBench',1111,227),('PathLight',1107.85,231.5)]),
    'EastSurfSchool': dict(
        buildings=[('SurfShop','Front',(1130.5,302))],
        walks=[[(1122,311),(1124,308),(1130.1,305.4),(1130.1,302.85)],
               [(1130.1,305.4),(1133.8,305.4),(1134.45,306.85)]],
        decks=[(1128.1,301.4,1134.1,305.9)],
        props=[('PaddleboardRack',1133.1,303.95),('BeachGearWagon',1126.35,309.2),
               ('FootRinse',1127.75,304.8),('ShieldedWalkLight',1128.2,307.9),
               ('RescueFlag',1132.6,307.2),('RescueBoard',1133.4,308)]),
    'WestCovePicnic': dict(
        buildings=[('BeachSnackKiosk','Front',(978.8,369)),
                   ('BeachPicnicPavilion','Front',(973.4,369))],
        walks=[[(982.2,365.7),(982.2,371.3),(978.8,371.3),(978.8,369.92)],
               [(978.8,371.3),(973.9,371.3),(973.9,369.65)]],
        decks=[(971.4,368.85,980.7,371.8)],
        props=[('ChalkMenu',980.65,370.3),('PicnicTable',973.7,373.5),
               ('StreetLitterBin',975.8,368.35),('DrinkingFountain',971,371.3),
               ('CourtyardLamp',977.15,372.15)]),
    'SouthShellWalk': dict(
        buildings=[],
        walks=[[(1054,386.4),(1051.2,386.4),(1051.2,382.25)],
               [(1054,386.4),(1055,384),(1055,377.8),(1051.4,377.8),(1051.4,379.5)]],
        decks=[(1048.65,378.3,1054.35,382.95)],
        props=[('ShortBench',1049.1,383.6),('PathLight',1055.9,381.4),
               ('MediumSeaOats',1048.2,378.7),('RootedHummock',1048.1,380.4),
               ('DrinkingFountain',1048.4,382.6)]),
    'EsplanadeCoffee': dict(
        buildings=[('WalkupCoffee','Front',(1007,391))],
        walks=[[(1009,393.4),(1008.5,392.55),(1008.3,391.95)]],
        decks=[(1004.75,391.8,1009.8,393.6)],
        props=[('ChalkMenu',1003.85,392.55),('ShortBench',1005.3,393.45)]),
    'EsplanadeDining': dict(
        buildings=[('TideTerrace','Front',(1023,399))],
        walks=[[(1024.6,402.6),(1023,402),(1023,400.55)]],
        decks=[(1018.9,399.8,1027.5,402)],
        props=[('CourtyardLamp',1019.15,401.6),('ChalkMenu',1028.4,401.1)]),
    'GalleryMarket': dict(
        buildings=[('SouvenirShop','Front',(1037,391))],
        walks=[[(1039.6,395),(1037,394),(1037,392.35)]],
        decks=[(1033.4,392.1,1040.8,394.3)],
        props=[('ShortBench',1033.65,394.9),('StreetLitterBin',1041.5,394.15)]),
    'SouthBeachCycles': dict(
        buildings=[('BikeRental','Front',(1027,409))],
        walks=[[(1027.9,411.75),(1027.9,409.85)]],
        decks=[(1024.8,409.3,1029.7,411.6)],
        props=[('BikeRack',1030,410.6),('IslandWayfinder',1025.1,411.9)]),
    'HeadlandAnglers': dict(
        buildings=[('BaitCharterShack','Front',(1117.35,257.9))],
        walks=[[(1115.7,255.2),(1114.25,256.3),(1114.25,259.55),(1117.95,259.55),(1117.95,258.93)]],
        decks=[(1115.35,258.5,1120.7,260.1)],
        props=[('BaitBucket',1119.65,260.0),('CoiledHawser',1119.3,261.25)]),
    'OuterBeachPatrol': dict(
        buildings=[('LifeguardTower','Front',(1083,379))],
        walks=[[(1079.6,375.4),(1083,375.4),(1083,376.8)]],
        decks=[],
        props=[('PortableCooler',1081,378),('PathLight',1081.1,374.5)]),
    'NorthPointWatch': dict(
        buildings=[('LifeguardTower','Front',(1102,185))],
        walks=[[(1099.8,187.6),(1099.8,182.6),(1102,182.6)]],
        decks=[],
        props=[('LifebuoyStand',1103.6,186.75),('RescueBoard',1101.2,186.9)]),
    'DuneCoffeeCourt': dict(
        buildings=[('PalmPress','Front',(1119.3,277.5)),
                   ('BeachPicnicPavilion','Front',(1114.4,280.5))],
        walks=[[(1123.2,279.8),(1119.9,279.8),(1119.9,278.75)],
               [(1119.9,279.8),(1118.1,279.8),(1117.3,282.2),(1114.9,282.2),(1114.9,281.15)]],
        decks=[(1116.9,278.55,1121.8,280.25),(1112.8,281.15,1116.9,282.65)],
        props=[('ChalkMenu',1124.03,279.0),('PicnicTable',1112.4,283.45),
               ('DrinkingFountain',1117.9,281.95)]),
    'EastSwimCourt': dict(
        buildings=[('BeachBathhouse','Front',(1102.8,345.6))],
        walks=[[(1100.4,348.1),(1102.45,348.1),(1102.45,346.5)]],
        decks=[(1100.2,346.35,1105.55,348.7)],
        props=[('TowelRail',1105.25,347.35),('FootRinse',1105.25,348.45)]),
    'SurfLaunch': dict(
        buildings=[('SurfShop','Front',(1086.8,360))],
        walks=[[(1082,362.6),(1086.4,362.6),(1086.4,360.95)]],
        decks=[(1084.5,360.95,1089.2,363.15)],
        props=[('PaddleboardRack',1090,362),('BeachGearWagon',1090.15,363.2)]),
    'FamilyBeachBakery': dict(
        buildings=[('CubanBakery','Front',(1014.7,354.6))],
        walks=[[(1011.5,357.8),(1014.05,357.8),(1014.05,356.6)]],
        decks=[(1011.3,356.4,1018.4,358.35)],
        props=[('OpenCafeTable',1017.7,357.35),('ChalkMenu',1010.65,355.8)]),
    'SouthSwimKiosk': dict(
        buildings=[('BeachSnackKiosk','Front',(1057.9,397.2))],
        walks=[[(1060.7,400.8),(1057.9,400),(1057.9,398.3)]],
        decks=[(1055.9,398,1059.8,400.35)],
        props=[('StreetLitterBin',1060.2,399.15),('ShortBench',1055.7,398.5)]),
    'SouthDuneShelter': dict(
        buildings=[('BeachPicnicPavilion','Front',(1028,433))],
        walks=[[(1030.55,434.65),(1028.5,434.65),(1028.5,433.65)]],
        decks=[(1026.15,433.55,1030.65,435.05)],
        props=[('PicnicTable',1026,436),('DrinkingFountain',1030.5,432.2)]),
}

# Shared junctions connect the local decks into one public beach network.
# Timber serves storefronts; longer, quieter stretches follow compacted sand.
BEACH_LINKS = [
    ('WestAccess', 'sandtrail', [(982.2,365.7),(982.2,361.6),(989,355),(1002,349),(1010,343),(1017.6,339)]),
    ('BathhouseLink', 'wood', [(1017.6,339),(1020.5,341.3),(1028.6,341.3),(1032,343),(1046,343)]),
    ('CoveWalk', 'sandtrail', [(978.7,375.2),(983,379),(990,379.6),(998.5,385.5),(1001.5,389),(1002.5,394.45),(1006,394.45),(1009,393.4)]),
    ('DiningWalk', 'wood', [(1009,393.4),(1013,393.4),(1017,396),(1017,400),(1019.5,402.6),(1024.6,402.6)]),
    ('CycleAccess', 'wood', [(1024.6,402.6),(1029.8,402.6),(1031.35,405),(1031.35,411.75),(1027.9,411.75)]),
    ('LagoonBeachApproach', 'gravel', [(989,428),(993,427.5),(997,425.8),(1002,423.5),
                                      (1008,419),(1016,418),(1021,416.2)]),
    ('CycleBeachPath', 'sandtrail', [(1021,416.2),(1024.6,414.2),(1027.9,411.75)]),
    ('SouthSwimAccess', 'sandtrail', [(1031.35,411.75),(1035,412.3),(1038.4,413.6),(1041.8,413.6)]),
    ('GalleryEsplanade', 'wood', [(1029.8,402.6),(1033,401),(1035,397),(1039.6,395),
                                  (1044,395),(1047.5,392),(1054,389.5)]),
    ('PatrolWalk', 'sandtrail', [(1055,384),(1060,384.6),(1067,380),(1075,377.9),(1079.6,375.4)]),
    ('RentalWalk', 'sandtrail', [(1079.6,375.4),(1082,369),(1082,362.6),(1082,358.5),(1087.4,349),(1084.3,339.5)]),
    ('SwimmersAccess', 'sandtrail', [(1104,312),(1112,311.55),(1122,311)]),
    ('SurfWalk', 'sandtrail', [(1112,339),(1115,332),(1118,323),(1122,311)]),
    ('DuneWalk', 'sandtrail', [(1124.1,273.3),(1123.2,279.8),(1127.5,287.5),(1127,295),
                               (1123,298.3),(1122.1,302.7),(1121.7,304.3),(1124,308)]),
    ('NorthPointTrail', 'sandtrail', [(1108,227),(1111.95,227.9),(1111.95,223),(1108.5,217.5),
                                     (1105.45,207),(1105.5,200),(1103.1,192.7),(1099.8,187.6)]),
    ('EastSwimTrail', 'sandtrail', [(1109,337.6),(1107.5,341.6),(1106.3,345.35),
                                   (1106.3,349.4),(1102.2,349.4),(1100.4,348.1)]),
    ('BakeryTrail', 'sandtrail', [(1002,349),(1003.35,351.4),(1006.2,355.6),(1009,357.7),(1011.5,357.8)]),
    ('KioskTrail', 'sandtrail', [(1054,389.5),(1058.4,390.4),(1060.9,394.25),(1060.95,398.1),(1060.7,400.8)]),
    ('SouthDuneTrail', 'sandtrail', [(1038.4,413.6),(1036.1,415.5),(1035.4,420.4),
                                     (1033.1,424.7),(1032.45,429),(1030.55,434.65)]),
]
 
# Walks here cross open sand. Furniture stays around these routes, with timber
# reserved for the existing building forecourts and their short extensions.
BEACH_POCKETS = {
    'NorthDunePicnic': dict(
        walks=[[(1108.5,243.5),(1112,246),(1112,252.7),(1115.7,255.2)]],
        props=[('PicnicTable',1113.9,250.3),('CoconutPalm',1114.8,248.9),
               ('PortableCooler',1115.6,250.5),('ShortBench',1110.2,253.2),
               ('CompactSaltScrub',1109.7,250.4),('JoinedSaltScrub',1108.7,251.2),
               ('TallSeaOats',1108.8,249.9),('WindsweptShrub',1107.15,251.5)]),
    'HeadlandFishing': dict(
        walks=[[(1115.7,255.2),(1114.25,256.3),(1114.25,259.55),(1117.5,263),(1120,269.4),(1124.1,273.3)]],
        props=[('FishingRodBucket',1122,269.3),('BaitBucket',1122.65,269.6),
               ('FoldingPatioChair',1121.4,268.65),('PortableCooler',1120.65,267.85),
               ('SandstoneLedge',1120,265.5),('WindsweptShrub',1117.15,266.3),
               ('HalfDrySaltScrub',1117.6,267.4),('CompactSaltScrub',1116.5,266.9)]),
    'SurfSchoolFitting': dict(
        pads=[('wood',(1124.3,300.05,1128.2,303.85))],
        walks=[[(1124,308),(1125.5,304.7),(1126.8,302)]],
        props=[('BeachDisplayRack',1127.2,300.6),('TowelRail',1125.8,301),
               ('ShortBench',1124.55,303.3),('DualStreamBin',1123.1,303.35),
               ('DuneGrass',1121.6,299.1),('WindsweptShrub',1120,299.6)]),
    'RentalRigging': dict(
        pads=[('wood',(1083,334.15,1086.6,336.9))],
        walks=[[(1092.9,336),(1090,336),(1087.4,337.5),(1084.3,339.5)]],
        props=[('CoiledHawser',1089.55,334.9),
               ('BeachGearWagon',1085.8,336.1),('PaddleboardRack',1083.6,336.3),
               ('TowelRail',1082.8,338),('CoiledHawser',1085.7,334.95)]),
    'BathingTerraceRefreshments': dict(
        pads=[('wood',(1022,334.6,1028.1,337.5)),('wood',(1024.95,337.5,1029.1,340))],
        walks=[[(1017.6,337),(1017.6,339),(1023.6,339),(1026,337.8)]],
        props=[('BaggedIceFreezer',1024.1,335.1),('DrinkDisplayRack',1024.15,336.4),
               ('GelatoCart',1025.9,336.3),('DualStreamBin',1027.35,335.8),
               ('OpenCafeTable',1027.5,339.2),('WaveBannerLamp',1023.1,340.1)]),
    'CoveDining': dict(
        pads=[('wood',(977,371.75,982.5,374.2))],
        walks=[[(973.9,371.3),(976.1,371.3),(976.1,374.3),(978.7,375.2)]],
        props=[('PatioTable',978.15,373.35),('PicnicTable',974.2,375.8),
               ('BaggedIceFreezer',980.15,372.25),('DrinkDisplayRack',981.65,372.6),
               ('BroadSaltScrub',971.7,374.5),('CompactSaltScrub',970.45,375.4)]),
    'GalleryDuneGarden': dict(
        walks=[[(1055,384),(1058.9,382.8),(1062.3,382.8),(1064.5,385.4)]],
        props=[('ShortBench',1060.7,381.7),('SandstoneLedge',1061.5,380.3),
               ('LowSeaOats',1059.95,380.3),('JoinedSaltScrub',1062.6,379.4),
               ('HalfDrySaltScrub',1063.55,380.4),('WindsweptShrub',1065,380.2),
               ('SandstoneLedge',1066.5,382.35),('CreepingSaltScrub',1065.6,383.2)]),
    'PatrolService': dict(
        pads=[('gravel',(1084.05,372.8,1088.95,375))],
        walks=[[(1083,375.4),(1085.5,375.4),(1087.2,377.3)]],
        props=[('BeachGearWagon',1088.3,374.3),
               ('RescueBoard',1088.1,375.75),('DrinkCrates',1084.6,373.85)]),
    'ShelterDuneWalk': dict(
        walks=[[(1030.55,434.65),(1028.2,440),(1028.7,447.3),(1025,456),
                (1020.5,463),(1019,469.5),(1014.5,475.8)]],
        props=[('ShortBench',1026.7,448),('WindsweptShrub',1025.1,447),
               ('LowSeaOats',1024,448.3),('SandstoneLedge',1018.7,463.1)]),
    'LagoonSwimWatch': dict(
        walks=[[(1014.5,475.8),(1017,483),(1016.5,491),(1010,499.6),
                (1011,509),(1016.3,517.5),(1016.7,524.5),(1014,530.8),
                (1012.8,534.8)]],
        props=[('LifeguardChair',1018.8,526),('RescueFlag',1020.1,525.4),
               ('RescueBoard',1019,527.1),('LifebuoyStand',1017.5,526.8),
               ('FootRinse',1013.7,508.3),('TowelRail',1014.9,509.2)]),
    'LagoonPalmPicnic': dict(
        pads=[('wood',(941.4,536.4,948,540.7))],
        walks=[[(936.2,511.5),(937.6,518.3),(935.4,525),(939,531.2),
                (945.6,536.5),(945.6,540.7),(944.2,547.5),(938.7,554.3),
                (938,558.8)]],
        props=[('CoconutPalm',940.9,535.4),('PicnicTable',943.2,538.4),
               ('PortableCooler',942.3,539.6),('ShortBench',947.2,537.25),
               ('StreetLitterBin',947.45,540.1),('CoconutPalm',949.5,536.7),
               ('BroadSaltScrub',939.9,536.9)]),
    'LagoonPaddleBeach': dict(
        walks=[[(884,516),(886.2,525.2),(884.6,535.4),(888.3,543.5),
                (886.8,550.6),(887.9,556.4),(891,560.1),(891.06,562.6)]],
        props=[('PaddleboardRack',888.1,559.7),('BeachGearWagon',885.8,558.7),
               ('CoiledHawser',886.8,561),('LifebuoyStand',892.6,560.9)]),
    'LagoonShoreCourt': dict(
        walks=[[(842.1,520.2),(839.3,528.8),(841.1,537),(838.5,544.3),
                (837.8,548.7),(838.8,554.6),(834.5,563),(835.2,570.5),
                (832.8,578.7)]],
        props=[('BeachActivityArea',844,549),('ShortBench',849,547.6),
               ('PortableCooler',849.3,548.9),('TowelRail',849,550.1),
               ('CoconutPalm',835.3,545.4),('CompactSaltScrub',834.2,546.5)]),
    'SouthPointFishing': dict(
        walks=[[(757,561.3),(762.6,568.2),(768,572.3),(772.3,580.6),
                (778.5,585),(781.3,591.3),(785.5,596.3),(787.5,601.8),
                (789.3,604.5)]],
        props=[('SandstoneLedge',791.1,601),('WindsweptShrub',789.2,600.1),
               ('FishingRodBucket',792.5,601.9),('FoldingPatioChair',791.5,602.4),
               ('BaitBucket',792.8,602.8),('HalfDrySaltScrub',788.5,601.3)]),
}

# Native scrub grows in small colonies between the more intensively used areas.
STRAND_DUNE_GROUPS = [
    (1110,258.5),(1110.8,271.7),(1117.8,285.6),(1112.3,293),
    (1106.8,303),(1090.5,323.3),(1076.4,341.3),(1068.5,344.8),
    (1031.6,339.5),(988.3,345.6),(981,354.5),(1040.5,375.8),(1071.8,379.4),
]
