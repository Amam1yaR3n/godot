"""Check the shipped corner sprites against an unbroken rounded hedge of the same shape."""
from math import hypot, sqrt
from pathlib import Path
import unittest

from PIL import Image, ImageChops

from draw_hedge import PORTS


class RoundedCornerTest(unittest.TestCase):
    def test_joined_silhouettes(self):
        atlas = Image.open(Path(__file__).with_name("rounded.png")).getchannel("A")
        center = (64, 60)
        for row, height in enumerate((15, 8)):
            for corner in ("NE", "ES", "SW", "WN"):
                with self.subTest(corner=corner, height=height):
                    dx = 32 if "E" in corner else -32
                    dy = 20 if "S" in corner else -20
                    joined = Image.new("L", (128, 100))
                    for x, y, ports in ((0, 0, corner), (dx, 0, "W" if dx>0 else "E"),
                                        (0, dy, "N" if dy>0 else "S")):
                        col = PORTS.index(ports)
                        tile = atlas.crop((col*32, row*36, col*32+32, row*36+36))
                        origin = (center[0]+x-16, center[1]+y-10-height)
                        joined.paste(255, origin, tile)
                    # Project both arms as one continuous crown, without tile clipping.
                    expected = Image.new("L", joined.size)
                    for x in range(min(0,dx)-8, max(0,dx)+9):
                        for y in range(min(0,dy)-5, max(0,dy)+6):
                            dist_x = max(min(0,dx)-x, 0, x-max(0,dx))
                            dist_y = max(min(0,dy)-y, 0, y-max(0,dy))
                            radius = min(hypot(dist_x/8, y/5), hypot(x/8, dist_y/5))
                            if radius <= 1:
                                top = round(3 + (height-3)*sqrt(1-radius**2))
                                for z in range(top+1):
                                    expected.putpixel((center[0]+x, center[1]+y-z), 255)
                    self.assertIsNone(ImageChops.difference(joined, expected).getbbox())


if __name__ == "__main__":
    unittest.main()
