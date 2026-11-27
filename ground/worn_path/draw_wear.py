"""Wear decals. Geometry sets the wear intensity before turf and soil are inked."""
from math import cos, hypot, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from draw_tiles import DIRT, DRY_GRASS, DUST, SCUFF, THATCH

OUT = Path(__file__).parent


def paint(size, signed_distance):
    image = Image.new("RGBA", size)
    d = ImageDraw.Draw(image)
    for y in range(size[1]):
        for x in range(size[0]):
            edge = signed_distance(x,y) + 0.6 * sin(x*.73+y*.17) + .5 * cos(y*.59-x*.31)
            if edge > 2.2:
                continue
            if edge > 1.4 and (x // 3 + y // 2) % 3 == 0:
                continue
            if edge > .8:
                color = DRY_GRASS
            elif edge > -.9:
                color = THATCH
            else:
                grain = (x//2*17 + y*23) % 61
                color = DUST if grain < 3 else SCUFF if grain == 6 else DIRT
            d.point((x,y),fill=color)
    return image


def corner_cut():
    path = [(32*cos(i*pi/120),52*sin(i*pi/120)) for i in range(61)]
    def distance(x,y):
        return min(hypot(x-px,y-py) for px,py in path) - 5.6
    paint((64,64), distance).save(OUT / "corner_cut.png")


def bench_scuff():
    def distance(x,y):
        left = hypot((x-23)/10,(y-16)/3.6)
        right = hypot((x-40)/10,(y-15)/3.3)
        return (min(left,right)-1)*3.6
    paint((64,32),distance).save(OUT / "bench_scuff.png")


def gate_fan():
    def distance(x,y):
        lateral = abs(x - 31.5)
        width = 6 + .028*y*y
        arc = y - 26 + lateral*lateral*.013
        return max(lateral-width, arc)
    paint((64,32), distance).save(OUT / "gate_fan.png")


if __name__ == "__main__":
    corner_cut()
    bench_scuff()
    gate_fan()
