"""Place sidewalk signals and traffic stop lines around surveyed zebra crossings."""
import json
from math import dist
from pathlib import Path

from shapely.geometry import LineString

from island_blocks import CROSSINGS, SIDEWALK_CROSSINGS, HIGHWAY_WIDTH, STREETS, ORIGINS

ROOT = Path(__file__).resolve().parent
# Junction survey and the zebra served by its pedestrian light.
SITES = {
    (296,729): "HarborMarket", (296,775): "MarketCross", (359,775): "HarborRoad",
    (623,648): "CivicRoad", (623,620): "RetailCross", (655,620): "TerraceStreet",
    (623,577): "LibraryAvenue", (623,546): "NorthGardens", (765,448): "GroveLane",
    (857,448): "CapeRoad", (918,313): "StrandRoad", (918,270): "RidgeRoad",
    (1009,313): "BathhouseLane",
}
CENTERS = {((x-650)*32,(y-480)*32): name for (x,y),name in SITES.items()}
DOWNTOWN = {"RetailCross", "TerraceStreet", "LibraryAvenue", "CivicRoad"}
SIGNAL_CROSSINGS = {
    "HarborMarket": ("MarketCross", (296,737), False),
    "MarketCross": ("Highway", (299,775), True),
    "HarborRoad": ("Highway", (367,775), True),
    "CivicRoad": ("Highway", (623,656), False),
    "RetailCross": ("Highway", (623,628), False),
    "TerraceStreet": ("RetailCross", (657,620), True),
    "LibraryAvenue": ("Highway", (623,574), False),
    "NorthGardens": ("Highway", (623,538.125), False),
    "GroveLane": ("Highway", (773,448), True),
    "CapeRoad": ("Highway", (865,448), True),
    "StrandRoad": ("StrandRoad", (926,313), True),
    "RidgeRoad": ("Highway", (918,262), False),
    "BathhouseLane": ("StrandRoad", (1006.8,313), True),
    "OldMarket": ("HarborRoad", (337,750), True),
}
WIDTHS = {name: width for name,width,_ in STREETS} | {"Highway": HIGHWAY_WIDTH}


def crossings():
    for i,(name,(road,(u,v),horizontal)) in enumerate(SIGNAL_CROSSINGS.items()):
        yield name, road, (round((u-650)*32),round((v-480)*32)), horizontal, WIDTHS[road], (0 if name=="OldMarket" else 3+i*7)


def all_crossings():
    yield from crossings()
    controlled = set(SIGNAL_CROSSINGS.values())
    # Negative IDs identify unsignalized zebras. Positive IDs and zero are
    # the offsets used by the corresponding physical signal heads.
    for i, site in enumerate([*CROSSINGS, *SIDEWALK_CROSSINGS], 1):
        if site in controlled:
            continue
        road, (u,v), horizontal = site
        yield None, road, (round((u-650)*32), round((v-480)*32)), horizontal, WIDTHS[road], -i
    # Hand-fitted ExchangeAvenue tile run and its two warning pads.
    ox,oy = ORIGINS["ExchangeAvenue"]
    yield "ExchangeAvenue", "ExchangeStreet", (ox+7574,oy-6944), True, WIDTHS["ExchangeStreet"], -(len(CROSSINGS)+len(SIDEWALK_CROSSINGS)+1)


def replaces_stop_sign(position):
    return any(dist(position, center) < 155 for center in CENTERS)


def vector(point):
    return f"Vector2({point[0]:.1f}, {point[1]:.1f})"


def bake_signals(data, road_names):
    survey = list(crossings())
    bars = []
    for row,road in zip(data,road_names,strict=True):
        path = LineString(row[0])
        stops = []
        for _,street,(x,y),horizontal,width,offset in survey:
            if road != street:
                continue
            nx,ny = (0,1) if horizontal else (1,0)
            stripe = LineString([(x-nx*width/2,y-ny*width/2),(x+nx*width/2,y+ny*width/2)])
            hit = path.intersection(stripe)
            if not hit.is_empty:
                at = max(1, path.project(hit)-28)
                stops.append((at,offset))
        if stops:
            row.append([])
        for at,offset in sorted(stops):
            stop = path.interpolate(at)
            a,b = path.interpolate(max(0,at-3)),path.interpolate(min(path.length,at+3))
            rx,ry = -(b.y-a.y)/a.distance(b),(b.x-a.x)/a.distance(b)
            inner,curb = row[3]
            if road != "Highway" and abs(inner+curb)>.01:
                inner = curb - WIDTHS[road]/2
            bars.extend((round(stop.x+rx*edge,1),round(stop.y+ry*edge,1)) for edge in (inner+3,curb-3))
            row[4].append([round(stop.x,1),round(stop.y,1),offset])

    nodes, kinds = [], set()
    for name,_,(x,y),horizontal,width,offset in survey:
        tx,ty = (1,0) if horizontal else (0,1)
        nx,ny = ty,tx
        if name == "OldMarket":  # CommercialDistricts owns the original mast.
            continue
        # Keep the foreground curb for east-west streets and the east curb for
        # north-south streets. MarketCross has its mast on the northern sidewalk.
        sign = -1 if name == "MarketCross" else 1
        kind = "ModernSignal" if name in DOWNTOWN else "CurbSignal"
        if name == "MarketCross":
            kind = "MastArmSignal"
        foot = (round(x + sign*nx*(width/2+14) + tx*28),
                round(y + sign*ny*(width/2+14) + ty*28))
        kinds.add(kind)
        mount = "arm_left = true\n" if kind == "ModernSignal" else ""
        suffix = 1 if sign < 0 else 2  # Preserve the retained pole's scene path.
        nodes.append(f'[node name="{name}{suffix}" parent="." instance=ExtResource("{kind}")]\n'
                     f'position = {vector(foot)}\n{mount}signal_offset = {offset}')
    regions = [[key,x,y,32 if horizontal else width,width if horizontal else 32]
               for _,_,(x,y),horizontal,width,key in all_crossings()]
    (ROOT/"signal_crossings.json").write_text(json.dumps(regions,separators=(",",":"))+"\n")
    refs = [f'[ext_resource type="PackedScene" path="res://street_props/traffic/{k}.tscn" id="{k}"]' for k in sorted(kinds)]
    root = '[node name="TrafficSignals" type="Node2D"]\ny_sort_enabled = true'
    (ROOT/'TrafficSignals.tscn').write_text('\n\n'.join(['[gd_scene format=3]',*refs,root,*nodes])+'\n')

    marks = ", ".join(f"{x}, {y}" for x,y in bars)
    (ROOT/"TrafficStopLines.tscn").write_text(
        '[gd_scene format=3]\n\n[ext_resource type="Script" path="res://world/main_island/road_paint.gd" id="paint"]\n\n'
        '[node name="TrafficStopLines" type="Node2D"]\nscript = ExtResource("paint")\n'
        f'stops = PackedVector2Array({marks})\n')
