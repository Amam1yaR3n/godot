"""Native lawn tiles. The two-row middle repeats one cell east and two south."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
CELL = 32
LAWN = "lawn"
VERGE = "coastal_streets"
DRY_GRASS, THATCH = "#b1c39a", "#bfbc97"
DIRT, DUST, SCUFF = "#c5ac8e", "#cbb596", "#b8a383"

# Horizontal offsets from a 1:2 diagonal. The two banks have separate
# silhouettes; the same offsets at 0 and 64 let the grass and dirt join.
BANKS = [
    # row, outside left, bare left, bare right, outside right
    (0,  -11, -8,  7, 10), (5,  -10, -6,  7, 10),
    (9,   -9, -6,  6,  9), (13,  -9, -5,  7, 11),
    (18, -11, -7,  5,  8), (22, -12, -7,  6,  8),
    (26, -10, -8,  7, 10), (31, -10, -6,  8, 12),
    (37,  -9, -7,  8, 11), (41,  -9, -5,  7, 10),
    (46, -10, -6,  6,  9), (50, -11, -8,  8, 11),
    (56, -10, -6,  8, 12), (61, -12, -8,  6, 10),
    (64, -11, -8,  7, 10),
]


def banks(row):
    for a,b in zip(BANKS,BANKS[1:]):
        if a[0] <= row <= b[0]:
            t = (row-a[0])/(b[0]-a[0])
            return [round(v+(w-v)*t) for v,w in zip(a[1:],b[1:])]
    raise ValueError(row)


def drift(row):
    # The slight bow around the planter repeats at the next pair of rows.
    bends = (0, -1, -2, -2, 0, 2, 3, 1, 0)
    section, step = divmod(row, 8)
    return round((bends[section]*(8-step) + bends[section+1]*step)/8)


def path_strip():
    # One map-pixel drawing, including both sidewalk approaches. Ink only
    # the worn surface; the underlying tile supplies undisturbed grass.
    strip = Image.new("RGBA",(160,192))
    pen = ImageDraw.Draw(strip)
    for y in range(-64,128):
        row = y % 64
        center = 64 + 4 + y//2 + drift(row)
        left,inner_left,inner_right,right = banks(row)
        # A slight fan where walkers step off either paved edge.
        flare = max(0, 4-abs(y+29)//4, 5-abs(y-83)//4)
        left -= flare
        inner_left -= flare
        inner_right += flare
        right += flare
        def span(x0,x1,color):
            pen.line((center+x0,y+64,center+x1,y+64),fill=color)
        span(left,right,DRY_GRASS)
        span(left+1+(row//7)%2,right-1-(row//5)%2,THATCH)
        span(inner_left,inner_right,DIRT)
    # Draw scuffs in small clusters. Unpainted notches reveal the lawn beneath.
    for repeat in (-1,0,1):
        for row,dx,width,color in [
            (7,2,3,DUST),(8,0,4,DUST),(17,-10,3,None),(18,-10,2,None),
            (23,5,3,THATCH),(24,5,2,DRY_GRASS),(32,-3,3,SCUFF),
            (33,-4,2,SCUFF),(40,9,3,None),(41,8,2,None),
            (45,-10,4,DRY_GRASS),(46,-11,6,THATCH),(47,-10,4,None),
            (48,-11,5,None),(49,-8,4,THATCH),(50,-8,2,DRY_GRASS),
            (54,1,4,DUST),(55,0,5,DUST),(56,0,2,DUST)
        ]:
            y=64*repeat+row
            x=64+4+y//2+drift(row)+dx
            pen.line((x,y+64,x+width-1,y+64), fill=color or (0,0,0,0))
    return strip


# The filled middle uses lawn tile (6,5). Only the mouths need the existing
# verge silhouettes. Coordinates are in cells relative to the middle's origin.
MOUTHS = {
    (-1,-2):(26,11), (0,-2):(27,11),
    (-1,-1):(5,12),
    (0,2):(5,0), (1,2):(5,0),
}


def build():
    strip = path_strip()
    sources = {name:Image.open(HERE.parent/(name+".png")).convert("RGBA")
               for name in (LAWN,VERGE)}
    atlas = Image.new("RGBA",(3*CELL,5*CELL))
    for gy in range(-2,3):
        for gx in range(-1,2):
            ax,ay=MOUTHS.get((gx,gy),(6,5))
            source=VERGE if (gx,gy) in MOUTHS else LAWN
            base=sources[source].crop((ax*CELL,ay*CELL,(ax+1)*CELL,(ay+1)*CELL))
            x,y=(gx+2)*CELL,(gy+2)*CELL
            wear=strip.crop((x,y,x+CELL,y+CELL))
            mask=ImageChops.multiply(base.getchannel("A"),wear.getchannel("A"))
            tile=Image.composite(wear,base,mask)
            # Skip unaltered cells, including transparent pavement outside the lawn.
            if not mask.getbbox():
                continue
            col=gx+1
            atlas.paste(tile,(col*CELL,(gy+2)*CELL))
    atlas.save(HERE/"worn_path.png")


if __name__ == "__main__":
    build()
