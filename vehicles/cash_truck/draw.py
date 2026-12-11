"""Build the bank truck in map pixels. Local +Y points toward the grille."""
from math import pi
from pathlib import Path
from PIL import Image, ImageChops
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from vehicle_art import AMBER, BULB, GLASS, TAIL, Model, panel, project, render_at_density, ring, road_vehicle, rolling_sheets, tires
from commercial_art import ALLOY
from rolling_tiles import pack

TEAL = ("#375750", "#50776b", "#76988a")
CREAM = ("#b9aa91", "#ded1b8", "#f1e5cb")
IRON = ("#424646", "#575b59", "#767975")
BRASS = ("#a07c45", "#cd9f55", "#e6bf74")
WHEELS = (17, (-39, 44), 8, 5)


def shield(model, point):
    # Each relief layer sits on the same panel, from the brass rim to the keyhole.
    contour = [(-1, 6), (1, 6), (3, 4.8), (6.6, 4.2), (6.6, -.5),
               (5, -3.7), (0, -7.2), (-5, -3.7), (-6.6, -.5), (-6.6, 4.2), (-3, 4.8)]
    for scale, depth, ink in [(1, .2, "#866b43"), (.84, .38, "#e0b365")]:
        model.face([point(x * scale, z * scale, depth) for x, z in contour], ink)
    hole = [(-1, 2.6), (1, 2.6), (2, 1.4), (1.8, .1), (.8, -.7), (1.2, -3),
            (-1.2, -3), (-.8, -.7), (-1.8, .1), (-2, 1.4)]
    model.face([point(x, z, .55) for x, z in hole], "#685538")


def open_hold(m, batches):
    # The floor and recessed bulkhead are visible between the two door jambs.
    lining = ("#303d3c", "#495955", "#67756b")
    m.part("#39433f")
    m.box(-17, -59, 10, 34, 26, 4, IRON)
    m.box(-17, -38, 14, 34, 2, 34, lining)
    for side in (-1, 1):
        m.box(side*16.5-1, -59, 13, 2, 23, 35, lining)
        # Blown leaves fold back along the exterior, carrying the broken lock halves.
        m.part("#897e6b")
        m.box(side*18.5-.7, -58.8, 13, 1.4, 15.6, 34, CREAM)
        for z in (23, 34):
            m.box(side*19.4-.5, -54.5, z, 1, 10, 1.8, ALLOY)
    m.part("#44524b")
    m.box(-16, -59.1, 45.5, 32, 2.2, 2.8, IRON)
    if batches:
        notes = ("#597659", "#82a177", "#b2c7a1")
        stacks = [(0,0,0), (1,0,0), (3,0,0), (3,2,0), (3,2,1), (3,2,3)]
        for x, layers in zip((-14, -4, 6), stacks[batches]):
            for i in range(layers):
                y = -58 + i*.7
                z = 14 + i*3.6
                m.part("#52694d")
                m.box(x, y, z, 8.6, 8, 3.6, notes)
                m.detail()
                m.box(x+3, y-.13, z+.1, 2, 8.2, 3.6, CREAM)
    m.part()


def cargo_box(m, opened=False, batches=0):
    # A continuous waist stripe wraps all four corners, below the raised roof cap.
    for low, high, paint in [(10, 25, TEAL), (25, 27.2, BRASS), (27.2, 49, CREAM)]:
        lower = ring(18, -59, 25, low, 1.4)
        upper = ring(18, -59, 25, high, 1.4)
        if opened:
            for edge in range(1, len(lower)):
                end = (edge + 1) % len(lower)
                m.face([lower[edge], lower[end], upper[end], upper[edge]], paint)
        else:
            m.solid(lower, upper, paint)
    m.part("#938a77")
    panel(m, (18.5, -59.4, 25.4, 48, 2), (18.5, -59.4, 25.4, 51, 2), CREAM)
    panel(m, (18.5, -59.4, 25.4, 51, 2), (16.7, -57.6, 23.6, 53, 2), CREAM)
    m.part("#a1957e")
    panel(m, (7, -28, -13, 53, 1), (6.7, -27.7, -13.3, 54.2, 1), CREAM)
    m.detail()
    for side in (-1, 1):
        shield(m, lambda x, z, d: (side * (18 + d), -17 + x, 37.5 + z))
    shield(m, lambda x, z, d: (x * .69, 25 + d, 43 + .69*z))
    for x in (-13, 0, 13):
        for y in (-59.7, 25.2):
            m.box(x - 1.4, y, 48.8, 2.8, .8, 1.5, AMBER)
    if opened:
        open_hold(m, batches)
    else:
        for side in (-1, 1):
            m.part("#938670")
            m.box(8.05 * side - 7.8, -59.65, 12.8, 15.6, 1, 34.4, CREAM)
            m.detail()
            for z in (20, 36):
                m.box(15 * side - 1.5, -60.2, z, 3, 1, 2.1, ALLOY)
        for z in (23, 34):
            m.part("#6e7268")
            m.box(-10.5, -60.65, z, 21, 1, 1.8, ALLOY)
            for x in (-10, 0, 10):
                m.box(x-1.3, -61, z-.65, 2.6, 1, 3.1, ALLOY)
    m.part()
    m.box(-17.5, -61.5, 8, 35, 2.5, 4, IRON)
    m.box(-8, -63, 8.5, 16, 3, 1.4, ALLOY)
    for x in (-16, 16):
        m.box(x-1.35, -60.2, 13, 2.7, 1, 3.3, TAIL)


