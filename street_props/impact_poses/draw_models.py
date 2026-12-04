"""Bake grounded impact poses from the props' original orthographic models."""
from collections import defaultdict
from math import cos, sin, pi
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROPS = HERE.parent
for folder in ("residential", "yard_life", "nightlife", "working_dock", "beach_sports", "bridge", "service"):
    sys.path.insert(0, str(PROPS / folder))
import draw_beach_sports as sports
import draw_beach as beach
import draw_nightlife as night
import draw_residential as home
import draw_working_dock as dock
from importlib.util import module_from_spec, spec_from_file_location


def source(folder, filename):
    spec = spec_from_file_location(folder + "_impact_source", PROPS / folder / filename)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


yard = source("yard_life", "draw_props.py")
service = source("service", "draw_service.py")
bridge = source("bridge", "draw_props.py")
from parked_vehicles import trailer
from draw_traffic import Model, render, turn, HEADINGS

SIZE = 320
ORIGIN = SIZE // 2
STEPS = 6
MODELS = {
    "CommercialDumpster": service.dumpster, "PaddleboardRack": sports.rental_rack,
    "FishCleaningTable": dock.cleaning_table, "EmptyBoatTrailer": trailer,
    "LifeguardChair": sports.chair,
    "FoldingPatioChair": home.garden_chair, "FoldingLounger": beach.lounger,
    "HandTruck": service.hand_truck, "DrinkCrates": service.crate_stack,
    "CafecitoCart": night.coffee_cart, "OpenCafeTable": night.patio, "PatioTable": night.patio,
    "RescueFlag": beach.rescue_flag, "FishingRodBucket": bridge.rod_bucket,
    "BeachGearWagon": sports.wagon, "RescueBoard": sports.rescue_board,
    "VolleyballNet": sports.net_and_posts, "BaitBucket": dock.bait_bucket,
    "PortableCooler": dock.cooler, "CrabPot": dock.crab_pot,
    "StackedCrabPots": dock.stacked_pots,
}
WORKTOPS = ("PottingBench", "RepairWorkbench", "NarrowRinseSink", "FishCleaningTable")
YARD = ("KettleGrill", "LowToolCabinet", "LowKayakRack", "PaddleStand", "CarportHoop",
        *WORKTOPS[:3], "FoldingDryingRack", "ShortClothesline", "LaundryBasket", "FamilyPatioTable",
        "SeedlingFlat", "GardenWheelbarrow", "OpenSoilSack", "ChildTricycle", "UprightSpareTire")


