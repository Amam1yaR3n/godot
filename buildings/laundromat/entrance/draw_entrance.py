"""A working door fitted to the existing WASH frontage, at its native aperture."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from swing_door import swing_sheet

INK, TEAL, GLASS = "#435a56", "#799e92", "#7e9e99"
BRASS, IVORY = "#ceac73", "#e8dec5"


def leaf(face):
    face.panel(0, 0, 21, 36, TEAL, INK)
    face.panel(2, 2, 19, 25, GLASS, "#516f6a")
    face.line([(3, 18), (13, 4)], "#a6bdb1", 2)
    face.line([(11, 18), (17, 10)], "#9ab4ac")
    face.panel(2, 27, 19, 34, "#97b1a1", "#647e72")
    face.line([(17, 18), (17, 24)], BRASS, 2)


def build():
    swing_sheet((26, 48), (2, 9), leaf).save(HERE / "street_door.png")
    recess = Image.new("RGBA", (26, 40))
    p = ImageDraw.Draw(recess)
    p.rectangle((0, 0, 25, 39), IVORY, INK)
    p.rectangle((2, 1, 23, 37), "#7d9590", INK)
    p.rectangle((3, 17, 22, 28), "#456c69")
    p.rectangle((4, 16, 21, 18), "#c9bf9c")
    p.rectangle((3, 29, 22, 36), "#9caa98")
    p.line((4, 32, 22, 32), "#82978b")
    p.line((2, 38, 23, 38), "#c2b496")
    recess.save(HERE / "jamb.png")
    machine = Image.new("RGBA", (8, 10))
    p = ImageDraw.Draw(machine)
    p.rounded_rectangle((0, 0, 7, 9), 1, "#d7cdb4", INK)
    p.line((1, 1, 6, 1), "#bb8472")
    p.point((5, 1), IVORY)
    p.ellipse((1, 3, 6, 8), "#a5aea1", INK)
    p.ellipse((2, 4, 5, 7), "#5b7772")
    p.point((3, 4), "#bad1c2")
    machine.save(HERE / "display_washer.png")
    # A hand-lettered enamel nameplate fits below the existing round WASH sign.
    glyphs = {"T":["111","010","010","010","010"], "I":["111","010","010","010","111"],
              "D":["110","101","101","101","110"], "E":["111","100","110","100","111"],
              "L":["100","100","100","100","111"], "N":["1001","1101","1011","1001","1001"]}
    sign = Image.new("RGBA", (45, 11))
    p = ImageDraw.Draw(sign)
    p.rounded_rectangle((0, 0, 44, 10), 2, "#385550", INK)
    p.rounded_rectangle((1, 1, 43, 9), 2, outline="#779a8a")
    p.line((4, 1, 40, 1), "#a3b7a1")
    x = 6
    for letter in "TIDELINE":
        rows = glyphs[letter]
        for y, row in enumerate(rows):
            for i, value in enumerate(row):
                if value == "1":
                    p.point((x+i, y+3), IVORY)
        x += len(rows[0])+1
    for x in (2, 42):
        p.point((x, 5), BRASS)
    sign.save(HERE / "nameplate.png")


if __name__ == "__main__":
    build()
