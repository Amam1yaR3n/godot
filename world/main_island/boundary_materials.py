"""Select a coherent enclosure per property, using the street or court's land use."""
from island_blocks import HIGH_STREET, STREET_PROFILES

WALL_MODULES = {'PrecastWall', 'FieldstoneWall', 'BrickGardenWall', 'BreezeBlockWall'}
RUN_MODULES = WALL_MODULES | {'RoundedHedge', 'BroadHedge', 'PittosporumHedge',
                              'HibiscusHedge', 'SparseHedge', 'HedgeModule'}

RAIL_MODULES = {'SteelPaling','CedarSlatRail','PicketPanel','CrossBracePanel','QuayRopePanel',
                'TimberFence','PierRail'}
RUN_MODULES |= RAIL_MODULES

# A property chooses once. Repeated entries express the prevailing material
# in that district. The same atlas supplies every return, corner and end post.
PALETTES = {
    'center': 'PrecastWall PrecastWall SteelPaling SteelPaling CrossBracePanel BrickGardenWall HedgeModule PierRail',
    'civic': 'PrecastWall PrecastWall SteelPaling SteelPaling PierRail CrossBracePanel BrickGardenWall HedgeModule PittosporumHedge',
    'residences': 'PrecastWall SteelPaling PierRail CrossBracePanel BrickGardenWall YardWall RoundedHedge HedgeModule',
    'oldtown': 'BrickGardenWall BrickGardenWall FieldstoneWall CedarSlatRail PicketPanel TimberFence BroadHedge HibiscusHedge',
    'quay': 'QuayRopePanel CrossBracePanel FieldstoneWall BrickGardenWall SparseHedge PittosporumHedge TimberFence',
    'gardens': 'HibiscusHedge HibiscusHedge RoundedHedge HedgeModule SparseHedge FieldstoneWall BrickGardenWall PicketPanel CedarSlatRail TimberFence',
    'grove': 'PittosporumHedge BroadHedge HibiscusHedge SparseHedge HedgeModule FieldstoneWall CedarSlatRail PicketPanel TimberFence',
    'marsh': 'SparseHedge SparseHedge PittosporumHedge FieldstoneWall TimberFence QuayRopePanel CedarSlatRail',
    'cape': 'PittosporumHedge BreezeBlockWall BreezeBlockWall RoundedHedge HibiscusHedge FieldstoneWall CedarSlatRail PicketPanel PierRail',
    'strand': 'BreezeBlockWall BreezeBlockWall PittosporumHedge HibiscusHedge QuayRopePanel QuayRopePanel CedarSlatRail PicketPanel',
}

PROFILES = {**STREET_PROFILES, **{name:profile for name,_,_,profile,_ in HIGH_STREET},
            'OldMarket':'oldtown', 'QuayWaterfront':'quay', 'HeadlandExchange':'center',
            'ExchangeAvenue':'center', 'CapeRetailWalk':'center', 'CapeResidences':'civic',
            'AtlanticStrand':'strand'}
COURT_PROFILES = dict(orchard='grove', allotment='gardens', grove='grove', garden='gardens',
                      beach='strand', civic='civic', service='center', quay='quay', harvest='marsh')


def enclosure_material(profile, seed):
    choices = PALETTES[profile].split()
    return choices[(seed >> 8) % len(choices)]