def material_group(name, index, label, x, y, z, model):
    """Separate complete manufactured parts before the camera projects or occludes them."""
    if name == "CommercialDumpster" and label >= 2:
        return 1 if x < 0 else 2
    if name == "KettleGrill" and label >= 3:
        return 1
    if name == "LowToolCabinet" and 1 <= label <= 3:
        return label
    if name == "LowKayakRack" and label:
        return 1
    if name == "PaddleStand" and label >= 2:
        return label-1
    if name == "PaddleboardRack":
        if 0 < label < 7 or label == -1:
            return 1 + int(x > -7) + int(x > 7)
        if label == 0 and x < -23 and z > 14:
            return 4
    if name == "PottingBench" and label >= 3:
        return label-2
    if name == "RepairWorkbench" and label >= 3:
        return 1
    if name == "NarrowRinseSink" and label == 3:
        return 1
    if name == "FishCleaningTable" and z > 30:
        return 1
    if name == "LifeguardChair" and y > 12 and z < 34:
        return 1
    if name == "CarportHoop" and label == 0:
        return 1
    if name == "CafecitoCart" and 35 < z < 51 and abs(x) < 20:
        return 1 if x < -4 else (2 if x < 7 else 3)
    if name in ("OpenCafeTable", "PatioTable"):
        if abs(x) > 17 and z < 32:
            return 1 if x < 0 else 2
        if z > 32:
            return -1 if name == "OpenCafeTable" else 3
        if label > 0 and z >= 26 and abs(x) > 3:
            return 4 if x < 0 else 5
    if name == "DrinkCrates":
        if label == 0:
            return 2 + round((x+8)/8) * 2 + int(y > 0)
        return int(label == 2)
    if name == "StackedCrabPots":
        return int(index >= len(model.faces)//2)
    if name == "FishingRodBucket" and z > 18.35:
        return 1 if x < 0 else 2
    if name == "PortableCooler" and (label == 1 or label < 0):
        return 1
    if name == "FamilyPatioTable" and label == 3:
        return 1
    if name == "LaundryBasket" and label in (1, 2) and abs(x) < 9:
        return 1
    if name == "UprightSpareTire" and label == len(model.part_inks)-1:
        return 1  # Wooden chock stays at the parked position.
    if name == "SeedlingFlat" and z >= 3.35:
        return 1 + max(0, min(2, round((x+7)/7))) + 3*int(y > 0)
    if name == "BeachGearWagon" and label in (2, 3):
        return label-1
    return 0


def grouped(name):
    if name in YARD:
        model = Model()
        yard.DESIGNS[name][0](model)
    else:
        model = MODELS[name]()
    groups = defaultdict(Model)
    for i, (points, mat) in enumerate(model.faces):
        label = model.part_ids.get(i, 0)
        x, y, z = (sum(p[k] for p in points)/len(points) for k in range(3))
        key = material_group(name, i, label, x, y, z, model)
        if key < 0:
            continue
        part = groups[key]
        part.part_inks = model.part_inks
        part.part_ids[len(part.faces)] = label
        part.faces.append((points, mat))
    return groups


def rotate_part(name, k, points, facing, side, t):
    if name == "VolleyballNet":
        def net(p):
            x,y,z=p
            left = max(0,min(1,(69-x)/138))
            weight = left if side < 0 else 1-left
            progress = t*weight + ((1-weight) if abs(side)==2 else 0)
            a = 1.54*progress
            return turn((x, y+sin(a)*z, z*cos(a)), facing)
        return {p:net(p) for p in points}
    if name in WORKTOPS:
        # The loose fittings come off before the loaded frame gives way.
        t = min(1,t/0.4) if k else max(0,(t-0.4)/0.6)
    fixed = (name == "UprightSpareTire" and k == 1)
    coords = {}
    for p in points:
        x,y,z = p
        # Fold each chair back about its seat hinge before it comes to rest.
        if name in ("FoldingPatioChair","FoldingLounger") and z > 13 and y < -5:
            a = 0.95*max(0,(t-0.4)/0.6)
            y,z = -5+(y+5)*cos(a)+(z-13)*sin(a), 13-(y+5)*sin(a)+(z-13)*cos(a)
        if name == "ChildTricycle" and z > 16 and x < -5:
            y += (z-16)*0.45*t
        coords[p] = turn((x,y,z),facing)
    values = coords.values()
    cx,cy,cz = [(min(p[i] for p in values)+max(p[i] for p in values))/2 for i in range(3)]
    roll = 1.52
    if name in ("RescueBoard","EmptyBoatTrailer") or (name == "LowKayakRack" and k):
        roll = 0.05
    if name == "LaundryBasket" and k == 0:
        roll = 2.9
    if name in ("CrabPot","StackedCrabPots"):
        roll = 3.12 if k == 0 else 4.68
    if name == "UprightSpareTire" and k == 0:
        # Lay the axle vertical at rest in each of the four source headings.
        def tire(p):
            x,y,z=p
            a=t*pi/2
            spin=t*2*pi
            u,v=x*cos(spin)+(z-9)*sin(spin),-x*sin(spin)+(z-9)*cos(spin)
            return turn((u,y*cos(a)+v*sin(a),-y*sin(a)+v*cos(a)),facing)
        rotated={p:tire(p) for p in points}
    else:
        tip = min(1,t/0.4) if name in ("FoldingPatioChair","FoldingLounger") else t
        a = side * roll * tip
        if k and name in ("OpenCafeTable","PatioTable"): a *= (-0.86 if k==1 else 0.82)
        # Cant into camera depth as well as sideways, giving each fallen object a visible top.
        ux,uy=0.91,0.414608
        if name in ("ShortClothesline", "FoldingDryingRack", "FoldingPatioChair", "FoldingLounger"):
            ux,uy,_ = turn((0,1,0),facing)
        rotated={}
        for p,(x,y,z) in coords.items():
            along=(x-cx)*ux+(y-cy)*uy
            across=-(x-cx)*uy+(y-cy)*ux
            u=along*cos(a)+(z-cz)*sin(a)
            rotated[p]=(cx+u*ux-across*uy,cy+u*uy+across*ux,-along*sin(a)+(z-cz)*cos(a))
    floor=min(p[2] for p in rotated.values())
    initial_floor=min(p[2] for p in coords.values())
    hop=(4 if not k else 9)*sin(t*pi)
    drift=(0 if not k else 8+4*k)*t
    spread=(0 if not k else (1 if k%2 else -1)*(5+3*k))*t
    if name == "UprightSpareTire" and not k: drift=30*t
    return coords if fixed else {p:(x+side*drift,y+spread,z-floor+initial_floor*(1-t)+hop)
                                 for p,(x,y,z) in rotated.items()}


def render_pose(name, groups, facing, side, t):
    full = Model()
    for k,part in groups.items():
        points = {tuple(p) for face,_ in part.faces for p in face}
        pose = rotate_part(name,k,points,facing,side,t)
        full.part_inks = part.part_inks
        for i,(face,mat) in enumerate(part.faces):
            full.part_ids[len(full.faces)] = part.part_ids[i]
            full.faces.append(([pose[tuple(p)] for p in face],mat))
    art,shadow,_ = render(full,(1,0),(SIZE,SIZE),(ORIGIN,ORIGIN),ink="#54594f")
    shadow.alpha_composite(art)
    if name in ("OpenSoilSack","BaitBucket") and t > 0.25:
        dirt = ImageDraw.Draw(shadow)
        for i in range(12):
            x=ORIGIN+round(side*(9+i*1.2)*t)
            y=ORIGIN+round((i*7%11-4)*t)
            r=max(1,round((5-i*0.3)*t))
            dirt.ellipse((x-r,y-r//2,x+r,y+r//2+1),fill=("#796048","#937556","#715a43")[i%3])
    if name == "RescueFlag" and t > 0:
        ImageDraw.Draw(shadow).polygon([(ORIGIN-1,ORIGIN+1),(ORIGIN-1,ORIGIN-3),
                                        (ORIGIN,ORIGIN-4),(ORIGIN+1,ORIGIN)], fill="#937658")
    return shadow


def save_grid(name, rows):
    # Keep the impact anchor at the centre after cropping native transparencies.
    bounds=[im.getbbox() for row in rows for im in row if im.getbbox()]
    w=max(max(ORIGIN-b[0],b[2]-ORIGIN) for b in bounds)+1
    h=max(max(ORIGIN-b[1],b[3]-ORIGIN) for b in bounds)+1
    atlas=Image.new("RGBA",(2*w*STEPS,2*h*len(rows)))
    for j,row in enumerate(rows):
        for i,im in enumerate(row):
            atlas.paste(im.crop((ORIGIN-w,ORIGIN-h,ORIGIN+w,ORIGIN+h)),(i*2*w,j*2*h))
    atlas.save(HERE/(name+".png"),optimize=True)


def bake(name):
    parts=grouped(name)
    directions=(-1,1,-2,2) if name=="VolleyballNet" else (-1,1)
    headings = HEADINGS
    if name == "LifeguardChair":
        headings = (*HEADINGS, *((c*cos(pi/6)-s*sin(pi/6),s*cos(pi/6)+c*sin(pi/6)) for c,s in HEADINGS))
    rows=[[render_pose(name,parts,face,side,i/(STEPS-1)) for i in range(STEPS)]
          for face in headings for side in directions]
    save_grid(name,rows)


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(5) as pool:
        pool.map(bake, sys.argv[1:] or list(MODELS)+list(YARD))
