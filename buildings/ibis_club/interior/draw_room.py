"""Ibis Club's velvet stage, brass ibis emblem and inlaid dance floor."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    shade,gold="#755653","#cfab7c"
    d.rectangle((12,12,387,243),fill="#946f73",outline="#725e62")
    for y in range(83,231,13):
        for x in range(14+(y%2)*8,385,16):
            d.line([(x,y),(x+6,y+5),(x+8,y+9)],fill="#987579")
            d.line([(x+8,y+9),(x+10,y+5),(x+16,y)],fill="#987579")
    d.rectangle((15,17,384,78),fill="#6f827c",outline="#526860")
    for x in range(17,384,12):
        d.line((x,19,x,73),fill="#788982")
    d.rectangle((14,70,386,82),fill="#826769",outline=shade)
    d.line((15,72,385,72),fill=gold)
    # A muted fanburst, permanently set into the floor between the tables.
    d.rounded_rectangle((104,132,266,211),5,fill="#64847c",outline=gold,width=2)
    d.rounded_rectangle((108,136,262,207),2,fill="#718780",outline="#a9957d")
    center=(185,171)
    for pt in ((109,150),(121,136),(152,136),(185,136),(218,136),(249,136),
               (262,150),(262,192),(245,207),(214,207),(156,207),(125,207),(109,192)):
        d.line((center,pt),fill="#a79b83")
    d.polygon([(158,171),(185,157),(212,171),(185,185)],fill="#b0857b",outline=gold)
    d.rectangle((12,12,387,18),fill="#a48977",outline=shade)
    d.line((14,14,385,14),fill="#d6b994")
    for x in (12,383):
        d.rectangle((x,17,x+4,243),fill="#aa8e75",outline=shade)
    for l,r in ((13,172),(229,386)):
        d.rectangle((l,231,r,243),fill="#6e8479",outline="#5b716a")
        d.line((l+1,232,r-1,232),fill=gold)
    d.rectangle((173,236,228,243),fill="#af9680",outline=shade)
    d.line((174,238,227,238),fill="#dcc5a1")
    im.paste((0,0,0,0),(388,0,400,259))
    im.save(HERE/"room.png")


if __name__=="__main__":
    draw()
