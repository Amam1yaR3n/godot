"""Shell child on a 40px map-pixel grid. Foot line (20,36); rig artwork is 2:1.
References: art/front_concept.png, art/back_concept.png, art/side_concept.png.
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

COAT = ("#766049", "#ba8b55", "#dea95f", "#edc284")
CREAM = ("#86715a", "#d4bea1", "#f2e1bd")
FACE = ("#745647", "#d4a180", "#edbd98")
HAIR = ("#4b3b35", "#664c40", "#956e56")
EYE = "#433734"
SIZE = 40

# Each pair is the left and right edge of one horizontal band at game resolution.
COAT_FRONT = [(16,23),(15,24),(14,25),(13,26),(12,27),(12,27),(11,28),
              (11,28),(11,28),(11,28),(11,28),(12,27),(12,27),(13,26),(14,25),(15,24)]
COAT_SIDE = [(17,21),(16,22),(16,23),(15,24),(15,24),(14,24),(14,25),
             (14,25),(14,25),(14,25),(14,25),(15,25),(15,24),(15,24),(16,23),(17,22)]
HEAD_FRONT = [(17,21),(15,23),(14,24),(13,25),(13,26),(13,26),(13,26),
              (13,26),(13,26),(14,25),(14,25),(15,24),(16,23),(18,21)]
HEAD_SIDE = [(17,21),(15,23),(14,24),(13,24),(13,25),(13,25),(13,25),
             (13,25),(14,26),(14,26),(15,25),(16,25),(17,24),(18,22)]


def bands(draw, spans, top, ink, base, offset=0):
    for row,(a,b) in enumerate(spans):
        y = top + row
        draw.line((a+offset,y,b+offset,y),fill=ink)
        if 0 < row < len(spans)-1:
            left = max(a+1,spans[row-1][0],spans[row+1][0])
            right = min(b-1,spans[row-1][1],spans[row+1][1])
            if left <= right:
                draw.line((left+offset,y,right+offset,y),fill=base)


def draw_coat(draw, view, lift, lean):
    side = view == "side"
    spans = COAT_SIDE if side else COAT_FRONT
    # Shoulder rises and shifts over a grounded hem during each weight transfer.
    top = 20 - lift
    rows = []
    for y in range(top,36):
        t = (y-top)/(35-top)
        a,b = spans[round(t*(len(spans)-1))]
        shift = round(lean*(1-t))
        rows.append((a+shift,b+shift))
    bands(draw,rows,top,COAT[0],COAT[2])
    for i,(a,b) in enumerate(rows[1:-1],1):
        y = top+i
        if 2 <= i <= 6:
            draw.point((a+1,y),fill=COAT[3])
            if i in (3,4):
                draw.point((a+2,y),fill=COAT[3])
        if 6 <= i and y < 34:
            draw.point((b-1,y),fill=COAT[1])
        if y == 34:
            draw.line((a+1,y,b-1,y),fill=COAT[1])
    x = 19 + lean
    if side:
        draw.line((x,top+2,x+4,top+2), fill=CREAM[1],width=2)
        draw.line((x,top+2,x+3,top+2), fill=CREAM[2])
    else:
        draw.line((x-4,top+1,x-3,top+3),fill=CREAM[1])
        draw.line((x+4,top+1,x+3,top+3),fill=CREAM[1])
        draw.line((x-2,top+3,x+2,top+3),fill=CREAM[2])
        draw.line((x-3,top+2,x+3,top+2),fill=CREAM[2])


def draw_head(image, view, lift, lean):
    layer = Image.new("RGBA",image.size)
    d = ImageDraw.Draw(layer)
    side = view == "side"
    spans = HEAD_SIDE if side else HEAD_FRONT
    bands(d,spans,9,FACE[0],FACE[2])
    if view == "back":
        hair = HEAD_FRONT[:10] + [(14,25),(16,23)]
    else:
        hair = spans[:6]
    bands(d,hair,9,HAIR[0],HAIR[1])
    if view == "front":
        # The little break on the right belongs to the fringe, above the eye.
        d.line((14,14,22,14),fill=HAIR[1])
        d.line((14,15,20,15),fill=HAIR[0])
        d.line((23,14,25,16),fill=HAIR[0],width=2)
        d.line((13,14,14,17),fill=HAIR[0])
        d.point((17,17),fill=EYE)
        d.point((22,17),fill=EYE)
    elif side:
        d.polygon([(13,14),(25,13),(24,15),(22,15),(21,17),(19,17),
                   (18,19),(19,20),(17,21),(15,19),(14,18)],fill=HAIR[0])
        d.polygon([(14,14),(23,13),(21,15),(19,16),(17,18),(15,17)],fill=HAIR[1])
        d.point((19,18),fill=FACE[1])
        d.point((24,17),fill=EYE)
    d.line((16,12,18,11),fill=HAIR[2])
    d.line((18,11,20,11),fill=HAIR[2])
    image.alpha_composite(layer,(lean,-lift))


def pose(view, lift=0, lean=0):
    image = Image.new("RGBA",(SIZE,SIZE))
    draw_coat(ImageDraw.Draw(image),view,lift,lean)
    draw_head(image,view,lift,lean)
    ink_silhouette(image, COAT[0], {
        COAT[0]: COAT, HAIR[0]: HAIR, FACE[0]: FACE, CREAM[0]: CREAM,
    })
    return image.resize((80,80),Image.Resampling.NEAREST)


def main():
    sheet = Image.new("RGBA",(8*80,3*80))
    for row,view in enumerate(("front","back","side")):
        pose(view).save(ROOT/(view+".png"))
        for i,lift in enumerate((0,0,1,1,0,0,1,1)):
            lean = (0,1,1,0,0,1,1,0)[i] if view == "side" else (0,0,1,0,0,0,-1,0)[i]
            sheet.paste(pose(view,lift,lean),(i*80,row*80))
    sheet.save(ROOT/"walk.png")
    hand = Image.new("RGBA",(8,8))
    d = ImageDraw.Draw(hand)
    d.ellipse((0,0,7,7),fill=FACE[0])
    d.ellipse((1,1,6,6),fill=FACE[1])
    d.ellipse((1,1,5,5),fill=FACE[2])
    hand.save(ROOT/"hand.png")


if __name__ == "__main__":
    main()
