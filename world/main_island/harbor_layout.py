"""Ferry berth in island coordinates and deck rectangles in the building plan."""
from island_blocks import QUAY

FERRY_PLAN = (5448, -6294)
FERRY_SITE = (FERRY_PLAN[0] + QUAY[0], FERRY_PLAN[1] + QUAY[1])
GANGWAY = (-229, -30, -75, 23)
PONTOON = (-272, -58, -222, 56)


def deck_on_map(rect):
    x, y = FERRY_SITE
    left, north, right, south = rect
    return (x+left, y+round(.6*north), x+right, y+round(.6*south))
