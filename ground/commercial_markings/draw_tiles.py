"""Three left / repeat / right runs on a 32-pixel grid, plus a bicycle glyph tile."""
from pathlib import Path
from PIL import Image, ImageDraw

TILE = 32
IVORY = "#f2e8ce"
atlas = Image.new("RGBA",(4*TILE,3*TILE))

def bike_end(tile, column):
    d = ImageDraw.Draw(tile)
    left, right = (2 if column==0 else 0), (29 if column==2 else 31)
    d.rectangle((left,6,right,7),fill="#75a7a3")
    d.rectangle((left,25,right,26),fill=IVORY)
    if column in (0,2):
        x = left if column==0 else right-1
        d.rectangle((x,6,x+1,26),fill=IVORY)
    if column==3:
        for x in [8,23]:
            d.ellipse((x-5,15,x+5,21),outline="#61898a",width=2)
        d.line([(8,18),(12,12),(15,18),(8,18)],fill="#61898a",width=2)
        d.line([(15,18),(20,12),(23,18)],fill="#61898a",width=2)
        d.line((12,12,20,12),fill="#61898a")
        d.line((10,11,14,11),fill="#61898a")
        d.line([(20,12),(19,10),(22,10)],fill="#61898a")

def loading(tile, column):
    d = ImageDraw.Draw(tile)
    left, right = (2 if column==0 else 0), (29 if column==2 else 31)
    yellow = "#ba914f"
    for y in range(6,26):
        for x in range(left,right+1):
            if y in (6,7,24,25) or (x+y)%16<3:
                d.point((x,y),fill=yellow)
    if column in (0,2):
        x = left if column==0 else right-1
        d.rectangle((x,6,x+1,25),fill=yellow)

def entrance(tile, column):
    d = ImageDraw.Draw(tile)
    d.rectangle((0,6,31,25),fill="#b07e68")
    for top,shift in [(8,0),(20,8)]:
        for x in range(-16+shift,32,16):
            d.rectangle((x,top,x+14,top+3),fill=IVORY if (x-shift)%32==0 else "#a8b8ab")
    d.rectangle((0,12,31,19),fill="#65868a")
    heights=[16,16,15,14,14,15,16,17,17,17,16,15,15,16,16,16]
    for x in range(32):
        y=heights[x%16]
        d.line((x,y,x,y+1),fill=IVORY)
    if column in (0,2):
        x=0 if column==0 else 30
        d.rectangle((x,6,x+1,25),fill="#b07e68")

for row,paint in enumerate([bike_end,loading,entrance]):
    for column in range(4 if row==0 else 3):
        tile = Image.new("RGBA",(TILE,TILE))
        paint(tile,column)
        atlas.paste(tile,(column*TILE,row*TILE))
atlas.save(Path(__file__).with_name("commercial_markings.png"))
