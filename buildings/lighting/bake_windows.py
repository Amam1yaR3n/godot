"""Bake native-pixel window and sign emission from the building art. Requires Pillow and NumPy."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from signs import ANIMATED_SIGNS, sign_emission

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent.parent

# Only actual glazing, illuminated interiors and bulbs. Shared facade glass comes
# from art_tools/commercial_pixel.py and urban_pixel.py.
SHARED = "789791 668783 789a90 738f89 81a095"
GLASS = {
    "auto_repair": "789d9d", "bait_charter_shack": "506363 405353",
    "bay_aquarium": "759da0 6f9299", "bay_exchange": "5f817d 70928a 587974",
    "bay_pantry": "78978c", "beach_bathhouse": "648782", "beach_snack_kiosk": "485a50",
    "bike_rental": "708e89", "boat_repair_shed": "638385",
    "business_hotel": "718b9c", "canal_stilt_house": "527779",
    "canal_villa": "618581", "carport_bungalow": "658481", "city_bank": "8398a7",
    "citrus_market": "91765a", "coast_motors": "637c7c",
    "coast_television": "748d9e", "coastal_barbershop": "617c77",
    "coral_corner": "626e65", "community_clinic": "688c87", "conch_cottage": "587675",
    "corner_books": "737f91 776f69", "corner_mart": "769594", "corner_offices": "5c7a76",
    "county_sheriff": "68847d", "courtyard_apartments": "65847f",
    "cuban_bakery": "496760 50766f 5d5148 725f50 8c7058", "deco_beach_hotel": "74918f",
    "diner": "698e87 62877d 5b7971 79998c", "dock_fish_market": "59797a",
    "ferry_terminal": "98a8a3", "fire_rescue_station": "658482",
    "fresh_supermarket": "8f9a8b", "gas_station": "709995",
    "side_b_records": "877b69 766959 f4db9f",
    "reworn": "88998a",
    "dayshift": "7b8a7f",
    "marlin_liquors": "647c79",
    "palm_rx": "607874",
    "palm_press": "81978a",
    "red_roost": "80948d",
    "gull_burger": "758b88",
    "harbor_ice_plant": "506e70 ebca91", "hardware_flats": "5e7777 aa9275",
    "ibis_club": "637d78 77918c", "island_bus_station": "698780",
    "island_post_office": "708e89", "kayak_rental": "506969 86a5a2",
    "laundromat": "708e89", "lifeguard_tower": "517775", "marina_office": "80a4aa",
    "mobile_home": "587d79", "motel": "719891", "old_chapel": "81a196",
    "palm_nursery": "687d6c", "performing_arts": "567b7b 618684 537777 638784",
    "produce_market": "527674 637772", "rio_cinema": "708e89 587770 f6dc9d",
    "rio_food_hall": "637e75 706b5e", "shell_gallery": "87a29a",
    "shop_row": "537776", "shopfront_flats": "909d92 8c9a9f 9da79e 819893",
    "souvenir_shop": "698c81", "sport_flagship": "8a9794 a39a8b", "surf_shop": "799990",
    "terrace_mall": "6e9490 759c95 688e88", "upstairs_gym": "91a297",
    "urban_townhouses": "849da0", "walkup_coffee": "715f51 66736a",
}

RESIDENTIAL = {
    "bay_residences", "business_hotel", "canal_stilt_house", "canal_villa",
    "carport_bungalow", "conch_cottage", "courtyard_apartments", "courtyard_rentals",
    "deco_beach_hotel", "hardware_flats", "mobile_home", "motel",
    "shopfront_flats", "urban_townhouses",
}


# These pieces of trim and cloth reuse a glass ink. Bounds are in building
# coordinates, from the awning and pennant shapes in their original art.
UNLIT = {
    # The variable stock sprites cover these parts of the original panes.
    "HardwareFlatsFront": [(-78, -8, 15, 20)],
    "ShopfrontFlatsFront": [(x, 1, x+40, 28) for x in (-141, -63, 15)],
    "BusinessHotelFront": [(-139, -108, -118, -93), (121, -108, 142, -93)],
    "BusinessHotelBack": [(-141, -142, -120, -126), (119, -142, 140, -126)],
    "ProduceMarketFront": [(-122, -18, -1, -12)],
}


def runs(occupied, gap):
    indices = np.flatnonzero(occupied)
    if len(indices):
        for group in np.split(indices, np.flatnonzero(np.diff(indices) > gap) + 1):
            yield int(group[0]), int(group[-1]) + 1


def mask_layer(art, scene, name, origin):
    family = scene.parent.name
    rgb = np.asarray(art.convert("RGB"), dtype=np.int32)
    inks = (rgb[:, :, 0] << 16) | (rgb[:, :, 1] << 8) | rgb[:, :, 2]
    palette = (GLASS.get(family, "") + " " + SHARED).split()
    glass = np.isin(inks, [int(c, 16) for c in palette]) & (np.asarray(art)[:, :, 3] == 255)
    for l, t, r, b in UNLIT.get(scene.stem, []):
        x, y = origin
        glass[max(0, t-y):max(0, b-y), max(0, l-x):max(0, r-x)] = False
    if glass.sum() < 4:
        return None
    # Keep cool glass reflections adjacent to the pane. Leave shutters, window
    # frames and objects behind the glass cut out of the emission layer.
    nearby = np.asarray(Image.fromarray(glass.astype("uint8") * 255).filter(ImageFilter.MaxFilter(5))) > 0
    r, g, b = rgb.transpose(2, 0, 1)
    glint = nearby & ~glass & (g >= 149) & (g > r + 6) & (g >= b - 5) & (abs(g-b) < 33)
    pixels = np.zeros((*glass.shape, 4), dtype="uint8")
    for floor, (top, bottom) in enumerate(runs(glass.any(axis=1), 5)):
        band = glass[top:bottom]
        for room, (left, right) in enumerate(runs(band.any(axis=0), 5)):
            pane = band[:, left:right]
            target = pixels[top:bottom, left:right]
            opacity = 230
            if family in RESIDENTIAL:
                tones = [(237, 190, 122), (193, 147, 102), (247, 210, 150), (125, 132, 140)]
                index = (floor * 3 + room + (floor * room) // 3) % len(tones)
                tone = tones[index]
                if index == 3:
                    opacity = 70
            elif family == "bay_aquarium":
                tone = (146, 205, 199)
            elif family in {"community_clinic", "coast_television", "corner_offices", "bay_exchange"}:
                tone = (197, 207, 193)
            else:
                tone = (232, 196, 145)
            target[pane] = (*tone, opacity)
            # A narrow strip of warmer light at the head of each opening.
            edge = target[:max(1, min(3, (bottom-top)//6))]
            edge_pane = pane[:len(edge)]
            edge[edge_pane] = (*[min(255, c + 13) for c in tone], opacity)
    pixels[glint] = (238, 215, 177, 185)
    if family == "side_b_records" and name == "RecordShop":
        # The display lamps illuminate the record sleeves and listening deck together.
        # Keep the original coloured ink across each pane, including the stock.
        for l, t, r, b in [(-141, -42, -65, 8), (-61, -42, -7, 8)]:
            x, y = origin
            pane = np.s_[t-y:b-y, l-x:r-x]
            pixels[pane][:, :, :3] = np.minimum(rgb[pane] * (1.13, 1.06, 0.91) + (10, 6, 4), 255)
            pixels[pane][:, :, 3] = 195
    if family == "rio_cinema" and name == "Marquee":
        pixels[glass] = (255, 222, 153, 255)
    # A little reflected light on the reveal preserves the frame and models
    # the thickness of the wall, even where a porch occludes the top of it.
    spread = Image.fromarray(pixels[:, :, 3]).filter(ImageFilter.GaussianBlur(3))
    rim_alpha = np.asarray(spread) // 4
    rim = (rim_alpha > 2) & (np.asarray(art)[:, :, 3] == 255) & (pixels[:, :, 3] == 0)
    pixels[rim] = (236, 179, 115, 0)
    pixels[:, :, 3][rim] = rim_alpha[rim]
    return Image.fromarray(pixels)


def numbers(value):
    return [int(float(n)) for n in value[value.index("(")+1:-1].split(",")]


def surface_bounds(surfaces):
    left = min(x for _, _, x, _, _, _ in surfaces)
    top = min(y for _, _, _, y, _, _ in surfaces)
    right = max(x + art.width for _, _, x, _, art, _ in surfaces)
    bottom = max(y + art.height for _, _, _, y, art, _ in surfaces)
    return left, top, right, bottom


def ground_pool(surfaces):
    """Choose exposed ground-floor glass after compositing in scene sort order."""
    if not surfaces:
        return []
    left, top, right, bottom = surface_bounds(surfaces)
    receivers = np.zeros((bottom-top, right-left), dtype=np.int32)
    surfaces = sorted(surfaces, key=lambda part: part[:2])
    for index, (_, foot, x, y, art, mask) in enumerate(surfaces, 1):
        region = receivers[y-top:y-top+art.height, x-left:x-left+art.width]
        region[np.asarray(art)[:, :, 3] == 255] = 0
        if mask is not None:
            low = max(0, foot-42-y)
            region[low:][np.asarray(mask)[low:, :, 3] >= 220] = index
    candidates = np.bincount(receivers.ravel())[1:]
    if not len(candidates) or candidates.max() < 8:
        return []
    index = int(candidates.argmax())
    yy, xx = np.nonzero(receivers == index+1)
    xs = xx[yy >= yy.max()-12]
    center = np.median(xs)
    anchor = left + int(xs[np.abs(xs-center).argmin()])
    _, foot, x, y, art, _ = surfaces[index]
    column = np.flatnonzero(np.asarray(art)[:, anchor-x, 3] == 255)
    return [anchor, max(foot, y + int(column[-1])) + 7]


# Allow a soft fringe outside the source sprite while keeping the core pixel-sharp.
GLOW_PADDING = 16


def bloom(mask):
    padded = ImageOps.expand(mask, GLOW_PADDING)
    blur = padded.convert("RGBa").filter(ImageFilter.GaussianBlur(5)).convert("RGBA")
    return padded, blur


def glowing_face(mask):
    face, halo = bloom(mask)
    halo.putalpha(halo.getchannel("A").point(lambda a: round(a * 0.77)))
    core = ImageEnhance.Brightness(face.convert("RGB")).enhance(1.21)
    core.putalpha(face.getchannel("A"))
    return Image.alpha_composite(halo, core)


def source_light(surfaces):
    # Composite before blurring so a hidden pane cannot shine through a nearer roof.
    left, top, right, bottom = surface_bounds(surfaces)
    visible = Image.new("RGBA", (right-left, bottom-top))
    for _, _, x, y, art, mask in sorted(surfaces, key=lambda part: part[:2]):
        at = (x-left, y-top)
        visible.paste((0, 0, 0, 0), (*at, at[0]+art.width, at[1]+art.height), art.getchannel("A"))
        if mask is not None:
            visible.alpha_composite(mask, at)
    bounds = visible.getbbox()
    if not bounds:
        return None
    _, light = bloom(visible.crop(bounds))
    return left + bounds[0] - GLOW_PADDING, top + bounds[1] - GLOW_PADDING, light


def sign_spills(surfaces, emitters):
    if not emitters:
        return []
    left, top, right, bottom = surface_bounds(surfaces)
    # Record which sprite owns each visible facade pixel in draw order.
    owners = np.full((bottom-top, right-left), -1, dtype=int)
    for i in sorted(range(len(surfaces)), key=lambda i: surfaces[i][:2]):
        _, _, x, y, art, _ = surfaces[i]
        region = owners[y-top:y-top+art.height, x-left:x-left+art.width]
        region[np.asarray(art)[:, :, 3] == 255] = i
    spills = []
    for i, x, y, pixels, hue in emitters:
        h, w = pixels.shape
        visible = owners[y-top:y-top+h, x-left:x-left+w] == i
        yy, xx = np.nonzero(pixels & visible)
        if not len(xx):
            continue
        cx = x + int(xx.min() + xx.max()) // 2
        cy = y + int(yy.min() + yy.max()) // 2
        # Project to the exposed base of the facade directly below this sign.
        column = np.flatnonzero(owners[:, cx-left] >= 0)
        foot = surfaces[i][1]
        base = max(foot, top + int(column[-1])) if len(column) else foot
        pavement = base + 3
        spills.append({"center": [cx, cy], "size": [int(np.ptp(xx))+1, int(np.ptp(yy))+1],
                       "pavement_y": pavement, "color": hue})
    return spills


def collect(scene):
    source = scene.read_text()
    textures = dict((key, ROOT / path) for path, key in re.findall(
        r'\[ext_resource type="Texture2D"[^\]]*?path="res://([^"]+)" id="([^"]+)"', source))
    sheets = {}
    layers = []
    surfaces = []
    emitters = []
    transforms = {".": (0, 0, 0)}
    for header, content in re.findall(r'\[node ([^\]]+)\]\n([^\[]*)', source):
        node = dict(re.findall(r'(\w+)="([^"]*)"', header))
        if "parent" not in node:
            continue
        props = dict(line.split(" = ", 1) for line in content.splitlines() if " = " in line)
        name = node["name"] if node["parent"] == "." else node["parent"] + "/" + node["name"]
        parent_x, parent_y, parent_z = transforms[node["parent"]]
        x, y = numbers(props.get("position", "Vector2(0,0)"))
        px, py, z = parent_x+x, parent_y+y, parent_z+int(props.get("z_index", 0))
        transforms[name] = px, py, z
        if node.get("type") != "Sprite2D" or z < 0 or "region_rect" not in props or "hframes" in props:
            continue
        path = textures.get(props["texture"].split('"')[1])
        if path is None or path.parent != scene.parent:
            continue
        if path not in sheets:
            sheets[path] = Image.open(path).convert("RGBA")
        x, y, w, h = numbers(props["region_rect"])
        art = sheets[path].crop((x, y, x+w, y+h))
        ox, oy = numbers(props["offset"])
        mask = mask_layer(art, scene, name, (px+ox, py+oy))
        surfaces.append((z, py, px+ox, py+oy, art, mask))
        sign, sources = sign_emission(scene.stem, name, art, (px+ox, py+oy))
        emitters.extend((len(surfaces)-1, *source) for source in sources)
        if sign is not None:
            mask = sign if mask is None else Image.alpha_composite(mask, sign)
        if mask is None:
            continue
        face = glowing_face(mask)
        left, top, right, bottom = face.getbbox()
        layers.append((name, left-GLOW_PADDING, top-GLOW_PADDING, face.crop((left, top, right, bottom))))
    spills = sign_spills(surfaces, emitters)
    pool = ground_pool(surfaces)
    light = source_light(surfaces) if layers and not pool and not spills else None
    return layers, pool, spills, light


def bake():
    layouts, patches = {}, []
    for scene in sorted(OUT.parent.glob("*/*.tscn")):
        layers, pool, spills, light = collect(scene)
        if layers:
            layout = {"layers": {}, "pool": pool}
            if light:
                x, y, image = light
                layout["source_light"] = [x, y]
                patches.append((image, layout["source_light"]))
            if spills:
                layout["sign_spills"] = spills
            if scene.stem in ANIMATED_SIGNS:
                layout["animated_signs"] = ANIMATED_SIGNS[scene.stem]
            if pool and scene.parent.name == "bay_aquarium":
                layout["spill_color"] = "#a2d9cf"
            elif pool and scene.parent.name in {"community_clinic", "coast_television", "corner_offices", "bay_exchange"}:
                layout["spill_color"] = "#e1dfbe"
            layouts[scene.stem] = layout
            for name, left, top, image in layers:
                record = [left, top]
                layout["layers"][name] = record
                patches.append((image, record))

    width = 2048
    x = y = row_height = 0
    for image, record in sorted(patches, key=lambda p: -p[0].height):
        if x + image.width > width:
            y += row_height + 1
            x = row_height = 0
        record.extend([x, y, image.width, image.height])
        x += image.width + 1
        row_height = max(row_height, image.height)
    atlas = Image.new("RGBA", (width, y+row_height))
    for image, record in patches:
        atlas.paste(image, tuple(record[2:4]))
    lines = [json.dumps(k) + ": " + json.dumps(v, separators=(",", ":")) for k, v in layouts.items()]
    # An open Godot editor watches the atlas and can import it during PNG encoding.
    with TemporaryDirectory(prefix=".lighting-", dir=OUT) as directory:
        stage = Path(directory)
        atlas.save(stage / "windows.png", optimize=True)
        (stage / "windows.json").write_text("{\n" + ",\n".join(lines) + "\n}\n")
        (stage / "windows.png").replace(OUT / "windows.png")
        (stage / "windows.json").replace(OUT / "windows.json")
    print(f"{len(layouts)} elevations, {len(patches)} layers, atlas {atlas.size}")


if __name__ == "__main__":
    bake()
