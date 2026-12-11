"""Bake the island's generated Godot layouts into independently loadable scenes."""
import base64
from collections import defaultdict
from functools import lru_cache
import json
from math import floor
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from build_map_places import bake_places

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "chunks"
CELL = 1024
CORE_BATCH_SIZE = 256
OVERHANG = 640  # Also covers the longest (20-module) authored boundary run.
LAYERS = {
    "StreetScenery": ("Objects", 2), "Neighborhoods": ("Objects", 3),
    "CommercialDistricts": ("Objects", 4), "FrontagePaving": ("City", 6),
    "StreetSurfaces": ("City", 7), "CommercialPaving": ("City", 8),
    "IslandMeadows": ("Objects", 5), "TrafficSignals": ("Objects", 6),
    "StreetWear": ("Objects", 7),
}
REF = re.compile(r'(Ext|Sub)Resource\("([^"]+)"\)')
CONTACT_TYPE = re.compile(r'type="(?:[^"]*Body2D|Area2D|CollisionShape2D|CollisionPolygon2D|TileMapLayer|TileMap|Script)"')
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


def ground_bounds(section):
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
    return min(xs), min(ys), max(xs), max(ys)


def ground_cell(bounds):
    if bounds is None:
        return None
    x0, y0, x1, y1 = bounds
    cx, cy = floor((x0 + x1) / (2 * CELL)), floor((y0 + y1) / (2 * CELL))
    # Long strips are indexed in every cell they cross and instantiated only once.
    if (x0 >= cx*CELL - OVERHANG and x1 <= (cx+1)*CELL + OVERHANG
            and y0 >= cy*CELL - OVERHANG and y1 <= (cy+1)*CELL + OVERHANG):
        return cx, cy, 1, 1
    left, top = floor(x0 / CELL), floor(y0 / CELL)
    return left, top, floor(x1 / CELL) - left + 1, floor(y1 / CELL) - top + 1


@lru_cache(None)
def needs_physics(path):
    # Scripts may create contacts or interaction areas in _ready. Keep unknown
    # scripted props with the physical scene, including inherited attachments.
    text = (ROOT.parents[1] / path.removeprefix("res://")).read_text()
    if CONTACT_TYPE.search(text):
        return True
    return any(needs_physics(dep) for dep in
               re.findall(r'ext_resource type="PackedScene"[^\n]*?path="([^"]+)"', text))


def measure_placements():
    project = ROOT.parents[1]
    layers = [name for name, (parent, _) in LAYERS.items() if parent == "Objects"]
    with tempfile.TemporaryDirectory() as directory:
        result = Path(directory) / "bounds.json"
        subprocess.run([os.environ.get("GODOT", "godot"), "--headless", "--path", str(project),
                        "--script", "res://art_tools/bake_scenery_bounds.gd", "--", str(result), *layers],
                       check=True)
        return json.loads(result.read_text())


def priority_batches(batches, resources, placements):
    core, detail = defaultdict(list), defaultdict(list)
    bounds = {}
    detail_coverage = None
    for target, rows in batches.items():
        ground = LAYERS[target.split("/")[0]][0] == "City"
        owners = {}
        # A nested override can add a physics scene to otherwise decorative art.
        extended = {parent.split("/")[0] for parent, row in rows
                    if parent and ("instance=" in row.split("\n", 1)[0] or CONTACT_TYPE.search(row)
                                   or "\nscript =" in row)}
        for relative, section in rows:
            if not relative:
                header = section.split("\n", 1)[0]
                name = re.search(r' name="([^"]+)"', header)[1]
                if ground:
                    # Boundary ribbons overlay the finished road and pavement.
                    critical = "SurfaceJoins" not in target.split("/")
                else:
                    instance = re.search(r'instance=ExtResource\("([^"]+)"\)', header)
                    critical = name in extended or not instance or needs_physics(
                        re.search(r' path="([^"]+)"', resources["Ext", instance[1]])[1])
                if target == "StreetWear" and 'type="Sprite2D"' in header:
                    critical = False
                key = (target,)
                box = ground_bounds(section) if ground else placements[f"{target}/{name}"]
                if critical:
                    if not ground:
                        l, t, r, b = box
                        section += f'\nmetadata/placement_bounds = Rect2({l}, {t}, {r-l}, {b-t})'
                    key = (target, floor((box[0]+box[2])/(2*CORE_BATCH_SIZE)),
                           floor((box[1]+box[3])/(2*CORE_BATCH_SIZE)))
                    old = bounds.get(key, box)
                    bounds[key] = (min(old[0], box[0]), min(old[1], box[1]),
                                   max(old[2], box[2]), max(old[3], box[3]))
                elif detail_coverage is None:
                    detail_coverage = box
                else:
                    left, top, right, bottom = detail_coverage
                    detail_coverage = (min(left, box[0]), min(top, box[1]),
                                       max(right, box[2]), max(bottom, box[3]))
                owners[name] = (core if critical else detail, key)
            else:
                name = relative.split("/", 1)[0]
            output, key = owners[name]
            output[key].append((relative, section))
    return core, detail, bounds, detail_coverage


