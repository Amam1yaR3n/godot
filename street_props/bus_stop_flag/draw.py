"""Enamel transit flag with a front-view bus pictogram on a cast metal pole."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

sign = Scenery((34, 55))
d = sign.pen
iron, metal, edge = "#465b59","#64817c","#a1ada0"
enamel, cream = "#646e67","#efe2c6"
d.rectangle((3,47,9,49),fill=metal,outline=iron)
d.rectangle((5,3,7,47),fill=iron)
d.line((6,4,6,46),fill="#82958a")
d.rectangle((4,2,8,5),fill=metal,outline=iron)
d.point((5,3),fill=edge)
d.rectangle((7,10,12,16),fill=metal,outline=iron)
d.rounded_rectangle((9,7,25,26),radius=2,fill=cream,outline=enamel)
d.rectangle((10,9,24,11),fill="#608394")
d.line((11,8,23,8),fill="#91a6a7")
d.rounded_rectangle((13,13,21,21),radius=1,fill=iron)
d.rectangle((14,15,20,17),fill=cream)
d.point((15,19),fill=cream)
d.point((19,19),fill=cream)
d.point((14,22),fill=iron)
d.point((20,22),fill=iron)
d.line((13,24,21,24),fill="#c68960")
# Two faded strips from a retired timetable sleeve below the current sign.
d.line((5,29,7,29),fill="#b9b59b")
d.line((5,35,6,35),fill="#a5a28b")
d.point((7,34),fill="#c8b997")
sign.ground_shadow([(3,48),(8,46),(24,46),(30,47),(29,50),(21,50),(9,49)],
                   (3,47,10,50))
sign.save(__file__, iron, {enamel:[cream,"#608394","#91a6a7"]})
