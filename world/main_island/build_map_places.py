"""Bake functional entrances into the chart independently of scenery streaming."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Art keys also identify a category when its shops have different facade designs.
BUILDINGS = {
    "cart": "corner_mart bay_pantry fresh_supermarket produce_market citrus_market gas_station",
    "burger": "gull_burger red_roost", "cutlery": "diner tide_terrace",
    "coffee": "walkup_coffee palm_press", "bread": "cuban_bakery", "bottle": "marlin_liquors",
    "shirt": "palm_arcade dayshift reworn sport_flagship", "handbag": "terrace_mall",
    "scissors": "coastal_barbershop luma_salon",
    "monitor": "phase_electronics", "phone": "coral_corner", "gun": "ridge_arms",
    "spray": "auto_repair", "wrench": "apex_customs", "key": "coast_motors",
    "bank": "city_bank bay_exchange cove_savings", "gem": "shell_gallery taven magpie_silver morrow_trinkets orla_gold", "pawn": "brass_ball_pawn",
    "contact": "side_b_records", "gym": "upstairs_gym",
    "target": "headland_range", "beer": "ibis_club sloop_tavern",
    "eight": "eight_ball", "golf": "heron_putt", "arcade": "pixel_pier", "badge": "county_sheriff",
    "medical": "bayview_hospital community_clinic palm_rx", "fire": "fire_rescue_station",
}
# Chinese map names keyed by the actual tenant and authored street or district.
SHOP_NAMES = {
    "corner_mart": "阳光便利店", "bay_pantry": "海湾杂货铺", "fresh_supermarket": "鲜选超市",
    "produce_market": "果园生鲜市场", "citrus_market": "柑橘市场",
    "gull_burger": "海鸥汉堡", "red_roost": "红公鸡炸鸡",
    "diner": "黑麦煎蛋餐厅", "tide_terrace": "潮汐露台餐厅",
    "walkup_coffee": "铜杯咖啡馆", "palm_press": "棕榈手冲咖啡馆",
    "cuban_bakery": "麦芯面包坊", "marlin_liquors": "旗鱼酒行",
    "palm_arcade": "针脚服饰", "dayshift": "白班工装", "reworn": "再穿二手衣店",
    "sport_flagship": "领跑运动旗舰店", "terrace_mall": "飘窗精品店",
    "coastal_barbershop": "港口理发店", "luma_salon": "露玛美容沙龙",
    "phase_electronics": "相位电子商行", "coral_corner": "咔嗒手机店", "ridge_arms": "山脊枪店",
    "auto_repair": "焕彩汽修", "apex_customs": "巅峰汽车改装", "coast_motors": "海岸车行",
    "city_bank": "城市银行", "bay_exchange": "海湾汇兑银行", "cove_savings": "海湾储蓄银行",
    "shell_gallery": "珠母贝珠宝店", "taven": "塔文古董珠宝与名表店", "orla_gold": "欧拉社区金饰店", "morrow_trinkets": "莫罗二手首饰铺", "magpie_silver": "喜鹊二手银饰店", "brass_ball_pawn": "铜球典当行",
    "side_b_records": "反面唱片行", "upstairs_gym": "熔炉健身房", "headland_range": "岬角射击场",
    "ibis_club": "朱鹭俱乐部", "sloop_tavern": "单桅帆船酒馆", "eight_ball": "黑八台球厅",
    "heron_putt": "苍鹭迷你高尔夫", "pixel_pier": "像素码头街机厅",
    "palm_rx": "棕榈药房", "community_clinic": "社区诊所",
    "county_sheriff": "县警分局", "bayview_hospital": "海景医院", "fire_rescue_station": "消防救援站",
}
AREA_NAMES = {
    "AtlanticStrand": "大西洋海滨", "BayGardens": "海湾花园", "BayTerrace": "海湾台地",
    "BeachHighStreet": "海滩大街", "BeachStreet": "海滩街", "BluffLane": "海崖巷",
    "CapeRetailWalk": "海角商业步行街", "CentralAvenue": "中央大道",
    "CitrusRoad": "柑橘路", "CivicRoad": "市政路", "CollegeDrive": "学院路",
    "DuneCoffeeCourt": "沙丘咖啡庭院", "EsplanadeCoffee": "海滨长廊咖啡区",
    "EsplanadeDining": "海滨长廊餐饮区", "ExchangeAvenue": "交易大道", "ExchangeStreet": "交易街",
    "FamilyBeachBakery": "亲子海滩面包坊", "HarborRoad": "港湾路",
    "HeadlandExchange": "岬角金融区", "HeadlandRoad": "岬角路", "Highway": "环岛公路",
    "InletRoad": "海口路", "LagoonRoad": "潟湖路", "MarketCross": "集市横街",
    "MarketHighStreet": "集市大街", "MarshRoad": "沼泽路", "NorthGardens": "北苑",
    "OldMarket": "老集市", "PalmBeachLane": "棕榈海滩巷", "ReedLane": "芦苇巷",
    "RetailCross": "商业横街", "RidgeRoad": "山脊路", "SaltmeadowRoad": "盐草甸路",
    "SlipwayRow": "船台街", "SouthBankRoad": "南岸路", "SouthMarketStreet": "南集市街",
    "SouthShellWalk": "南贝壳步道", "StrandRoad": "海滨路", "WindwardRoad": "迎风路",
}
UNMARKED_BUILDINGS = {"wave_garage", "hardware_flats"}
CATEGORY = {folder: icon for icon, folders in BUILDINGS.items() for folder in folders.split()}
RESOURCE = re.compile(r'^\[ext_resource type="PackedScene" [^\n]*path="res://([^"]+)" id="([^"]+)"', re.M)
NODE = re.compile(r'^\[node name="([^"]+)"([^\n]*)\]\n([^\[]*)', re.M)
POSITION = re.compile(r'^position = Vector2\(([^,]+),\s*([^)]+)\)', re.M)
INSTANCE = re.compile(r'instance=ExtResource\("([^"]+)"\)')


def shop_name(path, symbol):
    scene = Path(path)
    building = scene.parent.name
    if scene.stem == "ConchaBakeryFront":
        return "贝壳面包坊"
    if building == "gas_station":
        return "日照加油站" if symbol == "pump" else "日照便利店"
    return SHOP_NAMES[building]


def branch_addresses(entries):
    addresses = [area for _, _, _, _, area in entries]
    branches = defaultdict(list)
    for i, (_, _, _, name, area) in enumerate(entries):
        branches[name, area].append(i)
    for (_, area), group in branches.items():
        if len(group) == 1:
            continue
        # Label twins on one street by their actual relative positions.
        xs, ys = zip(*[entries[i][:2] for i in group])
        axis = 0 if max(xs) - min(xs) >= max(ys) - min(ys) else 1
        ends = ("西段", "东段") if axis == 0 else ("北段", "南段")
        for rank, i in enumerate(sorted(group, key=lambda index: entries[index][axis])):
            suffix = ends[rank] if len(group) == 2 else f"{rank + 1}号店"
            addresses[i] = f"{area} · {suffix}"
    return addresses


def position(properties):
    match = POSITION.search(properties)
    return tuple(map(float, match.groups())) if match else (0, 0)


@lru_cache(None)
def entrances(path):
    building = Path(path).parent.name
    if building in UNMARKED_BUILDINGS:
        return {}
    kind = CATEGORY.get(building)
    scene = (ROOT / path).read_text()
    doors = {key for resource, key in RESOURCE.findall(scene) if "/entrance/" in resource}
    points = {}
    for name, header, properties in NODE.findall(scene):
        instance = INSTANCE.search(header)
        if instance and instance[1] in doors:
            if not kind:
                raise ValueError(f"Missing map icon for {path}")
            points.setdefault(kind, position(properties))
        elif kind == "spray" and name == "RollerDoor":
            points[kind] = position(properties)
        elif (name == "MarketEntry" and kind == "cart") or (name == "BayDoor1" and kind == "fire"):
            points[kind] = position(properties)
        elif building == "gas_station" and name == "Island1":
            points["pump"] = position(properties)
    return points


def bake_places():
    from_art = (ROOT / "ui/minimap/art/place_icons.txt").read_text().strip().split("\n\n")
    headers = [block.splitlines()[0].split() for block in from_art]
    symbols = [header[0] for header in headers]
    groups = ", ".join(json.dumps(header[3], ensure_ascii=False) for header in headers)
    labels = ", ".join(json.dumps(header[4], ensure_ascii=False) for header in headers)
    entries = []
    for layer in ("CommercialDistricts", "Neighborhoods"):
        scene = (HERE / f"{layer}.tscn").read_text()
        resources = {key: path for path, key in RESOURCE.findall(scene) if path.startswith("buildings/")}
        origins = {".": (0, 0)}
        for name, header, properties in NODE.findall(scene):
            parent = re.search(r'parent="([^"]+)"', header)
            if not parent:
                continue
            x, y = position(properties)
            px, py = origins[parent[1]]
            x, y = x + px, y + py
            origins[name if parent[1] == "." else parent[1] + "/" + name] = (x, y)
            instance = INSTANCE.search(header)
            if instance and instance[1] in resources:
                path = resources[instance[1]]
                for symbol, (dx, dy) in entrances(path).items():
                    area = AREA_NAMES[parent[1].split("/")[0]]
                    entries.append((x + dx, y + dy, symbols.index(symbol), shop_name(path, symbol), area))
    rows = [f"    {x:g}, {y:g}, {tile}" for x, y, tile, _, _ in entries]
    names = ", ".join(json.dumps(entry[3], ensure_ascii=False) for entry in entries)
    addresses = ", ".join(json.dumps(area, ensure_ascii=False) for area in branch_addresses(entries))
    output = HERE / "map_places.tres"
    content = ('[gd_resource type="Resource" format=3]\n\n'
               '[ext_resource type="Script" path="res://ui/minimap/map_places.gd" id="places"]\n\n'
               '[resource]\nscript = ExtResource("places")\n'
               f'icon_groups = PackedStringArray({groups})\nicon_labels = PackedStringArray({labels})\n'
               f'place_names = PackedStringArray({names})\nplace_areas = PackedStringArray({addresses})\n'
               'locations = PackedVector3Array(\n'
               + ",\n".join(rows) + "\n)\n")
    if not output.exists() or output.read_text() != content:
        output.write_text(content)


if __name__ == "__main__":
    bake_places()
