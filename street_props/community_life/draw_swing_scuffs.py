from native import Drawing

from math import sin, pi
from random import Random

art = Drawing((73, 49), (36, 24))
d = art.d
for i, (cx, top, length) in enumerate([(17, 3, 40), (54, 6, 39)]):
    rng = Random(614 + i)
    for y in range(length):
        curve = sin(pi * y / (length - 1))
        radius = round(9 * curve)
        center = cx + round(2 * curve) - i
        left, right = (
            center - radius - rng.randrange(2),
            center + radius + rng.randrange(2),
        )
        d.line((left, top + y, right, top + y), "#afba91")
        if radius > 2:
            d.line((left + 2, top + y, right - 2, top + y), "#c0b591")
        if radius > 5:
            d.line((left + 3, top + y, right - 3, top + y), "#cebb97")
        if y % 6 == 0:
            d.point((left + 2, top + y), "#acb78e")
    d.arc((cx - 7, top + 11, cx + 7, top + 29), 50, 116, fill="#b9a989")
art.save("SwingScuffs", ground=True)
