"""Layered agave spears with a lit ridge and dark terminal spines."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

plant = Scenery((39, 28))
d = plant.pen
rim, dark, sage, light = "#475e58","#638578","#86a38d","#b1bf9a"
def blade(tip, left, foot, right, ridge):
    d.polygon([tip,left,foot,right], fill=dark, outline="#647e70")
    d.polygon([tip,left,foot,ridge], fill=sage)
    d.line([tip,ridge], fill=light)
    d.point(tip,fill="#5f5450")

blade((8,4),(7,11),(15,19),(12,9),(10,10))
blade((23,4),(16,10),(17,19),(22,12),(20,10))
blade((15,1),(12,9),(15,19),(18,8),(14,8))
blade((2,8),(5,15),(13,20),(10,12),(6,12))
blade((28,8),(21,11),(17,20),(25,16),(23,12))
blade((15,8),(12,14),(15,21),(18,15),(15,13))
blade((1,16),(6,20),(14,22),(9,17),(6,17))
blade((29,16),(22,16),(16,22),(23,21),(24,17))
blade((8,22),(12,22),(16,20),(13,18),(11,20))
blade((22,22),(18,18),(15,20),(18,22),(18,20))
plant.ground_shadow([(4,20),(13,18),(24,17),(34,20),(32,23),(23,25),(10,24)],
                    (9,19,22,23))
plant.save(__file__, rim)
