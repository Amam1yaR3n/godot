"""Pack independently drawn resident poses for CharacterRig. Coordinates are map pixels."""
from pathlib import Path
from PIL import Image, ImageDraw
from pixel_outline import ink_silhouette

VIEWS = ("front", "back", "side")
SIZE, CENTER, FOOT = 48, 24, 44


def draw_shirt(profile, marks, palette):
    """Paired hem/shoulder points and garment details are local to the top centre."""
    cloth = Image.new("RGBA", (SIZE, SIZE))
    d = ImageDraw.Draw(cloth)
    def points(coords):
        return [(CENTER + x, y) for x, y in coords]
    d.polygon(points(profile), fill=palette["c"])
    mask = cloth.getchannel("A")
    for color, coords in marks:
        vertices = points(coords)
        if len(vertices) > 2:
            d.polygon(vertices, fill=palette[color])
        else:
            d.line(vertices, fill=palette[color])
    cloth.putalpha(mask)
    ink_silhouette(cloth, palette["C"], {
        palette["C"]: [palette[key] for key in ("c", "b", "v", "a", "d")],
    })
    return cloth.crop((0, 0, SIZE, mask.getbbox()[3]))


def draw_head(rows, palette):
    width = max(map(len, rows))
    head = Image.new("RGBA", (width, len(rows)))
    for y,row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                head.putpixel((x,y), (*bytes.fromhex(palette[key].lstrip("#")),255))
    return head


def pose(cloth, head, top, frame=None, profile=False):
    canvas = Image.new("RGBA",(SIZE,SIZE))
    lean = lift = 0
    if frame is not None:
        lift = (0,0,1,1,0,0,1,1)[frame]
        lean = ((0,1,1,0,0,1,1,0) if profile else (0,0,1,0,0,0,-1,0))[frame]
    height = cloth.height + lift
    y0 = FOOT - height
    for y in range(height):
        t = y / (height-1)
        source = round(t*(cloth.height-1))
        canvas.alpha_composite(cloth.crop((0,source,SIZE,source+1)), (round(lean*(1-t)),y0+y))
    canvas.alpha_composite(head,(CENTER - head.width//2 + lean,top-lift))
    return canvas.resize((SIZE*2,SIZE*2),Image.Resampling.NEAREST)


def export(source, height, profiles, marks, heads, palette, hand_size=8):
    root = Path(source).parent
    sheet = Image.new("RGBA",(SIZE*16,SIZE*6))
    for row,view in enumerate(VIEWS):
        shirt = draw_shirt(profiles[view],marks[view],palette)
        head = draw_head(heads[view].strip().splitlines(),palette)
        top = FOOT-height
        pose(shirt,head,top).save(root/(view+".png"))
        for frame in range(8):
            picture = pose(shirt,head,top,frame,view=="side")
            sheet.paste(picture,(frame*SIZE*2,row*SIZE*2))
    sheet.save(root/"walk.png")
    hand = Image.new("RGBA",(hand_size,hand_size))
    d = ImageDraw.Draw(hand)
    d.ellipse((0,0,hand_size-1,hand_size-1),fill=palette["J"])
    d.ellipse((1,1,hand_size-2,hand_size-2),fill=palette["t"])
    d.ellipse((1,1,hand_size-3,hand_size-3),fill=palette["s"])
    hand.save(root/"hand.png")


def silhouette(half_profile):
    """Right half of a front-facing garment, from shoulder to hem."""
    return list(half_profile) + [(-x,y) for x,y in reversed(half_profile)]


def portrait(view, jaw, crown, hairline, shine, locks=(), eye_y=9, bare_crown=False):
    """Compose a native 21×19 portrait from a resident's hand-plotted boundaries.

    Local x=10 is the centreline. All three directional designs use the same
    jaw height. Optional hair sections are drawn behind or in front of the cap.
    """
    top_pad = -min([0] + [y for _,_,_,section in locks for _,y in section])
    grid = Image.new("L",(21,21+top_pad))
    d = ImageDraw.Draw(grid)
    def polygon(coords, fill, edge):
        d.polygon([(x,y+top_pad) for x,y in coords],fill=ord(fill),outline=ord(edge))
    def detail(section):
        depth, outline, base, coords = section
        polygon(coords,base,outline)
    for entry in locks:
        if entry[0] == "behind":
            detail(entry)
    face = jaw[view == "side"]
    if bare_crown:
        cheek = max(range(len(face)),key=lambda i: face[i][0] if i <= 4 else -1)
        face = crown + face[cheek:]
    polygon(face,"s","J")
    if view == "front":
        for x in (8,13):
            d.point((x,eye_y+top_pad),fill=ord("e"))
    elif view == "side":
        d.point((14,eye_y+top_pad),fill=ord("e"))
    for entry in locks:
        if entry[0] == "under":
            detail(entry)
    if not bare_crown:
        polygon(crown+hairline,"h","H")
    if shine:
        d.line([(x,y+top_pad) for x,y in shine],fill=ord("l"),width=1)
    for entry in locks:
        if entry[0] == "over":
            detail(entry)
    box = grid.getbbox()
    assert box is not None
    return "\n".join("".join(chr(grid.getpixel((x,y))) if grid.getpixel((x,y)) else "."
                              for x in range(grid.width)) for y in range(box[3]))


JAWS = {
    "oval": ([(4,6),(6,3),(13,3),(16,6),(16,10),(15,12),(13,14),(8,14),(6,13),(4,10)],
             [(5,6),(8,3),(13,3),(15,6),(15,9),(16,10),(15,11),(15,13),(13,14),(8,14),(6,12)]),
    "long": ([(5,6),(7,3),(13,3),(15,6),(15,11),(14,13),(12,15),(9,15),(6,13),(5,11)],
             [(5,6),(8,3),(13,3),(15,6),(15,9),(16,10),(15,11),(14,14),(12,15),(9,15),(6,13)]),
    "square": ([(4,6),(6,3),(14,3),(16,6),(16,12),(14,14),(7,14),(5,13),(4,11)],
               [(5,6),(8,3),(13,3),(15,6),(15,9),(16,10),(15,11),(15,13),(13,14),(8,14),(6,12)]),
    "taper": ([(4,6),(6,3),(14,3),(16,6),(16,10),(14,12),(11,15),(9,15),(6,12),(4,10)],
              [(5,6),(8,3),(13,3),(15,6),(15,9),(16,10),(15,11),(13,14),(11,15),(9,15),(6,12)]),
    "broad": ([(4,6),(6,3),(14,3),(16,6),(17,10),(16,12),(14,14),(7,14),(4,12),(3,10)],
              [(5,6),(8,3),(13,3),(15,6),(15,9),(17,10),(16,12),(14,14),(8,14),(5,12)]),
}
