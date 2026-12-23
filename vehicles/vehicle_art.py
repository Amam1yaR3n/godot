"""Native-pixel construction and Godot atlas packing for island vehicles. Local +Y is the nose."""
from math import ceil, cos, pi, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageFilter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "street_props" / "parking"))
from draw_parking import INKS, Model, STEEL, render
from parked_vehicles import GLASS, RUBBER, WINDOW_OUTLINES, ring, tires

BULB = "#ffdfa8"
RIM = "#bcb9a6"
DARK = "#4e5551"
TAIL = "#c47565"
AMBER = "#ce955f"


def panel(model, lower, upper, material):
    model.solid(ring(*lower), ring(*upper), material)


def cabin(model, base, roof, frame, cap, pillars=()):
    """Place inset glass directly on the four sloping faces of a window frame."""
    w, back, front, sill = base
    u, rear, nose, height = roof
    panel(model, (*base, 2), (*roof, 1.5), frame)
    def span(a, b, t):
        return a + (b - a) * t
    for end, end_top, outward in [(front, nose, 1), (back, rear, -1)]:
        def windscreen(fraction, t):
            x = fraction * (span(w, u, t) - 2.6)
            return x, span(end, end_top, t) + .35 * outward, span(sill, height, t)
        model.face([windscreen(f, t) for f,t in [(-1,.11),(1,.11),(1,.9),(-1,.9)]], GLASS)
        model.face([windscreen(f, t) for f,t in [(-.66,.23),(-.53,.23),(-.23,.78),(-.36,.78)]], "#bed0cf")
    for side in (-1, 1):
        def window(fraction, t):
            x = (span(w, u, t) + .28) * side
            lo = span(back, rear, t) + 2
            hi = span(front, nose, t) - 2
            return x, span(lo, hi, fraction), span(sill, height, t)
        cuts = (0, *pillars, 1)
        for a,b in zip(cuts, cuts[1:]):
            model.face([window(f, t) for f,t in [(a+.018,.12),(b-.018,.12),
                                                   (b-.018,.88),(a+.018,.88)]], GLASS)
    panel(model, (u+.35,rear-.4,nose+.4,height,2),
          (u-.6,rear+.5,nose-.5,height+1.6,2), cap)


def project(point, heading, density=1):
    x,y,z = point
    angle = (heading - 2) * pi / 4
    c,s = cos(angle),sin(angle)
    return round(density*(c*x-s*y)), round(density*(.6*(s*x+c*y)-.8*z))


