"""Seated front, back and right poses on the existing foot-anchored rig canvas."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, TROUSERS, LIGHT, SHOE = "#615b54", "#798084", "#98a0a0", "#6d6155"


def pose(view):
    frame = Image.new("RGBA", (80, 80))
    d = ImageDraw.Draw(frame)
    if view == "side":
        d.polygon([(29,44),(47,44),(49,48),(56,50),(59,53),(59,64),
                   (62,66),(62,69),(51,69),(49,66),(49,58),(34,56),
                   (29,53)], fill=INK)
        d.polygon([(31,48),(44,47),(53,51),(56,53),(56,63),(51,64),
                   (51,56),(34,54)], fill=TROUSERS)
        d.line([(36,50),(46,50),(54,53)], fill=LIGHT,width=2)
        d.rectangle((51,65,59,67),fill=SHOE)
        hem = [(27,43),(49,43),(48,49),(44,51),(32,51),(28,49)]
    elif view == "back":
        # From above and behind, bent shins project away behind the torso.
        d.rounded_rectangle((25,45,54,53),radius=3,fill=INK)
        d.rounded_rectangle((27,46,52,52),radius=2,fill=TROUSERS)
        hem = [(20,43),(59,43),(57,48),(53,51),(26,51),(22,49)]
    else:
        for x in (25,42):
            d.polygon([(x,46),(x+11,46),(x+13,53),(x+11,63),(x+13,66),
                       (x+12,69),(x,69),(x-1,66),(x+1,62),(x-1,54)], fill=INK)
            d.polygon([(x+2,48),(x+10,48),(x+11,54),(x+9,63),
                       (x+3,63),(x+1,54)], fill=TROUSERS)
            d.line((x+3,53,x+9,53),fill=LIGHT,width=2)
            d.rectangle((x+1,65,x+10,67),fill=SHOE)
        hem = [(20,43),(59,43),(57,48),(53,51),(26,51),(22,49)]
    d.polygon(hem,fill=INK)
    d.polygon([(x+(1 if x<40 else -1),y-2) for x,y in hem],fill="#a0b6c1")
    # Keep the established head, shoulders and collar; hands stay on the rig.
    upper = Image.open(HERE/(view+".png")).convert("RGBA").crop((0,0,80,44))
    frame.alpha_composite(upper)
    return frame


if __name__ == "__main__":
    atlas = Image.new("RGBA",(240,80))
    for index,view in enumerate(("front","back","side")):
        atlas.paste(pose(view),(80*index,0))
    atlas.save(HERE/"seated.png")
