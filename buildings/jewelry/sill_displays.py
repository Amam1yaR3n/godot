"""Street-window pieces redrawn at the installed scale of the five salesrooms."""
from pathlib import Path
from PIL import Image, ImageDraw

KINDS = ("ring", "earring", "bangle", "chain", "pearls", "pendant", "brooch",
         "watch", "pocket", "chrono", "strap", "parcel")
CELL = 16


def jewel(kind, gold):
    im = Image.new("RGBA", (CELL, CELL))
    d = ImageDraw.Draw(im)
    dark, mid, light = ("#846e52", "#c3a372", "#ead19f") if gold else ("#606b67", "#a5b1a6", "#dce0c9")
    if kind in ("watch", "chrono", "pocket"):
        if kind == "pocket":
            d.arc((3, 0, 9, 6), 40, 270, fill=mid)
            d.ellipse((6, 2, 9, 5), outline=dark)
        else:
            d.rounded_rectangle((6, 0, 9, 15), 1, fill="#af8464", outline="#7c6555")
            d.point((7, 2), fill="#e1c29b")
        d.ellipse((3, 4, 12, 13), fill=mid, outline=dark)
        d.ellipse((5, 6, 10, 11), fill="#e9dbb9")
        d.line([(6, 7), (8, 9), (9, 7)], fill="#706754")
        if kind == "chrono":
            d.point((9, 10), fill=dark)
    elif kind in ("pearls", "chain", "pendant"):
        path = [(1, 4), (2, 7), (4, 10), (7, 12), (10, 11), (13, 8), (14, 4)]
        d.line(path, fill=dark, width=2)
        d.line([(x, y-1) for x, y in path], fill=mid)
        for x, y in path:
            if kind == "pearls":
                d.rectangle((x, y-1, x+1, y), fill="#ece0c5")
            else:
                d.point((x, y-1), fill=light)
        if kind == "pendant":
            d.polygon([(7, 11), (9, 13), (7, 15), (5, 13)], fill="#86a894", outline=dark)
    elif kind == "brooch":
        for x, y in ((3, 3), (8, 3), (3, 8), (8, 8)):
            d.ellipse((x, y, x+5, y+5), fill=mid, outline=dark)
            d.point((x+2, y+1), fill=light)
        d.rectangle((6, 6, 9, 9), fill="#87a998", outline=dark)
    elif kind in ("ring", "bangle", "earring"):
        box = (1, 4, 14, 11) if kind == "bangle" else (4, 5, 12, 13)
        d.ellipse(box, outline=dark, width=2)
        d.arc(box, 180, 295, fill=light)
        d.arc((box[0]+1,box[1]+1,box[2]-1,box[3]-1), 5, 170, fill=mid)
        if kind == "ring":
            d.polygon([(5, 5),(7, 2),(10, 3),(11, 5),(8, 8)], fill="#86a894", outline=dark)
            d.point((7, 4), fill=light)
        elif kind == "earring":
            d.arc((7, 1, 11, 7), 140, 390, fill=mid)
    elif kind == "strap":
        d.rounded_rectangle((5, 0, 10, 15), 1, fill="#9b785a", outline="#705d4d")
        d.rectangle((5, 1, 10, 5), outline=mid)
        for y in (8, 11):
            d.point((7, y), fill=dark)
    elif kind == "parcel":
        d.polygon([(1, 5), (11, 3), (15, 6), (14, 12), (4, 14), (1, 11)],
                  fill="#caac87", outline="#90775e")
        d.line([(2, 6), (8, 9), (14, 6)], fill="#a38567")
        d.rectangle((9, 8, 12, 10), fill="#ead4ae")
    return im


def draw_stock():
    atlas = Image.new("RGBA", (CELL*len(KINDS), CELL*2))
    for row in range(2):
        for i, kind in enumerate(KINDS):
            atlas.alpha_composite(jewel(kind, bool(row)), (CELL*i, CELL*row))
    atlas.save(Path(__file__).with_name("window_stock.png"))


def window_displays(folder, size, door, cases, finishes):
    trim, glass, lining, bays = finishes
    width, height = size
    displays = []
    for side, (left, right) in enumerate(((12, door-24), (door+24, width-13))):
        for i in range(bays//2):
            number = side*(bays//2)+i
            x = left+(right-left)*i//(bays//2)
            end = left+(right-left)*(i+1)//(bays//2)-3
            w = end-x+1
            if w < 23:
                continue
            im = Image.new("RGBA", (w, 17))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, w-1, 16), 2, fill=trim, outline="#756858")
            d.rectangle((2, 2, w-3, 12), fill=glass, outline="#768981")
            d.polygon([(3, 11), (w-4, 11), (w-2, 14), (1, 14)],
                      fill=lining, outline="#958674")
            d.line((3, 15, w-4, 15), fill=trim)
            d.line((4, 6, 7, 3), fill="#cfdbcc")
            key = f"window_case_{w}"
            im.save(folder/(key+".png"))
            displays.append((f"StreetWindow{number+1}", key, x, height-27, w,
                             cases[number%len(cases)][1]))
    return displays


if __name__ == "__main__":
    draw_stock()
