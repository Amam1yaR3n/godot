"""Draw a single inward-opening storefront leaf at its native pixel size."""
from math import cos, radians, sin

from PIL import Image, ImageDraw


class DoorFace:
    def __init__(self, frame, hinge, angle, right_hinge):
        self.pen = ImageDraw.Draw(frame)
        self.hinge = hinge
        self.across = cos(angle) * (-1 if right_hinge else 1)
        self.depth = -.40 * sin(angle)

    def point(self, x, y):
        return (self.hinge[0] + round(x * self.across),
                self.hinge[1] + y + round(x * self.depth))

    def panel(self, l, t, r, b, fill, edge):
        points = [(l,t), (r,t), (r,b), (l,b)]
        self.pen.polygon([self.point(x,y) for x,y in points], fill, edge)

    def line(self, points, ink, width=1):
        self.pen.line([self.point(x,y) for x,y in points], ink, width)


def swing_sheet(size, hinge, paint, right_hinge=False):
    width, height = size
    sheet = Image.new("RGBA", (width*7,height))
    for i in range(7):
        frame = Image.new("RGBA", size)
        paint(DoorFace(frame, hinge, radians(i*13), right_hinge))
        sheet.paste(frame, (width*i,0))
    return sheet
