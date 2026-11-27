"""Eight native-pixel views of the truck in street_props/parking/art/pickup_{front,turns}.png."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "street_props" / "parking"))
from draw_parking import INK, INKS, pickup, render
from parked_vehicles import LIGHT, WINDOW_OUTLINES

SIZE = (104, 100)
ANCHOR = (52, 50)
PHASES = 12
LAMP = "#ffe7ae"


def truck(phase=None):
    model = pickup()
    # Grille slats, paired rectangular lamps and the short amber side markers.
    for z in (10, 12, 14):
        model.box(-6.7, 39.35, z, 13.4, .3, .5, "#97a59a")
    for side in (-1, 1):
        model.box(side * 12 - 1.6, 40.15, 12.1, 3.2, .45, 1.9, LAMP)
        model.box(side * 12 - 1.6, 40.15, 10.2, 3.2, .38, 1.2, "#d89b5d")
        model.box(side * 15.7 - .3, 34.1, 12.1, .6, 2, 1.7, LIGHT)
        if phase is None:
            continue
        for axle in (-25, 25):
            # Lug holes rotate in the wheel plane. Tread blocks remain visible end-on.
            for lug in range(3):
                a = phase + lug * tau / 3
                y = axle + 2.55 * cos(a)
                z = 7 + 2.55 * sin(a)
                model.face([(side * 19, y + dy, z + dz)
                            for dy, dz in [(-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55)]],
                           "#525957")
            for block in range(7):
                a = phase + block * tau / 7
                model.face([(side * x, axle + 7.08 * cos(angle), 7 + 7.08 * sin(angle))
                            for x, angle in [(14.2, a), (16.3, a + .06),
                                             (16.3, a + .21), (14.2, a + .15)]], "#696b60")
    return model


def main():
    w, h = SIZE
    body = Image.new("RGBA", (w * PHASES, h * 8))
    shadows = Image.new("RGBA", (w, h * 8))
    lenses = Image.new("RGBA", shadows.size)
    bulb_colors = {ImageColor.getrgb(color) + (255,) for color in (LIGHT, LAMP)}
    still = truck()
    poses = [truck(-tau * frame / PHASES) for frame in range(PHASES)]
    for heading in range(8):
        a = heading * pi / 4 - pi / 2
        rotation = (round(cos(a), 12), round(sin(a), 12))
        base, shade, _ = render(still, rotation, SIZE, ANCHOR, ink=INK, materials=INKS, face_outlines=WINDOW_OUTLINES)
        shadows.paste(shade, (0, heading * h))
        # Keep the original tire silhouette while details rotate inside its one-pixel rim.
        inside = base.getchannel("A").filter(ImageFilter.MinFilter(3))
        for frame, model in enumerate(poses):
            pose, _, _ = render(model, rotation, SIZE, ANCHOR, ink=INK, materials=INKS, face_outlines=WINDOW_OUTLINES)
            body.paste(Image.composite(pose, base, inside), (frame * w, heading * h))
        # Only bulbs visible after bodywork occlusion and silhouette ink should glow.
        bulbs = Image.new("RGBA", SIZE)
        bulbs.putdata([(255, 243, 205, 255) if c in bulb_colors else (0, 0, 0, 0)
                       for c in base.getdata()])
        lenses.paste(bulbs, (0, heading * h))
    body.save(HERE / "rolling.png")
    shadows.save(HERE / "shadow.png")
    lenses.save(HERE / "lenses.png")


if __name__ == "__main__":
    main()
