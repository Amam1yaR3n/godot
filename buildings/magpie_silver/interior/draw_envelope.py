"""Clipped kraft-paper repair ticket at native wall scale."""
from pathlib import Path
from PIL import Image, ImageDraw


def draw():
    im = Image.new("RGBA", (11, 17))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 4, 9, 16), 1, fill="#c9aa80", outline="#886f54")
    d.polygon([(0,4),(10,4),(9,7),(2,7)], fill="#dfbd91", outline="#947659")
    d.rectangle((3,9,8,13), fill="#e8d4b2")
    d.line((4,10,7,10), fill="#858378")
    d.point((5,12), fill="#858378")
    d.ellipse((4,0,6,3), outline="#94794f")
    d.rectangle((3,3,7,5), fill="#bd9e69", outline="#89714c")
    im.save(Path(__file__).with_name("repair_envelope.png"))


if __name__ == "__main__":
    draw()
