"""Bake the island's generated Godot layouts into independently loadable scenes."""
import base64
from collections import defaultdict
from math import floor
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "chunks"
CELL = 1024
OVERHANG = 640  # Also covers the longest (20-module) authored boundary run.
LAYERS = {
    "StreetScenery": ("Objects", 2), "Neighborhoods": ("Objects", 3),
    "CommercialDistricts": ("Objects", 4), "FrontagePaving": ("City", 6),
    "StreetSurfaces": ("City", 7), "CommercialPaving": ("City", 8),
}
REF = re.compile(r'(Ext|Sub)Resource\("([^"]+)"\)')
POSITION = re.compile(r'^position = Vector2\(([^,]+), ([^)]+)\)', re.M)


def write_scene(name, nodes, resources):
    body = "\n\n".join(nodes)
    used = set(REF.findall(body))
    for kind, key in tuple(used):
        if kind == "Sub":
            used.update(REF.findall(resources[kind, key]))
    definitions = [resources[key] for key in sorted(used)]
    content = "\n\n".join(["[gd_scene format=4]", *definitions, body]) + "\n"
    path = DEST / (name + ".tscn")
    if not path.exists() or path.read_text() != content:
        path.write_text(content)


def sections(layout, resources):
    source = (ROOT / (layout + ".tscn")).read_text()
    source = REF.sub(lambda m: f'{m[1]}Resource("{layout}_{m[2]}")', source)
    for section in re.split(r'\n(?=\[)', source):
        section = section.strip()
        header = section.split("\n", 1)[0]
        if header.startswith(("[ext_resource ", "[sub_resource ")):
            key = re.search(r' id="([^"]+)"', header)[1]
            ident = layout + "_" + key
            kind = "Ext" if header.startswith("[ext") else "Sub"
            resources[kind, ident] = section.replace(f' id="{key}"', f' id="{ident}"', 1)
        elif header.startswith("[node "):
            name = re.search(r' name="([^"]+)"', header)[1]
            parent = re.search(r' parent="([^"]+)"', header)
            yield name, parent[1] if parent else None, section


def reparent(section, target):
    header, _, properties = section.partition("\n")
    if ' parent="' in header:
        header = re.sub(r' parent="[^"]+"', f' parent="{target}"', header, count=1)
    else:
        header = header[:-1] + f' parent="{target}"]'
    return (header + "\n" + properties).rstrip()


def ground_cell(section):
    if 'type="Polygon2D"' in section.split("\n", 1)[0]:
        points = re.search(r'^polygon = PackedVector2Array\(([^)]*)\)', section, re.M)[1]
        values = list(map(float, points.split(",")))
        xs, ys = values[::2], values[1::2]
    else:
        x, y = map(float, POSITION.search(section).groups())
        data = re.search(r'tile_map_data = PackedByteArray\("([^"]+)"\)', section)[1]
        tiles = list(struct.iter_unpack("<hh8x", base64.b64decode(data)[2:]))
        if not tiles:
            return None
        xs = [x + (col + edge) * 32 for col, _ in tiles for edge in (0, 1)]
        ys = [y + (row + edge) * 32 for _, row in tiles for edge in (0, 1)]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cx, cy = floor((x0 + x1) / (2 * CELL)), floor((y0 + y1) / (2 * CELL))
    # Long strips are indexed in every cell they cross and instantiated only once.
    if (x0 >= cx*CELL - OVERHANG and x1 <= (cx+1)*CELL + OVERHANG
            and y0 >= cy*CELL - OVERHANG and y1 <= (cy+1)*CELL + OVERHANG):
        return cx, cy, 1, 1
    left, top = floor(x0 / CELL), floor(y0 / CELL)
    return left, top, floor(x1 / CELL) - left + 1, floor(y1 / CELL) - top + 1


def bake():
    DEST.mkdir(exist_ok=True)
    resources, chunks = {}, defaultdict(lambda: defaultdict(list))
    skeleton, paints = [], set()
    orders = defaultdict(int)

    def collect(layout, root, ground):
        owners = {}
        for name, parent, section in sections(layout, resources):
            if parent is None:
                section = reparent(section, root.rpartition("/")[0] or ".")
                if root in LAYERS:
                    parent_name, index = LAYERS[root]
                    section += f'\nmetadata/mount_parent = &"{parent_name}"\nmetadata/mount_index = {index}'
                skeleton.append(section)
                continue
            target = root if parent == "." else root + "/" + parent
            header = section.split("\n", 1)[0]
            if name == "SurfaceJoins" and 'instance=' in header:
                nested = "CommercialSurfaceJoins" if layout == "CommercialPaving" else "SurfaceJoins"
                collect(nested, target + "/" + name, ground)
                continue
            if 'type="Node2D"' in header:
                skeleton.append(reparent(section, target))
                continue
            if not ground and "/" in parent:
                # Child property overrides and attached instances travel with their owner.
                district, relative = parent.split("/", 1)
                cell = owners[parent.split("/")[0] + "/" + relative.split("/")[0]]
                batch = root + "/" + district
                if cell is None:
                    skeleton.append(reparent(section, target))
                else:
                    chunks[cell][batch].append((relative, section))
                continue
            if ground:
                cell = ground_cell(section)
            else:
                x, y = map(float, POSITION.search(section).groups())
                cell = (floor(x / CELL), floor(y / CELL), 1, 1)
            # Drivable yard vehicles can permanently leave their authored bay.
            if "metadata/road_point =" in section:
                cell = None
            owners[parent + "/" + name] = cell
            section += f'\nmetadata/placement_order = {orders[target]}'
            orders[target] += 1
            if cell is None:
                skeleton.append(reparent(section, target))
            else:
                paint = re.search(r'metadata/facade_paint = SubResource\("([^"]+)"\)', section)
                if paint:
                    paints.add(paint[1])
                    section = section.replace(paint[0], f'metadata/paint_key = &"{paint[1]}"')
                chunks[cell][target].append(("", section))

    for layer, (parent, _) in LAYERS.items():
        collect(layer, layer, parent == "City")

    resources["Ext", "stream"] = '[ext_resource type="Script" path="res://world/main_island/scenery_chunks.gd" id="stream"]'
    root = ('[node name="SceneryChunks" type="Node"]\nscript = ExtResource("stream")'
            f'\nmetadata/cell_size = {CELL}\nmetadata/overhang = {OVERHANG}')
    root += "\nmetadata/paints = {" + ", ".join(f'&"{p}": SubResource("{p}")' for p in sorted(paints)) + "}"
    index = [root, *skeleton]
    names = set()
    for (x, y, width, height), batches in sorted(chunks.items()):
        name = f"cell_{x}_{y}_{width}_{height}"
        names.add(name)
        index.append(f'[node name="{name}" parent="." instance_placeholder="res://world/main_island/chunks/{name}.tscn"]')
        nodes = ['[node name="Cell" type="Node"]']
        for i, (target, entries) in enumerate(batches.items()):
            batch = f"Batch{i}"
            nodes.append(f'[node name="{batch}" type="Node" parent="."]\nmetadata/target = NodePath("{LAYERS[target.split("/")[0]][0]}/{target}")')
            for relative, section in entries:
                nodes.append(reparent(section, batch + ("/" + relative if relative else "")))
        write_scene(name, nodes, resources)
    write_scene("SceneryChunks", index, resources)
    for file in DEST.glob("cell_*_*.tscn"):
        if file.stem not in names:
            file.unlink()


if __name__ == "__main__":
    bake()
