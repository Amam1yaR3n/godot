from pixel_prop import Prop, INK, STEEL, CREAM, PAPER, TEAL, CORAL, GOLD, DARK

def lightbox(concert):
    p = Prop(50,58,(17,50))
    d = p.d
    p.panel((7,46,26,51),STEEL,2)
    d.rectangle((14,39,20,48),fill=STEEL,outline=INK)
    p.panel((3,2,30,42),DARK,2)
    area = (6,7,27,38)
    d.rectangle(area,fill=TEAL if concert else CORAL)
    if concert:
        d.ellipse((9,10,24,25),fill=GOLD)
        d.ellipse((8,21,16,30),fill=CORAL,outline=DARK)
        d.ellipse((12,19,18,24),fill=CORAL)
        d.line((13,25,23,13),fill=DARK,width=3)
        d.line((14,24,24,12),fill=CREAM,width=2)
        for y in (33,36):
            d.line([(7,y),(12,y-2),(17,y),(22,y-2),(26,y-1)],fill=CREAM)
    else:
        d.ellipse((7,18,20,31),fill=CREAM)
        d.rectangle((6,28,27,38),fill=TEAL)
        d.polygon([(27,8),(22,9),(19,12),(19,16),(16,20),(18,21),(18,24),
                   (21,25),(21,27),(15,31),(27,31)],fill=DARK)
        d.line((9,33,24,33),fill=PAPER,width=2)
        d.line((12,36,21,36),fill=GOLD)
    p.glow.paste(p.art.crop((6,7,28,39)),(6,7))
    return p

# Both faces share the mounting, footprint and night pool. Only the print turns.
cinema = lightbox(False)
concert = lightbox(True)
name = "DuplexLightbox"
cinema.save(name,(17,6),light=(16,23,.58))

from pathlib import Path
from PIL import Image
from pixel_outline import ink_silhouette

directory = Path(__file__).resolve().parent
ink_silhouette(concert.art, INK)
for layer, first, second in [("Art",cinema.art,concert.art),("Glow",cinema.glow,concert.glow)]:
    bounds = first.getbbox()
    assert second.getbbox() == bounds
    front, back = first.crop(bounds), second.crop(bounds)
    strip = Image.new("RGBA",(front.width*2,front.height))
    strip.paste(front,(0,0))
    strip.paste(back,(front.width,0))
    strip.save(directory / f"{name}_{layer}.png")
path = directory / f"{name}.tscn"
scene = path.read_text().replace('[sub_resource type="CanvasItemMaterial"',
    '[ext_resource type="Script" path="res://street_props/commercial/poster_face.gd" id="face"]\n\n[sub_resource type="CanvasItemMaterial"',1)
scene = scene.replace('texture_filter = 1','texture_filter = 1\nscript = ExtResource("face")',1)
for layer in ("Art","Glow"):
    scene = scene.replace(f'texture = ExtResource("{layer}")',f'texture = ExtResource("{layer}")\nhframes = 2')
path.write_text(scene)
