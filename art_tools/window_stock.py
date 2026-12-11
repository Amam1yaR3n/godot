"""Pack existing native-pixel merchandise into address-specific shop windows."""
from pathlib import Path
import re
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def prop(path, directions=1):
    art = Image.open(ROOT / path).convert("RGBA")
    frame = art.crop((0, 0, art.width // directions, art.height))
    return frame.crop(frame.getbbox())


def goods(name):
    folder = ROOT / "buildings/shop_fittings"
    scene = (folder / "goods" / (name + ".tscn")).read_text()
    region = re.search(r"region_rect = Rect2\(([^)]+)\)", scene)[1]
    x, y, width, height = map(int, region.split(","))
    atlas = Image.open(folder / "fittings.png").convert("RGBA")
    return atlas.crop((x, y, x + width, y + height))


def on_shelf(window, item, left, baseline):
    window.alpha_composite(item, (left, baseline - item.height + 1))


def install_windows(scene, parent, position, frames):
    width, height = frames[0].size
    sheet = Image.new("RGBA", (width * len(frames), height))
    for i, frame in enumerate(frames):
        assert frame.size == (width, height)
        sheet.paste(frame, (i * width, 0))
    sheet.save(scene.with_name("window_stock.png"))
    path = scene.relative_to(ROOT).parent
    resources = (f'[ext_resource type="Texture2D" path="res://{path}/window_stock.png" id="stock"]\n'
                 '[ext_resource type="Script" path="res://buildings/shop_fittings/window_display.gd" id="display"]\n\n')
    source = scene.read_text().replace('[node ', resources + '[node ', 1)
    source += (f'\n[node name="WindowStock" type="Sprite2D" parent="{parent}"]\n'
               f'position = Vector2({position[0]}, {position[1]})\n'
               'centered = false\ntexture = ExtResource("stock")\n'
               f'hframes = {len(frames)}\nscript = ExtResource("display")\n')
    scene.write_text(source)
