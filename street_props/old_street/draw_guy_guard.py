"""Ground anchor and diagonal stay for the existing wooden utility pole."""

from pathlib import Path
from PIL import Image, ImageDraw

im = Image.new("RGBA", (45, 72))
d = ImageDraw.Draw(im)
d.polygon([(34, 67), (36, 64), (41, 64), (44, 67), (44, 69), (34, 69)], fill="#60675e")
d.line((36, 66, 42, 66), fill="#c4bba3")
d.line((35, 68, 43, 68), fill="#a39e8b")
d.line([(1, 2), (39, 64)], fill="#57625e", width=2)
d.line([(23, 38), (35, 58)], fill="#786d4e", width=4)
d.line([(23, 37), (35, 57)], fill="#d6ad59", width=2)
d.line([(24, 39), (26, 42)], fill="#e6c681")
d.rectangle((0, 1, 3, 4), fill="#666f65")
d.line((0, 1, 2, 1), fill="#a4ab95")
d.ellipse((37, 61, 41, 65), fill="#545e59")
d.point((39, 63), fill="#b1b6a5")
im.save(Path(__file__).with_name("guy_guard.png"))
