"""Resting fill states. Preserve the footprint and the existing four-view addressing."""

import sys

from PIL import Image, ImageDraw
from draw_wear import ART, HERE

PROPS = HERE.parent


def public_bins():
    base = Image.open(PROPS / "litter_bin/litter_bin.png").convert("RGBA")
    for state, contents in (("liner", None), ("cup", "cup"), ("overflow", "food_bag")):
        # Pad above the rim for protruding paper; all states retain the original pivot.
        image = Image.new("RGBA", (17, 29))
        image.alpha_composite(base, (0, 4))
        pen = ImageDraw.Draw(image)
        pen.line([(2, 8), (3, 10), (6, 11), (10, 11), (13, 10), (14, 8)], "#405248")
        pen.line([(3, 10), (3, 13), (5, 14), (6, 12), (10, 12), (12, 11)], "#556259")
        if contents:
            image.alpha_composite(ART[contents], (5, 2 if state == "cup" else 0))
            pen.line([(5, 11), (8, 12), (11, 11)], "#667261")
        image.save(HERE / ("bin_" + state + ".png"))


def residential():
    base = Image.open(PROPS / "residential/bin.png").convert("RGBA")
    hinge = Image.open(PROPS / "residential/bin_hinge.png").convert("RGBA")
    for state in ("raised", "taped"):
        sheet = base.copy()
        for face in range(4):
            tile = base.crop((face * 38, 0, face * 38 + 38, 46))
            if state == "raised":
                # Impact painter already contains structurally correct partly raised lids.
                tile = hinge.crop((face * 68 + 15, 60 + 14, face * 68 + 53, 60 + 60))
            p = ImageDraw.Draw(tile)
            if state == "taped":
                ax, ay = [(13, 9), (15, 12), (15, 10), (16, 11)][face]
                p.line((ax, ay, ax + 4, ay + 4), "#b4ad86", 2)
                p.line((ax + 4, ay + 3, ax + 6, ay + 3), "#788371")
                if face == 0:
                    p.rectangle((15, 26, 21, 28), fill="#879581")
                    p.line((16, 27, 18, 27), "#b2b592")
            else:
                ax, ay = [(21, 17), (20, 20), (18, 17), (21, 18)][face]
                p.polygon(
                    [(ax - 3, ay), (ax - 1, ay - 2), (ax + 2, ay - 1), (ax + 3, ay + 1), (ax, ay + 2)],
                    "#444e47",
                )
                p.line((ax - 1, ay - 1, ax + 1, ay - 1), "#968d72")
            sheet.paste(tile, (face * 38, 0))
        sheet.save(HERE / ("wheelie_" + state + ".png"))


def commercial():
    sys.path.insert(0, str(PROPS / "service"))
    from draw_service import HEADINGS, INK, INKS, SPECS, dumpster, render

    _, _, size, anchor, _ = SPECS["dumpster"]
    for state in ("dented", "open"):
        model = dumpster(open_lid=state == "open", worn=True)
        sheet = Image.new("RGBA", (4 * size[0], size[1]))
        for col, heading in enumerate(HEADINGS):
            art, _, _ = render(model, heading, size, anchor, ink=INK, materials=INKS)
            sheet.paste(art, (col * size[0], 0))
        sheet.save(HERE / ("dumpster_" + state + ".png"))


if __name__ == "__main__":
    public_bins()
    residential()
    commercial()
