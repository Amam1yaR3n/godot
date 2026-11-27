"""Street litter bin in native map pixels. The ground anchor is (8, 21)."""
from pathlib import Path

from PIL import Image, ImageDraw


def draw_bin():
    image = Image.new("RGBA", (17, 25))
    d = ImageDraw.Draw(image)
    shell, seam = "#47574d", "#596b59"
    # The fluted body stands on a slightly recessed round foot.
    d.ellipse((3,18,13,24), fill=shell)
    d.ellipse((4,19,12,23), fill="#687c68")
    d.polygon([(1,5),(15,5),(15,19),(14,21),(12,22),
               (5,22),(2,21),(1,19)], fill=shell)
    d.polygon([(2,7),(14,7),(14,19),(12,21),(5,21),(2,19)],fill="#738773")
    d.polygon([(2,8),(5,10),(5,19),(2,18)],fill="#9ba88a")
    d.line((6,10,6,19),fill=seam)
    d.line((7,10,7,19),fill="#8d9d83")
    d.rectangle((12,8,14,19),fill="#607664")
    d.line((11,10,11,19),fill=seam)
    # The low binding follows the visible front arc, including its shadow.
    d.line([(2,18),(5,20),(11,20),(14,18)],fill="#899a80")
    d.line([(2,19),(5,21),(11,21),(14,19)],fill=seam)

    # A dark rear inner wall steps down into the deeper well. Keep the front
    # lip in the same footprint as the outer ellipse, one row lower.
    d.ellipse((0,1,16,10), fill="#69654e")
    d.ellipse((0,0,16,9), fill="#756d52")
    d.ellipse((1,1,15,8), fill="#c4aa79")
    d.line([(2,3),(4,2),(6,1),(9,1)],fill="#e0c99b")
    d.ellipse((3,2,13,7), fill="#4e6057")
    d.polygon([(3,5),(5,4),(10,4),(13,5),(12,6),(10,7),(6,7),(4,6)],fill="#35473f")
    d.line([(2,6),(4,7),(5,8),(10,8)],fill="#d5bc8a")
    return image


if __name__ == "__main__":
    draw_bin().save(Path(__file__).with_name("litter_bin.png"))
