"""Twin ceramic drippers and glass servers on a brass frame."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im = Image.new("RGBA",(43,28))
    d = ImageDraw.Draw(im)
    edge, bronze, brass = "#826e52", "#ae9162", "#dcc58d"
    d.rounded_rectangle((0,23,42,27),2,fill="#a57f5e",outline="#795e4e")
    d.line((2,24,40,24),fill="#c39b71")
    for x in (2,39):
        d.rectangle((x,8,x+2,24),fill=brass,outline=edge)
        d.point((x+1,9),fill="#f0d8a4")
    d.rectangle((3,9,39,11),fill=bronze,outline=edge)
    for x, level in ((6,19),(24,21)):
        d.polygon([(x,4),(x+13,4),(x+10,10),(x+8,12),(x+4,12),(x+2,8)],
                  fill="#92b1a2",outline="#607f72")
        d.line((x+2,6,x+5,10),fill="#c3ceae")
        d.line((x+9,6,x+7,10),fill="#779687")
        d.ellipse((x,0,x+13,6),fill="#dbd8b9",outline="#648276")
        d.ellipse((x+2,2,x+11,4),fill="#a69779")
        d.line((x+4,12,x+8,12),fill="#647c6f")
        # Thin glass edge, through which the worktop remains visible.
        metal="#899488"
        d.rounded_rectangle((x+10,16,x+14,21),2,outline=metal)
        d.polygon([(x+3,14),(x+9,14),(x+9,17),(x+12,21),(x+11,24),
                   (x+1,24),(x,22),(x+3,17)],fill=(184,193,173,104),outline=metal)
        d.polygon([(x+3,level),(x+9,level),(x+10,22),(x+9,23),(x+2,23),(x+2,21)],
                  fill="#a67750")
        d.line((x+3,level,x+8,level),fill="#c39361")
        d.line((x+2,14,x+9,14),fill="#daced3")
        d.point((x+3,18),fill="#f0e5c8")
    im.save(HERE / "pour_over_stand.png")


if __name__ == "__main__":
    draw()
