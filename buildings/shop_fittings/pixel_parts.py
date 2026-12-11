"""Shared native-pixel palette and shelf/fixture registration."""

from dataclasses import dataclass, field
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "art_tools"))
from commercial_pixel import INK, TRIM, CREAM, LIGHT, SAND, GLASS, FRAME, GLINT, CORAL, JADE, GOLD

PAPER = "#f7ead1"
WOOD = "#c39975"
OAK = "#dfb991"
BROWN = "#886b56"
TEAL = "#74958a"
RED = "#a56453"
COAL = "#445553"
MOSS = "#92a478"
LEAF = "#607f67"
BLUE = "#7696a7"
PLUM = "#947981"
CLEAR = (0, 0, 0, 0)


def canvas(w, h):
    image = Image.new("RGBA", (w, h))
    return image, ImageDraw.Draw(image)


def board(d, bounds, top=LIGHT, face=CREAM, rim=TRIM, depth=3):
    x, y, r, b = bounds
    d.rectangle(bounds, face, outline=rim)
    d.rectangle((x + 1, y + 1, r - 1, y + depth), top)
    d.line((x + 1, y + depth + 1, r - 1, y + depth + 1), fill=rim)


def stock_tag(d, x, y):
    d.rectangle((x, y, x + 7, y + 2), CORAL, outline=RED)
    d.line((x + 2, y + 1, x + 5, y + 1), LIGHT)


@dataclass
class Piece:
    name: str
    image: Image.Image
    foot: tuple = ()
    sockets: dict = field(default_factory=dict)
    front: Image.Image = None
    pixels_per_unit: float = 1.0
    # Named atlas pieces with top-left positions in this sprite's local canvas.
    stock: tuple = ()


def native_frame(path, frames=1):
    src = Image.open(ROOT / path).convert("RGBA")
    return src.crop((0, 0, src.width // frames, src.height)).copy()
