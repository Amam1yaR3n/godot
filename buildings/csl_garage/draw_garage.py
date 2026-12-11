"""岬角路 CSL 私人车库。原生像素图层及按同一尺寸生成的门、车位与碰撞。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "single_garage"))
from garage_art import Garage

garage = Garage(here, "CslGarage", 148, 120, 96, 52)
garage.shell("#b6b1a1", "#969789", "#b9b6a4", "#857f70", "#d0c3a8", "#635e53")
garage.roller("#52696b", "#394d50", "#748687", 6)
# The fittings are independent objects with their own ground contacts.
for name, x, y in [("RepairWorkbench", -40, -103), ("UprightSpareTire", 48, -100)]:
    garage.props.append((name, f"res://street_props/yard_life/{name}.tscn", x, y))

front = garage.front
for left, right in [(-74, -48), (48, 74)]:
    front.rect(left, -69, right, 0, "#d8c9af", "#776e5e")
    front.rect(left + 1, -66, left + 3, -14, "#e8dac0")
    front.rect(right - 3, -64, right - 1, -12, "#b8aa93")
    front.rect(left, -13, right, -1, "#b0a592", "#807867")
    front.line([(left+1,-12),(right-1,-12)], "#dfd1b7")
    x = (left + right) // 2
    front.rect(x-2,-49,x+2,-42,"#927552","#60533e")
    front.poly([(x-6,-40),(x-3,-45),(x+2,-45),(x+6,-40)], "#b29766", "#685b44")
    front.poly([(x-4,-40),(x+4,-40),(x+3,-33),(x,-31),(x-3,-33)], "#867654", "#615543")
    garage.glass.rect(x-2,-38,x+2,-35, "#f2d39a")
    front.line([(x,-39),(x,-32)], "#8d794e")

roof = garage.roof
# Four folded planes and their hips meet the eaves on the same footprint as the walls.
edge = "#414f50"
roof.rect(-76,-195,76,-72,"#677674",edge)
roof.poly([(-76,-195),(76,-195),(42,-159),(-42,-159)],"#75837c",edge)
roof.poly([(-76,-195),(-42,-159),(-76,-73)],"#839088",edge)
roof.poly([(76,-195),(76,-73),(42,-159)],"#586966",edge)
roof.poly([(-42,-159),(42,-159),(76,-73),(-76,-73)],"#6d7c78",edge)
for x in range(-64,65,16):
    ridge = round(x * 0.57)
    roof.line([(ridge,-158),(x,-74)],"#53635f")
    roof.line([(ridge-1,-158),(x-1,-74)],"#87938a")
    roof.line([(ridge,-161),(x,-193)],"#626f69")
for y in (-180,-158,-131,-105):
    for sign in (-1,1):
        roof.line([(sign*74,y),(sign*67,y+2)],"#6f7d74")
roof.rect(-42,-162,42,-158,"#52615e",edge)
roof.line([(-40,-161),(40,-161)],"#96a096")
roof.rect(-75,-72,75,-52,"#d5c7ab","#716a5c")
roof.rect(-77,-75,77,-70,"#687875",edge)
roof.line([(-76,-74),(76,-74)],"#96a299")
roof.line([(-72,-53),(72,-53)],"#ac9f87")
# Enamel nameplate on two mounts, with individually drawn block letters.
roof.rect(-22,-68,14,-55,"#9a917c","#746e60")
roof.rect(-23,-69,13,-56,"#e9dbc0","#55605c")
for x in (-21,11):
    roof.rect(x,-63,x,-62,"#877d67")
glyphs = ["111/100/100/100/111", "111/100/111/001/111", "100/100/100/100/111"]
for i, glyph in enumerate(glyphs):
    for row, bits in enumerate(glyph.split("/")):
        for col, bit in enumerate(bits):
            if bit == "1":
                x, y = -16+i*8+col*2, -67+row*2
                roof.rect(x,y,x+1,y+1,"#394c50")
for i, color in enumerate(("#a45e50","#c29c61","#577888")):
    x = 21 + i*7
    roof.poly([(x+6,-68),(x+10,-68),(x+4,-55),(x,-55)],color)
garage.foot("CaseFoot", -13, -116, 27, -109)
garage.save(case_parent=".", case_position=(7, -109), case_frame=1)
