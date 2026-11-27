"""Fit existing resident faces and hair under the patrol cap at native size."""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
CROWD = ROOT.parent / "crowd"
STYLES = ("shore_runner", "retired_dancer", "florist")
SIZE = (24, 32)


def palette(atlas):
    return [atlas.getpixel((i, 64)) for i in range(15)]


def build():
    catalog = json.loads((CROWD / "parts.json").read_text())
    heads = Image.open(CROWD / "heads.png").convert("RGB").getchannel("R")
    names = [entry["id"] for entry in catalog["parts"]]
    originals = [Image.open(ROOT / kind / "fall_parts.png").convert("RGBA")
                 for kind in ("lean", "stocky", "broad")]
    standard = palette(originals[-1])
    count = len(originals) + len(STYLES) * len(catalog["faces"])
    result = Image.new("RGBA", (3 * SIZE[0], count * SIZE[1]))
    caps = []
    for kind, source in enumerate(originals):
        slots = palette(source)
        dyes = dict(zip(slots[7:14], standard[7:14]))
        for view in range(3):
            x = 48 * view
            head = source.crop((x, 32, x + 24, 64))
            head.putdata([dyes.get(p, p) for p in head.getdata()])
            result.paste(head, (24 * view, 32 * kind))
            if kind == 2:
                cap = head.copy()
                cap.putdata([p if p[3] and p not in standard[7:14] else (0,0,0,0)
                             for p in head.getdata()])
                caps.append(cap)

    row = len(originals)
    for style in STYLES:
        x = names.index(style) * 24
        for face in range(len(catalog["faces"])):
            y = face * 96
            front = heads.crop((x, y, x + 24, y + 32))
            eyes_y = list(front.getdata()).index(13) // front.width
            # The broad patrol portrait's eyes are on row 16. Register by
            # the eyes so every brim clears the gaze while the chin stays at 22.
            shift = eyes_y - 16
            for view, cap in enumerate(caps):
                indexed = heads.crop((x, y + view*32, x + 24, y + view*32 + 32))
                head = Image.new("RGBA", SIZE)
                head.putdata([standard[i] if i else (0,0,0,0) for i in indexed.getdata()])
                brim = cap.getbbox()[3] + shift
                # Keep the locks below the band, including the bun and braid.
                head.paste((0,0,0,0), (0, 0, 24, brim-2))
                head.alpha_composite(cap, (0, shift))
                result.paste(head, (24 * view, 32 * row))
            row += 1
    result.save(ROOT / "portraits.png")


if __name__ == "__main__":
    build()
