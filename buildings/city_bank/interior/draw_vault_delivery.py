"""Native cash bricks and pallet loads for the City Bank strongroom."""
from pathlib import Path

from PIL import Image, ImageDraw
from draw_doors import vault

HERE = Path(__file__).resolve().parent
FRAME = (58, 48)
# Rear left, rear right, front left, front right.
LOADS = [(0,0,0,0), (1,0,1,0), (1,1,1,1), (2,2,1,1), (3,2,2,1), (3,3,3,2)]


def cash_brick(d, x, bottom, width=21, height=6, depth=7):
    """A printed note face, exposed page edges, and one continuous paper band."""
    lip = bottom - height
    top = lip - depth
    right = x + width - 1
    d.polygon([(x+1,top),(right+1,top),(right+2,top+1),(right+2,bottom-2),
               (right,bottom),(x,bottom),(x,lip)], fill="#59624d", outline="#424e40")
    d.polygon([(x+1,lip),(right-1,lip),(right-1,bottom-1),(x+1,bottom-1)],
              fill="#cec9ab")
    d.line((x+2,bottom-2,x+width//2,bottom-2), fill="#acac92")
    d.line((right-width//4,lip+2,right-2,lip+2), fill="#e2d9b8")
    # The rectangular printed border and oval vignette survive at the game zoom.
    d.polygon([(x+2,top+1),(right,top+1),(right-1,lip),(x+1,lip)], fill="#ced3a4")
    d.rectangle((x+3,top+2,right-2,lip-2), fill="#4b7053")
    d.rectangle((x+5,top+3,right-4,lip-3), fill="#9fb386")
    medallion = x + width*2//5
    d.ellipse((medallion-3,top+1,medallion+2,lip-1), fill="#496f51")
    d.line((medallion,top+3,medallion-1,lip-3), fill="#c9cca0")
    d.line((medallion-2,lip-2,medallion+1,lip-2), fill="#92a77d")
    for corner in (x+4, right-5):
        d.line((corner,top+2,corner+1,top+2), fill="#d7dbb2")
        d.point((corner,lip-2), fill="#c1c99c")
    d.line((x+1,lip+1,right-1,lip+1), fill="#e1dbc0")
    band = x + width*2//3 - 1
    d.rectangle((band,top+1,band+3,bottom-1), fill="#a98254")
    d.rectangle((band+1,top+1,band+3,lip), fill="#d9b473")
    d.line((band+1,top+1,band+3,top+1), fill="#e9ce92")
    d.line((band+1,top+3,band+3,top+3), fill="#a15c46")
    d.rectangle((band+1,lip+1,band+3,bottom-2), fill="#bc965e")
    d.line((band+1,lip+2,band+3,lip+2), fill="#9a5743")


def pallet(d):
    d.ellipse((4,39,56,46), fill=(62,55,44,60))
    for x in (5,25,46):
        d.rectangle((x,40,x+6,44), fill="#745443", outline="#483e35")
    d.polygon([(4,24),(52,24),(54,26),(54,40),(52,42),(4,42),(2,40),(2,26)],
              fill="#916f50", outline="#483f36")
    for y in (26,31,36):
        d.line((4,y,52,y), fill="#b48d64")
        d.line((4,y+2,52,y+2), fill="#6d5543")
    d.rectangle((3,39,53,41), fill="#79563f")
    d.line((4,39,52,39), fill="#c29c6c")


def cash():
    atlas = Image.new("RGBA", (FRAME[0]*len(LOADS), FRAME[1]))
    for level, columns in enumerate(LOADS):
        pile = Image.new("RGBA", FRAME)
        pen = ImageDraw.Draw(pile)
        pallet(pen)
        for (x, foot), count in zip(((5,32),(29,32),(4,39),(28,39)), columns):
            for layer in range(count):
                # A slight change of register reveals the seam between lifts.
                cash_brick(pen, x + layer%2, foot - layer*6)
        atlas.paste(pile, (FRAME[0]*level,0))
    atlas.save(HERE/"vault_cash.png")
    bundle = Image.new("RGBA", (18,13))
    cash_brick(ImageDraw.Draw(bundle), 0, 12, width=16, height=5, depth=7)
    bundle.save(HERE/"vault_cash_bundle.png")


if __name__ == "__main__":
    vault()
    cash()
