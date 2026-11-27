"""Atlas and scene output for the independently drawn single-axle trailers."""
from vehicle_art import rolling_sheets


def bake_trailer(folder,name,model,wheels,inks,footprint,tongue,*,size,density=1,hitch_height=6.25):
    body,shadow,_,_,_=rolling_sheets(model,size,wheels,inks,density)
    body.save(folder/'trailer_rolling.png')
    shadow.save(folder/'trailer_shadow.png')
    base='res://vehicles/'+folder.name+'/'
    outline=', '.join(f'{x}, {y}' for x,y in footprint)
    text=f'''[gd_scene format=3]

[ext_resource type="Script" path="res://vehicles/tow_trailer.gd" id="control"]
[ext_resource type="Texture2D" path="{base}trailer_rolling.png" id="body"]
[ext_resource type="Texture2D" path="{base}trailer_shadow.png" id="shadow"]

[node name="{name}" type="CharacterBody2D"]
collision_mask = 3
texture_filter = 1
motion_mode = 1
script = ExtResource("control")
ground_outline = PackedVector2Array({outline})
tongue_base = Vector2({tongue[0]}, {tongue[1]})
hitch_height = {hitch_height}
wheel_radius = {wheels[2]}

[node name="Footprint" type="CollisionPolygon2D" parent="."]

[node name="Tongue" type="CollisionPolygon2D" parent="."]

[node name="Shadow" type="Sprite2D" parent="."]
scale = Vector2({1/density}, {1/density})
texture = ExtResource("shadow")
vframes = 8

[node name="Drawbar" type="Line2D" parent="."]
width = 2.0
default_color = Color(0.40, 0.44, 0.42, 1)

[node name="Sprite" type="Sprite2D" parent="."]
scale = Vector2({1/density}, {1/density})
texture = ExtResource("body")
hframes = 12
vframes = 8
'''
    (folder/(name+'.tscn')).write_text(text)


def attach_trailer(scene,trailer,hitch,length,reverse):
    text=scene.read_text()
    marker='[node name="'
    header,root=text.split(marker,1)
    root_line,body=root.split('\n',1)
    header+=('[ext_resource type="Script" path="res://vehicles/towing.gd" id="towing"]\n'
             f'[ext_resource type="PackedScene" path="res://vehicles/{scene.parent.name}/{trailer}.tscn" id="trailer"]\n\n')
    settings=(f'script = ExtResource("towing")\nhitch_distance = {hitch}\n'
              f'drawbar_length = {length}\nreverse_speed = {reverse}\n')
    scene.write_text(header+marker+root_line+'\n'+settings+body+'\n[node name="Trailer" parent="." instance=ExtResource("trailer")]\n')
