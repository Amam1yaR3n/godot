"""St. Augustine runners and short regrowth; four native 32 × 16 decals."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
RIM, LEAF, FOLD, TIP = "#789570", "#95b285", "#829e78", "#abc298"
STEM, SHEATH = "#8d9f78", "#b2bf8c"

# Short blunt blades, each spreading from a sheath. The lower edge of a
# folded blade stays visible where it crosses the runner.
def shoot(pen, x, y, handed, large):
    def points(coords):
        return [(x + dx * handed, y + dy) for dx, dy in coords]

    if large:
        pen.polygon(points([(0,0),(-2,-1),(-5,-5),(-5,-6),(-3,-6),(-1,-4),(0,-2)]), fill=RIM)
        pen.line(points([(-4,-5),(-3,-5),(-1,-2)]), fill=LEAF)
        pen.polygon(points([(0,-1),(1,-4),(3,-5),(4,-5),(4,-4),(2,-2),(1,0)]), fill=FOLD)
        pen.line(points([(1,-2),(3,-4)]), fill=TIP)
    else:
        pen.line(points([(-3,-3),(-2,-3),(0,0)]), fill=FOLD, width=2)
        pen.line(points([(-3,-3),(-2,-3),(-1,-2)]), fill=LEAF)
        pen.line(points([(0,0),(1,-2),(2,-2)]), fill=LEAF)
    pen.line(points([(0,0),(2,1),(3,2)]), fill=RIM)
    pen.line(points([(0,0),(1,0)]), fill=SHEATH)


def paint():
    atlas = Image.new("RGBA", (128, 16))
    designs = [
        ([(1,10),(6,11),(10,11),(15,9),(20,9),(25,6),(30,6)],
         [(5,11,1,True),(14,9,-1,False),(23,7,1,True),(29,6,-1,False)]),
        ([(3,6),(8,6),(13,9),(18,9),(22,11),(26,10)],
         [(7,6,-1,False),(15,9,1,True),(24,10,-1,True)]),
        ([(7,10),(11,9),(15,9),(20,7)], [(10,9,1,False),(18,8,-1,False)]),
        ([(11,9),(15,10),(19,9)], [(14,10,-1,True),(19,9,1,False)]),
    ]
    for index, (stem, nodes) in enumerate(designs):
        patch = Image.new("RGBA", (32, 16))
        pen = ImageDraw.Draw(patch)
        pen.line(stem, fill=STEM)
        for node in nodes:
            shoot(pen, *node)
        atlas.paste(patch, (32 * index, 0))
    atlas.save(OUT / "runners.png")


if __name__ == "__main__":
    paint()
