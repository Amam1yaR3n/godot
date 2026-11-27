"""Native map-pixel patrol uniforms. Directional design sheets are in art/."""
import argparse
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "art_tools"))
from resident_sprite import VIEWS, draw_head, draw_shirt, export, silhouette

UNIFORM = {
    "C": "#303744", "c": "#687888", "b": "#8998a0", "v": "#526170",
    "a": "#394252", "d": "#262e39", "k": "#202631", "n": "#414d61",
    "u": "#58677a", "g": "#dab77a", "G": "#f0d5a0", "e": "#322e30",
}
# Shoulder-to-hem half profiles are specified separately for each build.
BUILDS = {
    "lean": dict(height=38, chin=19, shoulder=8, waist=6, pocket=4,
                 front=[(4,0),(7,2),(8,4),(8,9),(7,14),(6,21)],
                 side=[(3,0),(5,2),(6,5),(6,17),(5,21)],
                 skin=("#68483c","#ad795b","#8e604a"), hair=("#413937","#56443b")),
    "stocky": dict(height=32, chin=16, shoulder=12, waist=11, pocket=6,
                   front=[(6,0),(10,2),(12,5),(13,9),(13,14),(12,17),(11,18)],
                   side=[(4,0),(7,2),(8,5),(9,9),(10,12),(10,15),(8,18)],
                   skin=("#795746","#deb191","#ba8a6c"), hair=("#716761","#bdb2a3")),
    "broad": dict(height=35, chin=17, shoulder=14, waist=9, pocket=6,
                  front=[(6,0),(12,2),(14,4),(14,6),(13,9),(12,12),(11,15),(9,20)],
                  side=[(4,0),(7,2),(8,4),(8,11),(7,15),(6,20)],
                  skin=("#73503d","#c79569","#ab7656"), hair=("#413736","#58443a")),
}
# Actual cheek and chin boundaries under the hat, including each nose in profile.
JAWS = {
    "lean": ([(5,8),(15,8),(15,13),(14,15),(13,17),(11,19),(9,19),(6,16),(5,13)],
             [(5,8),(14,8),(15,11),(15,12),(17,13),(16,14),(15,14),(15,17),(12,19),(10,19),(6,16)]),
    "stocky": ([(3,8),(17,8),(18,10),(18,12),(16,14),(13,16),(7,16),(4,14),(2,12),(2,10)],
               [(3,8),(15,8),(16,10),(18,11),(18,12),(17,13),(16,15),(13,16),(7,16),(4,14),(3,12)]),
    "broad": ([(3,8),(17,8),(17,14),(16,16),(14,17),(6,17),(4,16),(3,14)],
              [(4,8),(15,8),(16,11),(18,12),(17,13),(16,13),(16,16),(15,17),(8,17),(5,15)]),
}


def portrait(kind, view, spec):
    # Indexed drawing keeps the head editable and shares the exact eye ink with fall poses.
    image = Image.new("L", (23, 23))
    draw = ImageDraw.Draw(image)
    def poly(points, base, edge=None):
        draw.polygon(points, fill=ord(base), outline=ord(edge) if edge else None)
    def line(points, color):
        draw.line(points, fill=ord(color))
    def dot(x, y, color):
        draw.point((x, y), fill=ord(color))

    side = view == "side"
    chin = spec["chin"]
    poly(JAWS[kind][int(side)], "s", "J")
    narrow = kind == "lean"
    left = 5 if narrow else 3
    right = 20-left
    if view == "back":
        poly([(left,7),(right,7),(right,12),(right-2,chin-3),(13,chin-2),
              (8,chin-2),(left+1,chin-4),(left,12)], "h", "H")
        line([(left+1,9),(left+1,11),(left+3,12)], "l")
    elif side:
        poly([(left,7),(14,7),(13,10),(11,11),(10,13),(9,13),
              (9,11),(7,11),(7,14),(5,14),(left,12)], "h", "H")
        dot(14,11,"e")
    else:
        for x in (left, right):
            line([(x,8),(x,10),(x + (1 if x == left else -1),11)], "h")
        for x in ((8,12) if narrow else (7,13)):
            dot(x,11,"e")
    # The crown flares above a fitted band. Only the visible front gets the shield.
    w = 7 if narrow else 9
    if side:
        poly([(2,4),(5,2),(12,0),(15,0),(17,2),(17,5),(15,7),
              (5,9),(2,8),(1,6)], "n", "k")
        line([(3,5),(6,3),(11,2)], "u")
        line([(4,8),(8,8),(15,6)], "a")
        poly([(11,7),(16,5),(20,7),(20,8),(17,9),(14,9)], "n", "k")
        dot(16,4,"g")
    else:
        poly([(10-w,4),(6,1),(9,0),(13,0),(17 if not narrow else 15,2),
              (10+w,4),(10+w,6),(14,8),(6,8),(10-w,6)], "n", "k")
        line([(11-w,4),(7,2),(11,1)], "u")
        line([(12-w,7),(8+w,7)], "d")
        if view == "front":
            poly([(12-w,7),(8+w,7),(7+w,9),(13-w,9)], "a", "k")
            line([(9,3),(11,3)], "g")
            dot(10,4,"g")
            dot(9,3,"G")
    if kind == "lean" and view == "front":
        # Warm shadow under the visor and a slim plane along the far cheek.
        line([(7,10),(13,10)], "t")
        line([(14,12),(14,13),(13,14),(13,15)], "t")
        dot(11,14,"t")
    elif kind == "lean" and side:
        line([(10,14),(11,15),(12,15)], "t")
    elif kind == "stocky" and view == "front":
        # Silver temple tufts sit outside the cheeks, below the cap band.
        poly([(2,9),(4,9),(5,10),(4,12),(2,12),(1,11)], "h", "H")
        poly([(16,9),(18,9),(19,10),(18,12),(16,12)], "h", "H")
        dot(3,10,"l")
        dot(17,10,"l")
        line([(16,13),(14,14),(13,15)], "t")
    elif kind == "stocky" and side:
        poly([(4,9),(9,9),(10,10),(8,11),(7,13),(4,12)], "h", "H")
        line([(5,10),(7,10)], "l")
        line([(14,14),(12,15)], "t")
    elif kind == "broad" and view == "front":
        line([(4,10),(4,12)], "h")
        line([(16,10),(16,12)], "h")
        line([(15,13),(15,15),(13,16),(9,16)], "t")
        line([(6,10),(7,10)], "H")
        line([(13,10),(14,10)], "H")
    elif kind == "broad" and side:
        line([(10,11),(10,13)], "h")
        line([(15,14),(15,15),(13,16),(10,16)], "t")
    return "\n".join("".join(chr(v) if v else "." for v in
                             [image.getpixel((x,y)) for x in range(22)])
                     for y in range(chin+1))


