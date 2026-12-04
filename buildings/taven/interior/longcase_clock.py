"""Original 36 × 80 px longcase clock. Reference: ../art/furnishings/longcase_clock.png."""
from PIL import Image, ImageDraw


def draw():
    image = Image.new("RGBA", (36, 80))
    d = ImageDraw.Draw(image)
    edge, shadow, walnut, warm, lip = "#3f3433", "#65433c", "#895841", "#ac7551", "#c18d65"
    brass, light, ivory = "#bc8d50", "#e3bc74", "#e6cf9e"

    # Plinth, raised skirt and two feet. Leave clear floor between the toes.
    for x in (3, 27):
        d.rectangle((x, 74, x+6, 79), shadow, edge)
        d.line((x+1, 76, x+4, 76), warm)
    d.rectangle((3, 65, 32, 76), walnut, edge)
    d.rectangle((6, 67, 29, 73), shadow, warm)
    d.line((7, 72, 28, 72), brass)
    d.polygon([(3,64),(6,61),(29,61),(32,64),(33,65),(33,67),(2,67),(2,65)], warm, edge)
    d.line((4,65,31,65), lip)

    # Glazed trunk, two suspended weights and pendulum. Brass is darker at the rim.
    d.rectangle((4, 29, 31, 63), walnut, edge)
    d.rounded_rectangle((7, 30, 28, 61), 4, shadow, brass)
    d.rounded_rectangle((9, 32, 26, 59), 3, "#4f4641", edge)
    d.polygon([(10,43),(19,34),(23,34),(10,48)], "#665b4e")
    for x, bottom in ((12,47),(23,50)):
        d.line((x,34,x,bottom-6), brass)
        d.rectangle((x-1,bottom-6,x+1,bottom), brass, shadow)
        d.line((x-1,bottom-5,x-1,bottom-1), light)
    d.line((18,33,18,53), light)
    d.ellipse((14,51,22,59), brass, shadow)
    d.arc((15,52,21,58),175,280,light)
    for x in (4,29):
        d.line((x+1,33,x+1,60), warm)
        d.rectangle((x,60,x+2,62), brass, shadow)

    # Broken-arch hood and ivory dial.
    d.polygon([(1,10),(6,9),(10,5),(15,3),(20,3),(25,5),(30,9),(34,10),
               (34,14),(32,15),(32,29),(34,30),(34,33),(1,33),(1,30),(3,29),(3,15),(1,14)], walnut, edge)
    d.line([(3,11),(7,10),(11,6),(16,4),(20,4),(25,7),(29,10),(32,11)], lip)
    d.line([(4,13),(8,12),(12,9),(16,7),(20,7),(24,9),(28,12),(31,13)], shadow, 2)
    d.ellipse((15,0,20,5), brass, shadow)
    d.point((17,1), ivory)
    d.ellipse((7,9,28,30), brass, edge)
    d.ellipse((9,11,26,28), ivory, shadow)
    for a,b in [((17,12),(17,14)),((24,19),(25,19)),((17,26),(17,27)),((10,19),(12,19)),
                ((12,14),(13,15)),((22,14),(21,15)),((12,24),(13,23)),((22,24),(21,23))]:
        d.line((a,b), shadow)
    d.line([(12,16),(17,20),(22,15)], edge)
    d.point((17,20), brass)
    for x in (4,30):
        d.line((x,15,x,28), warm)
        d.line((x-1,15,x+1,15), light)
    d.line((2,31,33,31), warm)
    return image
