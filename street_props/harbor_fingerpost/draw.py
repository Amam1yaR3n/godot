"""Two painted timber arrows above a single square post."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from scenery_pixel import Scenery

sign = Scenery((46, 52))
d = sign.pen
wood, dark, light = "#a28667", "#655749", "#c4a889"
d.rectangle((16,3,21,45),fill=wood,outline=dark)
d.line((17,4,17,43),fill=light)
d.rectangle((18,2,20,3),fill=light)
d.line((20,5,20,43),fill="#86705b")
sea, sea_rim = "#668e93","#4b6568"
ochre, ochre_rim = "#c59a66","#806950"
d.polygon([(2,14),(7,8),(28,8),(28,19),(7,19)],fill=sea,outline=sea_rim)
d.line([(4,13),(8,9),(26,9)],fill="#9bb4ac")
d.polygon([(7,22),(29,22),(35,27),(30,32),(7,32)],fill=ochre,outline=ochre_rim)
d.line((8,23,28,23),fill="#e0be89")
cream = "#f3e4bd"
for x in (9,15):
    d.line([(x,15),(x+2,15),(x+4,13),(x+5,14),(x+6,15)], fill=cream)
d.polygon([(12,29),(14,28),(16,28),(17,29),(16,30),(12,30)],fill=cream)
d.line((16,27,19,27),fill=cream)
d.line((20,25,22,25),fill=cream)
for x,y in [(25,11),(25,17),(9,25),(9,30)]:
    d.point((x,y),fill=dark)
sign.ground_shadow([(16,44),(19,42),(31,43),(39,45),(38,47),(25,47),(16,46)],
                   (15,43,22,46))
sign.save(__file__,dark,{sea_rim:[sea,"#9bb4ac"],ochre_rim:[ochre,"#e0be89"]})