def uniform_marks(spec, view):
    profile = spec["side" if view == "side" else "front"]
    hem = profile[-1][1]
    belt = hem-4
    shoulder = spec["shoulder"]
    pocket = spec["pocket"]
    width = spec["waist"]
    marks = [
        ("a",[(-20,belt),(20,belt),(20,hem),(-20,hem)]),
        ("d",[(-20,belt),(20,belt),(20,belt+1),(-20,belt+1)]),
    ]
    if view == "side":
        marks += [
            ("b",[(-5,4),(-2,2),(1,3),(0,4),(-4,5)]),
            ("a",[(-4,4),(0,3)]), ("g",[(-2,3),(-1,3)]),
            ("v",[(4,4),(7,6),(7,8),(5,7)]),
            ("g",[(profile[-1][0]-1,belt),(profile[-1][0]-1,belt+1)]),
        ]
        return marks
    for sign in (-1,1):
        def edge(coords):
            return [(sign*x,y) for x,y in coords]
        marks += [
            ("a",edge([(5,1),(shoulder-3,2),(shoulder-2,3),(6,3)])),
            ("g",edge([(shoulder-4,2),(shoulder-3,2)])),
        ]
        if view == "front":
            marks += [
                ("b",edge([(1,3),(5,1),(5,4),(3,6)])),
                ("v",edge([(pocket-1,9),(pocket+2,9),(pocket+2,12),(pocket,13),(pocket-1,12)])),
                ("b",edge([(pocket-1,9),(pocket+1,9)])),
            ]
    if view == "front":
        marks += [
            ("a",[(-1,4),(1,4),(0,6),(1,belt-3),(0,belt-2),(-1,belt-3)]),
            ("g",[(pocket-1,6),(pocket+1,6),(pocket+1,7),(pocket,8),(pocket-1,7)]),
            ("G",[(pocket-1,6),(pocket,6)]),
            ("g",[(-1,belt),(1,belt),(1,belt+1),(-1,belt+1)]),
        ]
    else:
        marks += [("v",[(-width+1,5),(width-1,5)]),("b",[(-width+1,4),(-2,4)])]
    return marks


def build(kind, spec):
    folder = ROOT / kind
    folder.mkdir(exist_ok=True)
    palette = dict(UNIFORM)
    palette["J"], palette["s"], palette["t"] = spec["skin"]
    palette["H"], palette["h"] = spec["hair"]
    palette["l"] = "#d5cab9" if kind == "stocky" else "#685349"
    profiles, marks, heads = {}, {}, {}
    # Fall renderer reads the original layers, with the chin anchored on row 22.
    parts = Image.new("RGBA", (48*3,65))
    for i, view in enumerate(VIEWS):
        profiles[view] = silhouette(spec["side" if view == "side" else "front"])
        marks[view] = uniform_marks(spec,view)
        heads[view] = portrait(kind,view,spec)
        shirt = draw_shirt(profiles[view], marks[view], palette)
        head = draw_head(heads[view].splitlines(), palette)
        parts.paste(shirt, (48*i,0))
        parts.paste(head, (48*i+12-head.width//2,32+22-spec["chin"]))
    for i,key in enumerate("CcbvadHhlJsteg",1):
        ImageDraw.Draw(parts).point((i,64), fill=palette[key])
    parts.save(folder / "fall_parts.png")
    export(folder/"draw_officers.py", spec["height"], profiles, marks, heads, palette,
           8 if kind == "lean" else 9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Redraw one patrol officer at map resolution.")
    parser.add_argument("officer", choices=BUILDS)
    officer = parser.parse_args().officer
    build(officer, BUILDS[officer])
