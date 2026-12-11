"""Native cutaway for the College Drive dining hall, with its recessed lobby."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, BRICK, RED = "#69564d", "#874f48", "#ad6255"
CREAM, IVORY = "#ead4b4", "#f5e1c1"
WALK = [(20,63),(378,63),(378,184),(264,184),(264,239),(134,239),(134,184),(20,184)]


def draw():
    image = Image.new("RGBA", (400,259))
    d = ImageDraw.Draw(image)
    d.rectangle((14,9,385,186), fill=BRICK, outline=INK)
    d.rectangle((19,14,380,63), fill=CREAM, outline=INK)
    for y in (24,37,49):
        d.line((20,y,379,y), fill="#d8bea1")
        for x in range(22+((y//12)%2)*11,378,24):
            d.line((x,y+1,x,min(52,y+11)),fill="#dcc4a6")
    d.rectangle((16,9,383,15), fill=RED, outline=INK)
    d.line((18,10,381,10), fill="#cf9177")
    d.rectangle((20,48,379,62), fill=BRICK, outline="#845349")
    for y in (52,59):
        d.line((20,y,379,y),fill="#ad7260")
        for x in range(22+(y%3)*5,378,18):
            d.line((x,y+1,x,min(y+6,61)), fill="#a86b59")
    # Clip the tile courses to the actual T footprint, including both inside corners.
    tiles = Image.new("RGBA", image.size)
    t = ImageDraw.Draw(tiles)
    for row,y in enumerate(range(63,244,13)):
        for col,x in enumerate(range(14,386,19)):
            t.rectangle((x,y,x+18,y+12),fill=("#decaab","#e0cdae","#ddc9aa")[(row+col)%3])
            t.line((x,y,x+18,y),fill="#cfb99b")
            t.line((x,y+1,x,y+12),fill="#d4bfa1")
    mask = Image.new("1", image.size)
    ImageDraw.Draw(mask).polygon(WALK,fill=1)
    image.paste(tiles,(0,0),mask)
    for x in (14,380):
        d.rectangle((x,15,x+5,187),fill=BRICK,outline=INK)
        d.line((x+2,16,x+2,184),fill=CREAM)
    for x in (130,264):
        d.rectangle((x,180,x+5,240),fill=RED,outline=INK)
        d.line((x+2,183,x+2,238),fill=CREAM)
    for l,r,y in ((14,135,178),(264,385,178),(130,174,232),(225,269,232)):
        d.rectangle((l,y,r,y+9),fill=BRICK,outline=INK)
        d.rectangle((l+1,y,r-1,y+3),fill="#d8bb9a",outline="#a68870")
        d.line((l+2,y+1,r-2,y+1),fill=IVORY)
    for inset,color in ((0,"#b17c64"),(3,"#c18e71")):
        d.rectangle((148+inset,183+inset,251-inset,224-inset),outline=color)
    d.rectangle((175,233,224,240),fill="#a59883",outline=INK)
    d.line((176,235,223,235),fill=IVORY)
    image.save(HERE/"room.png")


if __name__ == "__main__":
    draw()
