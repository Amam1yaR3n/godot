"""Growth states of the reference plant in art/concept.png, drawn at map scale."""
from PIL import Image, ImageDraw

from draw import HERE, SIZE, leaves, umbel


def companion():
    image = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(image)
    for path in ([(16,32),(13,22),(10,15)],[(18,32),(22,21),(25,11)]):
        d.line(path, fill="#586a50", width=2)
    umbel(d, 10, 14, [(-3,0),(-1,-2),(2,-2),(2,1)])
    umbel(d, 25, 11, [(-3,-1),(-1,-3),(2,-2),(3,1),(0,2)])
    leaves(d)
    image.save(HERE / "companion.png")


def postbloom():
    image = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(image)
    for path in ([(16,33),(12,23),(13,16),(16,20),(17,31)],
                 [(17,32),(21,19),(26,17),(23,21),(19,32)]):
        d.polygon(path, fill="#869b70", outline="#53694f")
    leaves(d)
    image.save(HERE / "postbloom.png")


def spent_stalks():
    image = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(image)
    for line, pods in (([(16,32),(15,19),(15,8)],[(11,6),(15,3),(19,5)]),
                       ([(18,32),(21,23),(24,17)],[(22,13),(27,12)])):
        d.line(line, fill="#887552", width=2)
        for x, y in pods:
            d.line((line[-1][0],line[-1][1],x,y), fill="#897652")
            d.ellipse((x-1,y-2,x+1,y+1), fill="#887356")
            d.point((x-1,y-1), fill="#c7ab78")
    leaves(d)
    image.save(HERE / "spent_stalks.png")


if __name__ == "__main__":
    companion()
    postbloom()
    spent_stalks()