def fenders(m, side):
    outer = [(-10.7, 8), (-10.7, 14.5), (-6.5, 20), (6.5, 20), (10.7, 14.5), (10.7, 8)]
    inner = [(-8.5, 8), (-8.5, 13), (-5, 16.7), (5, 16.7), (8.5, 13), (8.5, 8)]
    for axle in WHEELS[1]:
        m.part("#415f56")
        for i in range(5):
            section = [outer[i], outer[i+1], inner[i+1], inner[i]]
            m.solid([(16*side, axle+y, z) for y, z in section],
                    [(20.4*side, axle+y, z) for y, z in section], TEAL)
    m.part()


def cab(m):
    m.part("#3e5b53")
    panel(m, (16, 24.5, 58.5, 9.5, 2), (16.8, 24.5, 58.5, 22, 2), TEAL)
    panel(m, (16.8, 24.6, 45.5, 22, 1.4), (16.8, 24.6, 40.5, 37, 1.4), TEAL)
    panel(m, (17, 24.7, 40.9, 37, 1.5), (15.8, 25, 40.2, 39.3, 1.5), TEAL)
    m.part("#47675c")
    panel(m, (12, 45.2, 57.5, 22, 1.6), (10.8, 45, 56.3, 24, 2), TEAL)
    m.detail()
    for side in (-1, 1):
        def wind(x, z, d=0):
            return side*x, 45.5-(z-22)/3+.25+d, z
        m.face([wind(x,z) for x,z in [(.85,24), (14.5,24), (14.1,35.5), (.85,35.5)]], GLASS)
        m.face([wind(x,z,.15) for x,z in [(5,25.5),(7,25.5),(11.2,33.8),(9.2,33.8)]], "#b4c6c4")
        m.face([(side*17,y,z) for y,z in [(27,24), (42.3,24), (38.6,35.4), (27,35.4)]], GLASS)
        m.box(side*16.9-.5, 27, 20.7, 1, 3.6, 1.2, ALLOY)
        m.box(side*17.1-1.65, 23.8, 7.8, 3.3, 9, 2.1, ALLOY)
        m.box(side*18-.95, 39, 25.6, 2.6, 1.2, 1.2, IRON)
        m.part("#646c63")
        m.box(side*20.1-1.15, 38.6, 25, 2.3, 2.1, 5.2, ALLOY)
        m.part()
        m.box(side*12.4-2.35, 58.4, 16.1, 4.7, .7, 3.3, BULB)
        m.box(side*12.4-1.6, 58.4, 13.7, 3.2, .7, 1.2, AMBER)
    m.part("#57615b")
    m.box(-7.8, 58.4, 12.7, 15.6, .9, 8.2, IRON)
    m.detail()
    for z in (14.1, 16.6, 19.1):
        m.box(-7, 59.35, z, 14, .4, .9, ALLOY)
    m.part("#44494a")
    m.box(-16.8, 58.3, 8.6, 33.6, 2.8, 3.7, IRON)
    m.part()


def truck(opened=False, batches=0):
    m = Model()
    tires(m, *WHEELS)
    m.box(-13.5, -59, 7.5, 27, 117, 6, IRON)
    cargo_box(m, opened, batches)
    cab(m)
    for side in (-1, 1):
        fenders(m, side)
    return m


if __name__ == "__main__":
    inks = {"#334941": TEAL, "#706957": CREAM, "#393e3d": IRON, "#886a43": BRASS}
    road_vehicle(HERE, "CashTruckBody", truck(), WHEELS, half_width=19, rear=-63, front=61,
                 lamp=(12.4, 59, 17.8), door_y=33, speed=184, acceleration=225,
                 brake=485, turn=98, height=55, density=2, frame_size=(136,160),
                 authored_contacts=True, compact_rolling=True, driver_scene="CashCabin.tscn",
                 inks=inks)
    empty = truck(True)
    rolling, _, _, _, _ = rolling_sheets(empty, (136, 160), WHEELS, inks, 2)
    with TemporaryDirectory(dir=HERE.parent) as temp:
        output = Path(temp)
        pack(output, rolling)
        for asset in ("body", "wheel_map", "wheel_tiles"):
            suffix = "" if asset == "body" else "_" + asset
            (output/(asset + ".png")).replace(HERE/("rear_empty" + suffix + ".png"))

    # Only cash pixels change with each pickup. Bake their occlusion against the open truck.
    cell = (80, 56)
    sheet = Image.new("RGBA", (cell[0]*5, cell[1]*8))
    for heading in range(8):
        angle = (heading-2)*pi/4
        base, _, _ = render_at_density(empty, angle, (272,320), inks, 2)
        dx, dy = project((0, -55, 20), heading, 2)
        left, top = 136+dx-cell[0]//2, 160+dy-cell[1]//2
        bounds = (left, top, left+cell[0], top+cell[1])
        for batches in range(1, 6):
            body, _, _ = render_at_density(truck(True, batches), angle, base.size, inks, 2)
            diff = ImageChops.difference(body.convert("RGB"), base.convert("RGB"))
            changed = diff.getbbox()
            if changed:
                x, y, r, b = changed
                assert left <= x and top <= y and r <= bounds[2] and b <= bounds[3], (heading, changed)
                red, green, blue = diff.split()
                mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(lambda v: 255 if v else 0)
                sheet.paste(body.crop(bounds), (cell[0]*(batches-1), cell[1]*heading), mask.crop(bounds))
    sheet.save(HERE/"cash_batches.png")
