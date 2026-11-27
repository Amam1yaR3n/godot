"""Native-pixel shallow-water grass and weathered limestone for the mangrove shore."""
from math import hypot
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette


def ribbon(pen, base, control, tip, width, color):
    """A curved strap leaf seen through water, with a broad middle and a blunt tip."""
    left, right = [], []
    for t, breadth in [(0, .25), (.22, .82), (.47, 1), (.72, .82), (.9, .48), (1, .16)]:
        u = 1 - t
        x = u*u*base[0] + 2*t*u*control[0] + t*t*tip[0]
        y = u*u*base[1] + 2*t*u*control[1] + t*t*tip[1]
        dx = u*(control[0]-base[0]) + t*(tip[0]-control[0])
        dy = u*(control[1]-base[1]) + t*(tip[1]-control[1])
        r = width*breadth/max(1, hypot(dx, dy))
        left.append((round(x-dy*r), round(y+dx*r)))
        right.append((round(x+dy*r), round(y-dx*r)))
    pen.polygon(left + right[::-1], fill=color)


# Footprints leave real water channels between the lobes. The blades lean east.
BEDS = [
    ([[(4,21),(8,16),(16,14),(23,16),(19,21),(11,23)],
      [(17,24),(24,17),(35,15),(41,16),(38,20),(45,18),(53,18),(48,23),
       (39,24),(33,23),(27,26)],
      [(44,16),(48,12),(56,11),(61,13),(56,16),(50,17)]],
     [(7,20,12,-7),(14,19,13,-4),(22,23,15,-9),(30,22,11,-6),
      (37,21,10,-4),(47,15,10,-5)]),
    ([[(8,20),(14,18),(19,12),(27,9),(33,10),(30,14),(23,16),(19,21),(12,23)],
      [(24,23),(28,18),(36,16),(47,12),(53,12),(49,16),(41,18),(36,22),(29,24)]],
     [(11,21,10,-8),(18,16,11,-7),(25,13,9,-4),(27,22,12,-7),(37,18,13,-7)]),
    ([[(15,21),(17,18),(24,16),(32,17),(28,21),(21,22)],
      [(32,16),(36,12),(42,11),(48,12),(45,15),(38,16)]],
     [(17,20,8,-5),(22,20,11,-6),(35,15,9,-5)])
]


def grass_frame(footprints, shoots):
    image = Image.new("RGBA", (66, 36))
    pen = ImageDraw.Draw(image)
    for patch in footprints:
        pen.polygon(patch, fill=(52, 100, 88, 92))
    dark, mid, light = (47, 94, 88, 126), (64, 113, 97, 111), (92, 130, 105, 104)
    for i, (x, y, dx, dy) in enumerate(shoots):
        # Low trailing leaves join into a continuous submerged mat. Only a few
        # raised tips catch light; water shows between the longer blades.
        if i % 3 != 1:
            ribbon(pen, (x-1,y), (x+2,y+dy-2), (x+dx-2,y+dy-1), 1.25, dark)
        else:
            ribbon(pen, (x+1,y), (x+4,y+3), (x+dx+3,y-2), 1.55, dark)
        ribbon(pen, (x+1,y), (x+dx*.5,y+dy-2), (x+dx+2,y+dy+1), 1.45, mid)
        ribbon(pen, (x+1,y+1), (x+dx*.65,y-4), (x+dx-1,y-2), 1.1, dark)
        if i in (1,4):
            ribbon(pen, (x+2,y-1), (x+4,y+dy), (x+dx-1,y+dy-1), .7, light)
    return image


# Each blue-grey lower lip is a damp portion of the solid face. Pores are cut
# into that face, below the cream shelf, with a small reflected lower rim.
EDGE, FACE, WET, TOP, CHALK = "#756f61", "#ac9f8c", "#908e75", "#d8c8ac", "#ebdcc0"


def shelf(pen, upper, lower, rim, bevels, pores):
    far_edge = upper[:max(range(len(upper)), key=lambda i: upper[i][0])+1]
    pen.polygon(far_edge + lower[::-1], fill=FACE)
    pen.polygon(rim + lower[::-1], fill=WET)
    pen.polygon(upper, fill=TOP)
    for face in bevels:
        pen.polygon(face, fill=CHALK)
    for x, y, width in pores:
        pen.line((x, y+1, x+width-1, y+1), fill="#c0b297")
        pen.line((x, y, x+width-1, y), fill="#807765")
        pen.point((x, y+1), fill="#998b74")


def chips(pen, points):
    for x, y, w in points:
        shape = [(x,y),(x+1,y-1),(x+w-2,y-2),(x+w,y),(x+w-1,y+2),(x+1,y+2)]
        pen.polygon(shape, fill=FACE)
        pen.polygon([shape[0],shape[1],shape[2],shape[3],(x+2,y+1)], fill=TOP)


def stone_frame(variant):
    image = Image.new("RGBA", (52, 30))
    pen = ImageDraw.Draw(image)
    if variant == 0:
        # A broken cap with a broad pitted face and a loose toe stone.
        upper=[(9,13),(12,10),(17,9),(19,6),(28,5),(33,7),(39,7),(41,10),
               (38,12),(34,12),(32,15),(24,15),(21,13),(16,15)]
        shelf(pen,upper,[(9,18),(13,20),(22,21),(27,20),(32,21),(39,18),(41,12)],
              [(9,17),(17,18),(21,19),(27,18),(34,19),(40,15)],
              [[(10,13),(17,10),(20,7),(25,6),(22,9),(19,10),(16,13)],
               [(29,9),(33,8),(38,8),(36,10),(31,11)]],[(18,16,3),(25,17,3),(30,16,2)])
        chips(pen,[(4,19,8),(37,22,5),(44,20,3)])
    elif variant == 1:
        upper=[(9,16),(12,13),(17,13),(24,10),(28,10),(32,8),(39,9),(40,11),
               (34,14),(29,14),(23,17),(17,17),(14,19)]
        shelf(pen,upper,[(9,19),(14,21),(20,21),(25,19),(32,18),(39,14),(40,11)],
              [(9,18),(15,20),(21,19),(28,17),(33,17),(39,13)],
              [[(12,15),(18,14),(24,11),(27,11),(22,13),(18,15)],
               [(30,12),(33,9),(37,10),(34,12)]],[(18,18,2),(29,15,2)])
        chips(pen,[(5,14,4),(38,17,6)])
    else:
        upper=[(12,17),(15,13),(20,13),(23,11),(28,12),(27,15),(22,16),(19,18)]
        shelf(pen,upper,[(12,19),(16,21),(21,20),(25,18),(28,15)],
              [(12,18),(17,20),(22,18),(27,16)],
              [[(14,16),(16,14),(20,14),(19,15)]],[(19,18,2)])
        chips(pen,[(30,15,7),(37,19,4),(8,22,3)])
    ink_silhouette(image, EDGE)
    return image


def sheet(name, frames):
    width, height = frames[0].size
    atlas = Image.new("RGBA", (len(frames)*width, height))
    for i, frame in enumerate(frames):
        atlas.paste(frame, (i*width, 0))
    atlas.save(HERE / name)


if __name__ == "__main__":
    sheet("seagrass.png", [grass_frame(*bed) for bed in BEDS])
    sheet("limestone.png", [stone_frame(i) for i in range(3)])
