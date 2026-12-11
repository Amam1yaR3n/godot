"""Red Roost cutaway, in the native coordinates used by the walkable room."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, BRICK, RED = "#67544d", "#8b4946", "#b25951"
CREAM, LIGHT = "#ead4b4", "#f8e6c7"


def shell():
    image = Image.new("RGBA", (400, 259))
    d = ImageDraw.Draw(image)
    # Glazed tiles, terracotta skirting, and the service pass in the north wall.
    d.rectangle((18,12,381,238), "#d6c2a3", outline=EDGE)
    d.rectangle((22,17,377,60), CREAM)
    for x in range(22,378,20):
        d.line((x,17,x,49), "#d7bfa0")
    for y in (30,43):
        d.line((23,y,377,y), "#d9c2a5")
    d.rectangle((19,12,380,17), RED, outline=BRICK)
    d.line((20,13,379,13), "#d18b76")
    d.line((23,22,377,22), "#c5826e", width=2)
    d.rectangle((22,49,377,64), BRICK)
    for y in (50,56,62):
        d.line((23,y,377,y), "#ad7161")
        for x in range(25+(y%4)*3,377,18):
            d.line((x,y+1,x,min(y+5,63)), "#a6695a")
    d.line((23,48,377,48), LIGHT)
    # Low-contrast staggered tile joins; a double band frames the dining area.
    for row,y in enumerate(range(65,232,13)):
        for col,x in enumerate(range(22-(row%2)*12,379,24)):
            left,right=max(22,x),min(377,x+23)
            if left<=right:
                d.rectangle((left,y,right,min(y+12,231)), ("#dcc9ad","#dfccb0","#decaad")[(col+row)%3])
                d.line((left,y,right,y), "#cfbca0")
                d.line((left,y,left,min(y+12,231)), "#d1bea2")
    d.line([(263,65),(263,223),(377,223)], "#c79981", width=2)
    d.line([(267,65),(267,219),(377,219)], "#cead92")
    for x in (18,376):
        d.rectangle((x,17,x+5,237), BRICK, outline=EDGE)
        d.line((x+2,18,x+2,235), CREAM, width=2)
    # Open threshold below the bucket tower, cut-down street glazing on the right.
    for a,b in ((18,48),(96,381)):
        d.rectangle((a,229,b,238), BRICK, outline=EDGE)
        d.line((a+1,231,b-1,231), "#cf8b74")
        d.rectangle((a,225,b,230), CREAM, outline="#9f8974")
    for a,b in ((106,187),(190,271),(274,369)):
        d.rectangle((a,218,b,226), "#a9b9ad", outline="#737c74")
        d.line((a+2,219,b-2,219), "#d4d7bf")
        d.line((a+4,224,a+10,220), "#c7d3c2")
    d.rectangle((49,230,95,239), "#ada798", outline="#8c8276")
    d.line((50,232,94,232), LIGHT)
    d.rounded_rectangle((47,208,97,223),2,fill="#a66557",outline="#8e5c50")
    for y in (211,220):
        d.line((51,y,93,y), "#bb826c")
    image.save(HERE / "room.png")


if __name__ == "__main__":
    shell()
