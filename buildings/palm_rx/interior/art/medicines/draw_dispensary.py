"""Print variants on the established Palm RX amber vial and banded carton stock."""
import importlib.util
from pathlib import Path
import sys
from PIL import ImageDraw

BASE = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("dispensary", BASE / "dispensary/draw.py")
dispensary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dispensary)

# Color and three-row printed mark are visible without reading the shelf card.
PACKAGES = {
    "pocket_stamina": ("carton","#629579", ("010","101","000")),
    "pocket_focus": ("carton","#927b9c", ("010","101","010")),
    "focus_tonic": ("vial","#775a88", ("010","101","010")),
    "distance": ("vial","#796b3c", ("010","001","111")),
    "steady": ("carton","#747d9d", ("101","010","101")),
    "interval": ("carton","#be8569", ("101","010","101")),
    "dual_tonic": ("vial","#506e69", ("101","010","101")),
}


def draw(name):
    package, ink, mark = PACKAGES[name]
    if package == "carton":
        im = dispensary.carton(ink)
        p = ImageDraw.Draw(im)
        p.rectangle((1,3,4,6),fill=dispensary.IVORY)
        start = (1,3)
    else:
        im = dispensary.vial()
        p = ImageDraw.Draw(im)
        p.rectangle((1,6,7,9),fill="#efdbb9")
        p.line((1,9,7,9),fill=ink)
        p.point((3,1),fill=ink)
        start = (3,6)
    for y,row in enumerate(mark,start[1]):
        for x,bit in enumerate(row,start[0]):
            if bit=="1":
                p.point((x,y),fill=ink)
    im.save(BASE / "medicines" / (name + ".png"))


if __name__ == "__main__":
    draw(sys.argv[1])