def wheel_marks(image, heading, phase, track, axles, radius, width,density=1):
    # Limit spoke and tread marks to the visible steel/rubber of the stationary drawing.
    w,h = image.size
    colors = {ImageColor.getrgb(c) + (255,) for c in (*RUBBER,*STEEL,"#586660","#67746a","#7c897a")}
    marks = image.copy()
    for sign in (-1,1):
        for axle in axles:
            for i in range(3):
                a = -phase + tau*i/3
                x,y = project((sign*(track+width/2+.9),axle+.37*radius*cos(a),radius+.37*radius*sin(a)),heading,density)
                at = (w//2+x, h//2+y)
                if image.getpixel(at) in colors:
                    marks.putpixel(at,(75,78,73,255))
            for i in range(7):
                a = -phase + tau*i/7
                x,y = project((sign*track,axle+radius*cos(a),radius+radius*sin(a)),heading,density)
                at = (w//2+x,h//2+y)
                if image.getpixel(at) in colors:
                    marks.putpixel(at,(111,109,99,255))
    return marks



def visible_tread(base, heading, wheels, density, rubber):
    # Looking along the axles' travel direction hides the spokes. Locate only
    # exposed tire pixels, preserving bumpers, wheel wells and silhouette ink.
    track, axles, radius, width = wheels
    colors = {ImageColor.getrgb(c)+(255,) for c in rubber}
    locations = {}
    for axle in axles:
        for side in (-1,1):
            dx,dy = project((side*track,axle,radius),heading,density)
            cx,cy = base.width//2+dx,base.height//2+dy
            for y in range(cy-ceil(radius*density),cy+ceil(radius*density)+1):
                for x in range(cx-int(width*density/2),cx+int(width*density/2)+1):
                    color = base.getpixel((x,y))
                    if color in colors:
                        locations[x,y] = (color, abs(x-cx)+2*(y-cy))
    return locations


def vectors(points):
    return "Array[Vector2]([" + ", ".join(f"Vector2({x}, {y})" for x,y in points) + "])"


def render_at_density(model, angle, size, inks, density, *, depth_out=None):
    if density > 1:
        pixels = Model()
        pixels.faces = [([(x*density,y*density,z*density) for x,y,z in vertices], material)
                        for vertices,material in model.faces]
        pixels.part_ids = model.part_ids
        pixels.part_inks = model.part_inks
        model = pixels
    rotation = (round(cos(angle),12),round(sin(angle),12))
    return render(model,rotation,size,(size[0]//2,size[1]//2),ink="#514d47",materials={**INKS,**inks},
                  face_outlines=WINDOW_OUTLINES,outline_width=density,depth_out=depth_out)


def rolling_sheets(model, size, wheels, inks, density=1, pose_model=None, rubber=RUBBER, driver=None):
    size = tuple(n*density for n in size)
    width,height = size
    poses = [pose_model(-tau*i/12) for i in range(12)] if pose_model else []
    body = Image.new("RGBA",(12*width,8*height))
    shadow = Image.new("RGBA",(width,8*height))
    lenses = Image.new("RGBA",shadow.size)
    foreground = Image.new("RGBA", body.size) if driver else None
    extents = []
    for h in range(8):
        angle = (h-2)*pi/4
        base,shade,_ = render_at_density(model,angle,size,inks,density)
        x,y,r,b = base.getbbox()
        extents.append((ceil(max(width//2-x,r-width//2)/density), ceil(max(height//2-y,b-height//2)/density)))
        interior = base.getchannel("A").filter(ImageFilter.MinFilter(3))
        if driver:
            # Insert a temporary vertical plane at the seat. Pixels where the body hides
            # the plane must also cover the seated CharacterRig at this heading.
            seat = driver[0]
            plane = Model()
            plane.faces = list(model.faces)
            cx,cy,cz = seat
            vertices = [(cx+u*cos(angle),cy-u*sin(angle),cz+z)
                        for u,z in [(-19,-5),(19,-5),(19,49),(-19,49)]]
            plane.face(vertices,"#ff00dc")
            sample,_,_ = render_at_density(plane,angle,size,inks,density)
            mask = Image.new("L",size)
            sx,sy = project(seat,h)
            for py in range(max(0,height//2+(sy-37)*density),min(height,height//2+(sy+3)*density)):
                for px in range(max(0,width//2+(sx-16)*density),min(width,width//2+(sx+17)*density)):
                    if sample.getpixel((px,py))[:3] != (255,0,220):
                        mask.putpixel((px,py),255)
        tread = visible_tread(base,h,wheels,density,rubber) if h in (2,6) else {}
        for phase in range(12):
            if poses:
                frame,_,_ = render_at_density(poses[phase],angle,size,inks,density)
            else:
                pose = wheel_marks(base,h,tau*phase/12,*wheels,density=density)
                frame = Image.composite(pose,base,interior)
            for pixel,(color,stripe) in tread.items():
                if (stripe+phase*density//2) % (3*density) < density:
                    frame.putpixel(pixel,tuple(max(0,v-17) for v in color[:3])+(255,))
            at = (phase*width,h*height)
            body.paste(frame,at)
            if driver:
                foreground.paste(frame,at,mask)
        shadow.paste(shade,(0,h*height))
        lamps = Image.new("RGBA",size)
        lamps.putdata([(255,244,211,255) if p[:3] == ImageColor.getrgb(BULB) and p[3] else (0,0,0,0)
                       for p in base.getdata()])
        lenses.paste(lamps,(0,h*height))
    return body, shadow, lenses, foreground, extents


def lens_anchors(sheet, points, density):
    """Snap visible lamps to their painted glass. Hidden lamps keep the model projection."""
    width, height = sheet.width, sheet.height // 8
    alpha = sheet.getchannel("A")
    fitted = []
    for heading, (x, y) in enumerate(points):
        cx = x * density + width / 2
        cy = y * density + height / 2
        radius = 4 * density
        pixels = [(px + .5, py + .5)
                  for py in range(max(0, int(cy-radius)), min(height, int(cy+radius)+1))
                  for px in range(max(0, int(cx-radius)), min(width, int(cx+radius)+1))
                  if alpha.getpixel((px, py + height * heading))]
        if pixels:
            u, v = min(pixels, key=lambda p: (p[0]-cx)**2 + (p[1]-cy)**2)
            distance = (u-cx)**2 + (v-cy)**2
            if .5 < distance <= radius**2:
                x, y = (u-width/2)/density, (v-height/2)/density
        fitted.append((x, y))
    return fitted


def bake(directory, name, model, *, size, wheels, lamp, footprint, door, handling, inks, driver=None, density=1, pose_model=None, rubber=RUBBER, driver_scene=None, compact_rolling=False):
    """Bake one authored body with eight fixed projections and twelve wheel phases."""
    body, shadow, lenses, foreground, extents = rolling_sheets(model,size,wheels,inks,density,pose_model,rubber,driver)
    # Reuse the unchanged body across the twelve wheel phases of common traffic.
    compact_rolling = compact_rolling or directory.name in {
        "compact_sedan", "fullsize_sedan", "station_wagon", "family_minivan", "retro_microcar",
        "surf_van", "muscle_coupe", "delivery_van", "island_taxi", "executive_sedan",
        "box_ambulance", "sport_motorcycle", "cruiser_motorcycle",
    }
    if compact_rolling:
        from rolling_tiles import pack
        pack(directory, body)
        body.save(directory/"art"/"rolling.png")
    else:
        body.save(directory/"rolling.png")
    shadow.save(directory/"shadow.png")
    lenses.save(directory/"lenses.png")
    res = "res://vehicles/"+directory.name+"/"
    text = ['[gd_scene format=3]', '',
            '[ext_resource type="PackedScene" path="res://vehicles/VehicleChassis.tscn" id="chassis"]']
    body_key = "body" if compact_rolling else "rolling"
    for key in (body_key,"shadow","lenses"):
        text.append(f'[ext_resource type="Texture2D" path="{res}{key}.png" id="{key}"]')
    if compact_rolling:
        text.append('[ext_resource type="Shader" path="res://vehicles/rolling_tiles.gdshader" id="tiles"]')
        for key in ("wheel_map","wheel_tiles"):
            text.append(f'[ext_resource type="Texture2D" path="{res}{key}.png" id="{key}"]')
    if driver_scene:
        text.append(f'[ext_resource type="PackedScene" path="{res}{driver_scene}" id="custom_driver"]')
    if driver:
        foreground.save(directory/"foreground.png")
        text.extend([f'[ext_resource type="Texture2D" path="{res}foreground.png" id="foreground"]',
                     '[ext_resource type="Script" path="res://vehicles/driver_view.gd" id="driver_view"]',
                     '[ext_resource type="PackedScene" path="res://characters/polo_man/PoloMan.tscn" id="actor"]'])
    if compact_rolling:
        text.extend(['','[sub_resource type="ShaderMaterial" id="wheels"]','shader = ExtResource("tiles")',
                     'shader_parameter/wheel_map = ExtResource("wheel_map")',
                     'shader_parameter/wheel_tiles = ExtResource("wheel_tiles")'])
    vehicle_groups = {
        "BeachCruiser": "pedal_cycles", "CargoBicycle": "pedal_cycles", "MarketCargoBicycle": "pedal_cycles",
        "DucatiSuperleggeraV4": "motorcycles",
        "KawasakiNinjaH2Carbon": "motorcycles",
        "MVAgustaSuperveloce1000": "motorcycles",
        "BMWR18Transcontinental": "motorcycles",
        "Pedicab": "pedal_cycles", "DirtBike": "motorcycles", "SportMotorcycle": "motorcycles",
        "CruiserMotorcycle": "motorcycles", "SidecarMotorcycle": "motorcycles",
        "DeliveryScooter": "motor_scooters", "BeachATV": "saddle_vehicles",
    }
    group = f' groups=["{vehicle_groups[name]}"]' if name in vehicle_groups else ""
    chassis_node = f'[node name="{name}"{group} instance=ExtResource("chassis")]'
    text.extend(['', chassis_node])
    for key,point in [('left_lenses',lamp),('right_lenses',(-lamp[0],*lamp[1:])),
                      ('door_offsets',(door[0],0,0))]:
        points = [project(point,h) for h in range(8)]
        if key.endswith('lenses'):
            points = lens_anchors(lenses, points, density)
        text.append(f'{key} = '+vectors(points))
    text.extend(['body_extents = '+vectors(extents), 'ground_outline = '+vectors(footprint),
                 f'cabin_forward = {door[1]}',f'wheel_radius = {wheels[2]}'])
    text.extend(f'{key} = {val}' for key,val in handling.items())
    text.extend(['','[node name="Sprite" parent="." index="1"]',f'texture = ExtResource("{body_key}")','',
                 '[node name="SunShadow" parent="Sprite" index="0"]','texture = ExtResource("shadow")',
                 'frame = 0','hframes = 1','vframes = 8','directional_sheet = ExtResource("shadow")','',
                 '[node name="Lenses" parent="Sprite" index="1"]','texture = ExtResource("lenses")',''])
    if compact_rolling:
        at = text.index('texture = ExtResource("body")')
        text[at:at] = ['material = SubResource("wheels")','region_enabled = true',
                       f'region_rect = Rect2(0, 0, {body.width}, {body.height})']
    if density != 1:
        text.insert(text.index(f'texture = ExtResource("{body_key}")'),f'scale = Vector2({1/density}, {1/density})')
    if driver:
        seat,grips,scale = driver[:3]
        text.extend(['[node name="DriverView" type="Node2D" parent="Sprite"]','visible = false',
                     'script = ExtResource("driver_view")',f'seat = Vector3{seat}',f'wheel_grips = Vector3{grips}',
                     f'driver_scale = {scale}',f'forward_lean = {driver[3] if len(driver)>3 else 0.0}', '',
                     '[node name="Driver" parent="Sprite/DriverView" instance=ExtResource("actor")]',
                     'collision_layer = 0','collision_mask = 0','z_index = 0','',
                     '[node name="Foreground" type="Sprite2D" parent="Sprite/DriverView"]',
                     'texture = ExtResource("foreground")','hframes = 12','vframes = 8',''])
    if driver and (directory/"pedaling.png").is_file():
        text.insert(text.index(chassis_node)-1,
                    f'[ext_resource type="Texture2D" path="{res}pedaling.png" id="pedaling"]')
        text.insert(text.index('script = ExtResource("driver_view")')+1,'pedaling = ExtResource("pedaling")')
    if driver and density != 1:
        text.insert(text.index('script = ExtResource("driver_view")'),f'scale = Vector2({density}, {density})')
        text.insert(text.index('texture = ExtResource("foreground")'),f'scale = Vector2({1/density}, {1/density})')
    if driver_scene:
        text.extend(['[node name="DriverView" parent="Sprite" instance=ExtResource("custom_driver")]', ''])
    (directory/(name+'.tscn')).write_text('\n'.join(text))


def mirrors(m, w, y, z, paint):
    for s in (-1,1):
        m.box(s*(w+.5)-1.3,y-.55,z-.6,2.6,1.1,1.2,DARK)
        m.box(s*(w+2)-1.3,y-1.3,z,2.6,2.6,1.9,paint)


def road_vehicle(directory, name, model, wheels, *, half_width, rear, front, lamp, door_y,
                 speed, acceleration, brake, turn, inks, height=34, driver=None, lateral_settle_time=0.0,
                 density=1, pose_model=None, combustion=True, enclosed=True, single_lamp=False, rubber=RUBBER, driver_scene=None,
                 frame_size=None, compact_rolling=False, authored_contacts=False):
    # Size the canvas for every heading, including mirrors and upper-body projection.
    radius = max(abs(rear),front) + half_width * .5 + 8
    size = frame_size or (2*ceil(radius), 2*ceil(.6*radius+.8*height+4))
    w = half_width
    foot = [(rear,-w+3),(rear+4,-w),(front-4,-w),(front,-w+3),(front,w-3),
            (front-4,w),(rear+4,w),(rear,w-3)]
    handling = dict(drive_speed=speed,acceleration=acceleration,braking=brake,turn_speed=turn,
                    lateral_settle_time=lateral_settle_time,combustion_engine=str(combustion).lower(),
                    enclosed_doors=str(enclosed).lower(),single_headlamp=str(single_lamp).lower())
    if authored_contacts:
        sides = (-1, 1) if wheels[0] else (0,)
        contacts = ", ".join(f"{axle}, {side*wheels[0]}" for axle in wheels[1] for side in sides)
        handling["wheel_contact_offsets"] = f"PackedVector2Array({contacts})"
    bake(directory,name,model,size=size,wheels=wheels,lamp=lamp,footprint=foot,
         door=(w+11,door_y),handling=handling,inks=inks,driver=driver,compact_rolling=compact_rolling,
         density=density,pose_model=pose_model,rubber=rubber,driver_scene=driver_scene)


def motorcycle_wheel(m, axle, radius, width, phase):
    m.cylinder((-width/2,axle,radius),radius,radius,width,"x",RUBBER,20)
    for s in (-1,1):
        def disk_x(offset):
            return s*(width/2+offset)-.13
        m.cylinder((disk_x(.12),axle,radius),radius*.68,radius*.68,.26,"x",STEEL,16)
        m.cylinder((disk_x(.4),axle,radius),radius*.53,radius*.53,.26,"x",DARK,16)
        for i in range(5):
            a=phase+tau*i/5
            m.face([(s*(width/2+.65),axle+rr*cos(a+da),radius+rr*sin(a+da))
                    for rr,da in [(1,-.30),(radius*.55,-.17),(radius*.57,.17),(1.2,.3)]],RIM)
        m.cylinder((disk_x(.75),axle,radius),1.1,1.1,.26,"x",STEEL,8)
