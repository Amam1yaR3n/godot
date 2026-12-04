"""Bake the visible roof lenses and mount their alternating light in each vehicle."""
from PIL import Image, ImageColor
from vehicle_art import DARK

RED = ("#a64d50","#ce6669","#e18680")
BLUE = ("#49668b","#6383aa","#87a7c0")
GOLD = ("#ac783d","#cc9a50","#e6b970")
WHITE = ("#989f9e","#cbd2d1","#edf0ed")

# Lens highlight, emitted light, and local illumination strength.
FLASH = {
    RED: ("#ffb3a2", "#ff6558", 0.36),
    BLUE: ("#c3e7ff", "#7197ff", 0.36),
    GOLD: ("#ffe4a6", "#ffbe65", 0.30),
    WHITE: ("#fffefd", "#fffaf5", 0.24),
}


def lightbar(m,y,z,width,second):
    for s in (-1,1):
        m.box(s*width*.3-1,y-1.25,z,2,2.5,1.3,DARK)
    m.box(-width/2,y-2,z+1.2,width,4,1.5,DARK)
    for start,material in [(-width/2,RED),(width*.08,second)]:
        m.box(start,y-1.8,z+2.6,width*.42,3.6,2.2,material)


def godot_color(rgb):
    r, g, b = ImageColor.getrgb(rgb)
    return f"Color({r/255:.5f}, {g/255:.5f}, {b/255:.5f}, 1)"


def add_beacons(directory,name,bar,siren=None):
    y,z,width,second = bar
    rolling = directory/"rolling.png"
    body = Image.open(rolling if rolling.exists() else directory/"art"/"rolling.png").convert("RGBA")
    w,h=body.width//12,body.height//8
    masks=Image.new("RGBA",(w*2,h*8))
    for phase,palette in enumerate((RED,second)):
        colors={ImageColor.getrgb(color) for color in palette}
        frame=body.crop((0,0,w,h*8))
        rgb=ImageColor.getrgb(FLASH[palette][0])
        frame.putdata([(*rgb,255) if p[3] and p[:3] in colors else (0,0,0,0) for p in frame.getdata()])
        masks.paste(frame,(phase*w,0))
    masks.save(directory/"beacons.png")
    scene=directory/(name+".tscn")
    text=scene.read_text()
    marker='[node name="'+name+'"'
    at=text.index(marker)
    resources=(f'[ext_resource type="Texture2D" path="res://vehicles/{directory.name}/beacons.png" id="beacons"]\n'
               '[ext_resource type="Script" path="res://vehicles/beacon.gd" id="beacon_script"]\n'
               '[ext_resource type="PackedScene" path="res://street_props/nightlife/VenueLight.tscn" id="spill"]\n\n'
               '[sub_resource type="CanvasItemMaterial" id="beacon_material"]\nlight_mode = 1\n\n')
    dispatch_setting = "siren_requires_dispatch = true\n" if siren else ""
    audio_node = ""
    if siren:
        siren_path = siren if siren.startswith("res://") else f"res://vehicles/{directory.name}/{siren}"
        resources = f'[ext_resource type="AudioStream" path="{siren_path}" id="siren"]\n' + resources
        audio_node = ('\n[node name="Siren" type="AudioStreamPlayer2D" parent="Sprite/Beacon"]\n'
                      'stream = ExtResource("siren")\nplayback_type = 1\nmax_distance = 1600.0\nattenuation = 1.6\n')
    if '[sub_resource' in text[:at]:
        at = text.index('[sub_resource')
    scene.write_text(text[:at]+resources+text[at:]+
                     '\n[node name="Beacon" type="Sprite2D" parent="Sprite" groups=["street_beacons"]]\nvisible = false\n'
                     'material = SubResource("beacon_material")\ntexture = ExtResource("beacons")\n'
                     'hframes = 2\nvframes = 8\nscript = ExtResource("beacon_script")\n'
                     f'{dispatch_setting}lamp_mount = Vector3({width*.29:g}, {y:g}, {z+3.7:g})\n'
                     f'red_light = {godot_color(FLASH[RED][1])}\n'
                     f'second_light = {godot_color(FLASH[second][1])}\n'
                     f'red_energy = {FLASH[RED][2]}\nsecond_energy = {FLASH[second][2]}\n'
                     '\n[node name="Spill" parent="Sprite/Beacon" instance=ExtResource("spill")]\n'
                     'texture_scale = 1.3\n'+audio_node)
