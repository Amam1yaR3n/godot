from pathlib import Path

from PIL import Image, ImageDraw


def meter():
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 11, 25, 20), 2, fill="#53635d")
    d.rounded_rectangle((7, 12, 24, 19), 2, fill="#959e8e")
    d.rounded_rectangle((8, 13, 23, 18), 1, fill="#697e75")
    d.rectangle((12, 13, 18, 17), fill="#53665e")
    d.rectangle((13, 14, 17, 16), fill="#869789")
    d.line((21, 14, 21, 16), fill="#495a54")
    d.point((9, 14), fill="#b9b59b")
    im.save(Path(__file__).with_name("lid.png"))


def irrigation():
    im = Image.new("RGBA", (32,32))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8,10,23,21),2,fill="#526753")
    d.rounded_rectangle((9,11,22,20),2,fill="#91a484")
    d.rounded_rectangle((10,12,21,19),1,fill="#71886c")
    d.line((12,14,12,17), fill="#60785e")
    d.line((14,14,14,17), fill="#60785e")
    d.ellipse((16,14,19,17), fill="#536954")
    d.line((17,15,18,15),fill="#a8b195")
    im.save(Path(__file__).with_name("irrigation.png"))


if __name__ == "__main__":
    meter()
    irrigation()