def defer_plain_instances(groups):
    # Keep nested overrides and custom properties on their original PackedScene.
    # An off-tree marker needs neither a canvas item nor the full prop subtree.
    for entries in groups.values():
        parents = {relative.split("/")[0] for relative, _ in entries if relative}
        for i, (relative, section) in enumerate(entries):
            header, _, properties = section.partition("\n")
            instance = re.search(r' instance=(ExtResource\("[^"]+"\))\]$', header)
            if relative or not instance or not POSITION.search(properties) or not re.fullmatch(
                    r'\[node name="[^"]+" parent="[^"]+"', header[:instance.start()]):
                continue
            if re.search(r' name="([^"]+)"', header)[1] in parents:
                continue
            if all(line.startswith(("position = ", "metadata/")) for line in properties.splitlines()):
                marker = header[:instance.start()] + ' type="Node"]'
                properties = re.sub(r'^position = ', 'metadata/placement_position = ', properties, flags=re.M)
                entries[i] = ("", f"{marker}\n{properties}\nmetadata/core_instance = {instance[1]}")


def bake():
    placements = measure_placements()
    bake_places()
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
                cell = ground_cell(ground_bounds(section))
            else:
                x, y = map(float, POSITION.search(section).groups())
                cx, cy = floor(x / CELL), floor(y / CELL)
                cell = (cx, cy, 1, 1)
                bounds = placements.get(f"{target}/{name}")
                if bounds:
                    left, top, right, bottom = bounds
                    if (left < cx*CELL-OVERHANG or right > (cx+1)*CELL+OVERHANG
                            or top < cy*CELL-OVERHANG or bottom > (cy+1)*CELL+OVERHANG):
                        cell = ground_cell(bounds)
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
    core_paths = []
    core_areas = []
    detail_areas = []
    for (x, y, width, height), batches in sorted(chunks.items()):
        coords = f"{x}_{y}_{width}_{height}"
        core, detail, bounds, detail_coverage = priority_batches(batches, resources, placements)
        if detail_coverage:
            left, top, right, bottom = detail_coverage
            detail_areas.append(f'"{coords}": Rect2({left}, {top}, {right-left}, {bottom-top})')
        defer_plain_instances(core)
        if bounds:
            left = min(b[0] for b in bounds.values())
            top = min(b[1] for b in bounds.values())
            right = max(b[2] for b in bounds.values())
            bottom = max(b[3] for b in bounds.values())
            core_areas.append(f'"{coords}": Rect2({left}, {top}, {right-left}, {bottom-top})')
        for phase, groups in (("core", core), ("detail", detail)):
            if not groups:
                continue
            # Preserve the existing filename for single-phase regions.
            name = ("detail_" if phase == "detail" and core else "cell_") + coords
            names.add(name)
            path = f"res://world/main_island/chunks/{name}.tscn"
            if phase == "core":
                resources["Ext", name] = f'[ext_resource type="PackedScene" path="{path}" id="{name}"]'
                core_paths.append(f'"{coords}": ExtResource("{name}")')
            else:
                index.append(f'[node name="Detail_{coords}" parent="." instance_placeholder="{path}"]')
            nodes = ['[node name="Cell" type="Node"]']
            for i, (key, entries) in enumerate(groups.items()):
                target = key[0]
                batch = f"Batch{i}"
                nodes.append(f'[node name="{batch}" type="Node" parent="."]\nmetadata/target = NodePath("{LAYERS[target.split("/")[0]][0]}/{target}")')
                if phase == "core":
                    left, top, right, bottom = bounds[key]
                    nodes[-1] += f'\nmetadata/coverage = Rect2({left}, {top}, {right-left}, {bottom-top})'
                for relative, section in entries:
                    nodes.append(reparent(section, batch + ("/" + relative if relative else "")))
            write_scene(name, nodes, resources)
    index[0] += "\nmetadata/core_scenes = {" + ", ".join(core_paths) + "}"
    index[0] += "\nmetadata/core_areas = {" + ", ".join(core_areas) + "}"
    index[0] += "\nmetadata/detail_areas = {" + ", ".join(detail_areas) + "}"
    write_scene("SceneryChunks", index, resources)
    for pattern in ("cell_*.tscn", "detail_*.tscn"):
        for file in DEST.glob(pattern):
            if file.stem not in names:
                file.unlink()


if __name__ == "__main__":
    bake()
