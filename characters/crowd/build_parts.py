"""Pack the authored resident drawings as native, palette-indexed wardrobe parts."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageColor, ImageDraw

HERE = Path(__file__).resolve().parent
CHARACTERS = HERE.parent
sys.path.insert(0, str(CHARACTERS.parent / "art_tools"))
from resident_sprite import JAWS, VIEWS, draw_head, draw_shirt

SLOTS = "CcbvadHhlJsteg"
INK = {key: "#%02x0000" % i for i, key in enumerate(SLOTS, 1)}
FACE_TYPES = list(JAWS)


def module(path):
    spec = importlib.util.spec_from_file_location(path.parent.name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def shell_parts(source):
    palette = dict(zip(SLOTS, [source.COAT[0], source.COAT[2], source.COAT[3], source.COAT[1],
                               source.CREAM[2], source.CREAM[1], *source.HAIR,
                               source.FACE[0], source.FACE[2], source.FACE[1], source.EYE]))
    lookup = {ImageColor.getrgb(color): i for i, color in enumerate(palette.values(), 1)}
    layers = []
    for view in VIEWS:
        coat = Image.new("RGBA", (40, 40))
        source.draw_coat(ImageDraw.Draw(coat), view, 0, 0)
        head = Image.new("RGBA", (40, 40))
        source.draw_head(head, view, 0, 0)
        def index(image):
            result = Image.new("L", image.size)
            result.putdata([lookup[p[:3]] if p[3] else 0 for p in image.getdata()])
            return result
        cloth = Image.new("L", (48, 16))
        cloth.paste(index(coat).crop((0, 20, 40, 36)), (4, 0))
        layers.append((cloth, index(head).crop((9, 9, 30, 24))))
    return palette, layers


def face_under_hair(image, face, view, eyes_y):
    """Fit a selected lower jaw under the three manually pixel-plotted hairstyles."""
    original = np.array(image)
    height, width = original.shape
    height = max(height, eyes_y + 9)
    canvas = Image.new("L", (width, height))
    draw = ImageDraw.Draw(canvas)
    outline = JAWS[face][view == "side"]
    draw.polygon([(x+width//2-10, y+eyes_y-9) for x,y in outline], fill=11, outline=10)
    result = np.array(canvas)
    result[:eyes_y+1] = original[:eyes_y+1]
    # Hair and its outer edge retain their original front/back overlap.
    hair = (original >= 7) & (original <= 9)
    result[:original.shape[0]][hair] = original[hair]
    return Image.fromarray(result)


def indexed_shirt(profile, marks):
    cloth = draw_shirt(profile, marks, INK)
    return ImageChops.multiply(cloth.getchannel("R"), cloth.getchannel("A"))


def fit_shirt(shape, style):
    """Map each painted scanline between the new side seams, then ink its outer edge."""
    if shape is style:
        return shape
    mask = np.array(shape) != 0
    original = np.array(style)
    result = np.zeros(mask.shape, dtype=np.uint8)
    for y, row in enumerate(mask):
        x = np.flatnonzero(row)
        donor = original[round(y * (len(original)-1) / (len(mask)-1))]
        colors = donor[donor != 0]
        # Only the destination owns the silhouette, even at broad shoulders.
        interior = colors[colors != 1]
        if not len(interior):
            interior = np.array([2])
        result[y, x] = interior[np.rint(np.linspace(0, len(interior)-1, len(x))).astype(int)]
    padded = np.pad(mask, 1)
    inside = (padded[:-2,1:-1] & padded[2:,1:-1] & padded[1:-1,:-2] & padded[1:-1,2:])
    result[mask & ~inside] = 1
    return Image.fromarray(result)


def build():
    folders = sorted([p.parent for p in CHARACTERS.glob("*/draw.py")
                      if "from resident_sprite import" in p.read_text()] + [CHARACTERS/"shell_child"])
    count = len(folders)
    shirts = Image.new("L", (48*count, 32*3*count))
    heads = Image.new("L", (24*count, 32*3*(len(FACE_TYPES)+1)))
    bodies, entries = [], []
    for column, folder in enumerate(folders):
        if folder.name == "shell_child":
            palette, layers = shell_parts(module(folder/"draw_child.py"))
            body = [shirt for shirt, _ in layers]
            portraits = [[face_under_hair(head, face, v, 8) for v, (_, head) in zip(VIEWS, layers)]
                         for face in FACE_TYPES]
            portraits.append([head for _, head in layers])
            hand_size = 8
        else:
            source = module(folder/"draw.py")
            _, _, profiles, marks, original_heads, palette, *size = source.design()
            hand_size = size[0] if size else 8
            body = [indexed_shirt(profiles[v], marks[v]) for v in VIEWS]
            portraits = []
            for face in FACE_TYPES:
                designs = source.design(face)[4]
                views = [draw_head(designs[v].strip().splitlines(), INK).getchannel("R") for v in VIEWS]
                if folder.name in ("rain_cape_child", "skate_teen"):
                    eyes_y = 8 if folder.name == "rain_cape_child" else 9
                    views = [face_under_hair(head, face, view, eyes_y) for head, view in zip(views, VIEWS)]
                portraits.append(views)
            # Last group preserves the authored portrait, including hand-plotted jaws.
            portraits.append([draw_head(original_heads[v].strip().splitlines(), INK).getchannel("R") for v in VIEWS])
        for face, views in enumerate(portraits):
            # Bind all three views by the front chin so turning cannot change crown height.
            front = np.array(views[0])
            chin = int(np.nonzero(front == SLOTS.index("J")+1)[0].max())
            for row, image in enumerate(views):
                y = 22-chin
                assert 0 <= y and y+image.height <= 32, (folder, y, image.height)
                heads.paste(image, (column*24+12-image.width//2, (face*3+row)*32+y))
        scene = next(folder.glob("*.tscn")).read_text()
        offsets = re.search(r'front_hand_offset = Vector2\(([-\d]+), ([-\d]+)\)', scene)
        entries.append(dict(id=folder.name, palette=[palette.get(key, "#bcb3a5") for key in SLOTS],
                            height=[im.height for im in body], hands=list(map(int, offsets.groups())), hand_size=hand_size))
        bodies.append(body)
    for i, shape in enumerate(bodies):
        for j, style in enumerate(bodies):
            for row in range(3):
                shirts.paste(fit_shirt(shape[row], style[row]), (48*i, (j*3+row)*32))
    shirts.save(HERE/"shirts.png")
    heads.save(HERE/"heads.png")
    (HERE/"parts.json").write_text(json.dumps(dict(faces=FACE_TYPES, parts=entries), indent=1)+"\n")


if __name__ == "__main__":
    build()
