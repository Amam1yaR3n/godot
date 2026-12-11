from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2] / "medicines"


def case(name, shell, light, shade, mark):
    im = Image.new("RGBA", (27, 20))
    p = ImageDraw.Draw(im)
    edge, brass, cream = "#41282b", "#d49f55", "#f4dfb9"
    p.polygon([(1,9),(3,6),(4,5),(22,5),(24,6),(26,9),(26,16),
               (24,19),(3,19),(0,16),(0,10)], fill=shade, outline=edge)
    p.polygon([(1,10),(3,7),(5,6),(22,6),(24,7),(25,10),(24,12),
               (2,12)], fill=shell, outline=edge)
    p.line((4,7,21,7), fill=light)
    p.line((2,13,24,13), fill=edge)
    p.line((3,16,4,18,22,18), fill=shell)
    # Separate feet and the opening of the raised grip from the lid.
    p.rounded_rectangle((7,1,19,8),radius=2,fill=edge)
    p.rectangle((10,4,16,7),fill=(0,0,0,0))
    p.rectangle((10,5,16,6),fill=shell)
    p.line((9,2,17,2),fill="#a8786a")
    for x in (4,20):
        p.rounded_rectangle((x,10,x+3,15),1,fill=brass,outline="#64442e")
        p.line((x+1,11,x+2,11),fill="#ffe1a2")
    p.rectangle((9,13,17,17),fill=cream,outline="#806657")
    p.line(mark,fill=shade)
    im.save(ROOT / (name + ".png"))


if __name__ == "__main__":
    import sys
    versions = {
        "critical": ("#af4544","#df7870","#832f36",[(10,15),(12,15),(13,14),(14,16),(15,15),(16,15)]),
        "combined": ("#558784","#9dbbae","#365e62",[(11,15),(15,15),(13,15),(13,14),(13,16)]),
        "mobility": ("#676885","#a2a2b1","#474860",[(10,16),(12,14),(12,16),(14,14),(14,16),(16,14)]),
    }
    name = sys.argv[1]
    case(name, *versions[name])
