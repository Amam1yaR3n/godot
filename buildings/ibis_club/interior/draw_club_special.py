"""Gold-rimmed mulberry coupe with a lime wedge."""
from pathlib import Path
from PIL import Image, ImageDraw

im = Image.new("RGBA", (20, 20))
draw = ImageDraw.Draw(im)
draw.ellipse((4, 16, 14, 19), fill="#b98b55", outline="#715b4b")
draw.line((6, 17, 11, 17), fill="#dbb276")
draw.rectangle((8, 10, 10, 17), fill="#8d6b4d")
draw.line((9, 12, 9, 16), fill="#d0a369")
draw.polygon([(0, 5), (2, 3), (15, 3), (17, 5), (16, 8), (12, 11),
              (10, 12), (7, 12), (3, 10), (1, 8)], fill="#6b3d58", outline="#573c45")
draw.line((2, 7, 4, 9, 7, 10), fill="#a36478")
draw.line((6, 11, 10, 11, 14, 9), fill="#c49a68")
draw.ellipse((0, 2, 17, 7), fill="#804561", outline="#b99666")
draw.line((3, 4, 6, 3, 9, 3), fill="#b6718d")
draw.polygon([(12, 3), (13, 1), (15, 0), (17, 0), (19, 2),
              (19, 5), (18, 6)], fill="#aab461", outline="#697b45")
draw.line((13, 3, 18, 5), fill="#e1d799")
draw.line((16, 1, 16, 3), fill="#c9cc80")
im.save(Path(__file__).with_name("club_special.png"))
