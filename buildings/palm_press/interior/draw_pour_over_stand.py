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
    im.save(HERE / "pour_over_stand.png")

    cone = Image.new("RGBA", (15, 14))
    d = ImageDraw.Draw(cone)
    d.polygon([(0,3),(14,3),(13,6),(10,10),(9,12),(5,12),(3,9)],
              "#9bb4a4", "#617f73")
    d.line((2,5,5,10), "#d1d7b7")
    d.line((10,6,8,10), "#7e9b88")
    d.ellipse((0,0,14,6), "#e1dec5", "#617f73")
    d.ellipse((2,1,12,4), "#c3b598", "#9c917c")
    d.line((4,3,6,2), "#e8dec3")
    d.rectangle((5,11,9,13), "#708e7c")
    cone.save(HERE / "ceramic_dripper.png")

    for name, level in (("full",5), ("low",8)):
        jug = Image.new("RGBA", (17, 12))
        d = ImageDraw.Draw(jug)
        metal = "#7b887f"
        d.rounded_rectangle((10,2,16,8),2,outline=metal)
        d.line((14,3,15,5), "#c6cebd")
        d.polygon([(0,0),(10,0),(10,3),(13,8),(12,10),(10,11),
                   (2,11),(0,9),(2,4),(2,2)], fill=(183,199,186,108),outline=metal)
        d.polygon([(3,level),(10,level),(11,8),(10,10),(3,10),(2,9)],
                  "#986849")
        d.line((3,level,10,level), "#c3986e")
        d.line((1,0,10,0), "#e0deca")
        d.line((3,2,3,4), "#e6e6d7")
        d.point((2,8), "#cec6a6")
        jug.save(HERE / ("coffee_server_" + name + ".png"))


if __name__ == "__main__":
    draw()
