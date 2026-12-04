"""Upholster the existing two-seat bench in Red Roost's storefront colors."""
from pathlib import Path
import sys
from PIL import ImageColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shop_fittings"))
from counter import seat
from pixel_parts import TEAL, JADE, FRAME, GLINT

bench = seat(True).image
colors = {ImageColor.getcolor(before, "RGBA"): ImageColor.getcolor(after, "RGBA")
          for before, after in ((TEAL,"#b76a5d"),(JADE,"#c87d6a"),(FRAME,"#814d47"),
                                (GLINT,"#e0a18b"),("#66887b","#a75e53"))}
bench.putdata([colors.get(pixel, pixel) for pixel in bench.getdata()])
bench.save(HERE / "bench.png")
