"""Bake the polo driver in the seat, with the vehicle in depth at each hand contact."""
from math import cos, pi, radians, sin, tau

from PIL import Image, ImageChops, ImageDraw, ImageOps

from vehicle_art import Model, project, render_at_density

SHIRT = ("#849aa6", "#a0b6c1", "#a0b6c1")
INKS = {"#63574f": SHIRT}
# Driver atlases use two native pixels per world unit, including in a 1× cockpit.
# Staging canvas includes the complete car in side view before cropping the occupied seat.
SIZE = (256, 288)
ORIGIN = (SIZE[0] // 2, SIZE[1] // 2)


def polo_rider(seat, pitch, shoulder_sway, torso_height, body_scale):
    lean = radians(pitch)
    rider = Model()
    previous = None
    # The hem rests on the cushion. Each section above it follows the spine.
    for height, width, depth in [(0, 5.3, 3.6), (2, 6.7, 4.2),
                                 (13.5, 8.5, 4.8), (16.8, 8.8, 4.4),
                                 (18, 6.4, 3.6)]:
        x = seat[0] + shoulder_sway * height / 18
        y = seat[1] + (height / 18) * torso_height * sin(lean)
        z = seat[2] + (height / 18) * torso_height * cos(lean)
        tilt = lean * height / 18
        ring = []
        for i in range(16):
            across = body_scale * width * cos(i * tau / 16)
            forward = body_scale * depth * sin(i * tau / 16)
            ring.append((x + across, y + forward * cos(tilt), z - forward * sin(tilt)))
        if previous:
            rider.solid(previous, ring, SHIRT)
        previous = ring
    return rider, (x, y + .8, z - .45)


def head_and_collar(character, heading):
    # Extract the actual idle pixels, including the collar but excluding the
    # standing shoulders. The rider uses the same detached hands as this rig.
    view = ("side","front","front","front","side","back","back","back")[heading]
    image = Image.open(character / (view+".png")).convert("RGBA")
    mask = Image.new("L",image.size)
    pen = ImageDraw.Draw(mask)
    if view == "side":
        pen.polygon([(35,6),(43,6),(47,8),(49,11),(50,14),(50,20),(51,21),
                     (51,22),(50,23),(49,27),(48,30),(44,31),(36,31),
                     (32,28),(29,24),(28,19),(28,13),(30,9)],fill=255)
        pen.polygon([(32,28),(47,28),(50,32),(49,38),(44,35),(36,34),(32,32)],fill=255)
    else:
        for top,bottom,left in [(6,7,36),(8,9,32),(10,11,30),(12,24,29),
                                (25,27,30),(28,29,32),(30,31,35)]:
            pen.rectangle((left,top,79-left,bottom),fill=255)
        if view == "front":
            pen.polygon([(29,28),(50,28),(48,37),(43,35),(40,39),(36,35),(31,37)],fill=255)
        else:
            for top,bottom,left in [(28,29,30),(30,32,29),(33,34,31),(35,35,34)]:
                pen.rectangle((left,top,79-left,bottom),fill=255)
    image.putalpha(ImageChops.darker(mask,image.getchannel("A")))
    if heading in (1,3):
        # Shift the two original eye marks around the face for the oblique view.
        face = ImageDraw.Draw(image)
        for x in (35,43):
            face.rectangle((x,20,x+1,21),fill=image.getpixel((x-1,20)))
        near_eye, far_eye = (38, 46) if heading == 1 else (40, 32)
        face.rectangle((near_eye,20,near_eye+1,21),fill="#63574f")
        face.rectangle((far_eye,20,far_eye,21),fill="#63574f")
    if heading == 4:
        image = ImageOps.mirror(image)
    return image.crop((26,6,54,40))


def rider_frame(directory, vehicle, vehicle_inks, rider, neck, holds, heading, body_scale, shell_density):
    angle = (heading-2)*pi/4

    def render(model):
        return render_at_density(model,angle,SIZE,INKS,2)[0]

    # Black vehicle surfaces clip the clothing wherever the vehicle is nearer.
    occupied = Model()
    occupied.faces = [(points,"#000000") for points,_ in vehicle.faces] + rider.faces
    visible = render(occupied)
    rider_mask = visible.convert("L").point(lambda v: 255 if v else 0)
    body = render(rider)
    body.putalpha(rider_mask)

    # Project the original head as an upright card at the collar. The screen
    # posts and canopy can cover the face from their actual depths.
    hx,hy = project(neck,heading,2)
    at = (ORIGIN[0]+hx-round(14*body_scale), ORIGIN[1]+hy-round(26*body_scale))
    head = Image.new("RGBA",SIZE)
    portrait = head_and_collar(directory.parents[1]/"characters"/"polo_man",heading)
    head.paste(portrait.resize(tuple(round(n*body_scale) for n in portrait.size),
                               Image.Resampling.NEAREST),at)
    card = Model()
    card.faces = [(points,"#000000") for points,_ in vehicle.faces]
    card.face([(neck[0]+u*cos(angle), neck[1]-u*sin(angle), neck[2]+v)
               for u,v in [(-8,-6),(8,-6),(8,17),(-8,17)]], "#ffffff")
    card_mask = render(card).convert("L").point(lambda v: 255 if v else 0)
    head.putalpha(ImageChops.darker(head.getchannel("A"),card_mask))
    body.alpha_composite(head)

    # Restore any cabin, handlebar or shirt pixels in front of a rig hand.
    cover = Image.new("L",SIZE)
    for center in holds:
        plane = Model()
        plane.faces = occupied.faces.copy()
        # Camera-facing quad, screen vertical (0,.6,-.8) in view space.
        vertices = []
        for u,v in [(-3,-3),(3,-3),(3,3),(-3,3)]:
            vertices.append((center[0]+u*cos(angle)+(.6*v+.8)*sin(angle),
                             center[1]-u*sin(angle)+(.6*v+.8)*cos(angle),
                             center[2]-.8*v+.6))
        plane.face(vertices,"#ff00ff")
        probe = render(plane)
        dx,dy = project(center,heading,2)
        x,y = ORIGIN[0]+dx, ORIGIN[1]+dy
        # At equal screen Y the nearer ground Y is in front of the other.
        palm_y = center[0]*sin(angle) + center[1]*cos(angle)
        palm_behind_face = neck[0]*sin(angle) + neck[1]*cos(angle) > palm_y + 1
        for py in range(y-4,y+4):
            for px in range(x-4,x+4):
                head_in_front = palm_behind_face and head.getpixel((px,py))[3]
                if head_in_front or probe.getpixel((px,py))[:3] != (255,0,255):
                    cover.putpixel((px,py),255)
    shell_size = tuple(n*shell_density//2 for n in SIZE)
    scene = render_at_density(vehicle,angle,shell_size,vehicle_inks,shell_density)[0]
    scene = scene.resize(SIZE, Image.Resampling.NEAREST)
    scene.alpha_composite(body)
    scene.putalpha(ImageChops.darker(cover,scene.getchannel("A")))
    patch = Image.new("RGBA",SIZE)
    patch.paste(scene,mask=scene.getchannel("A"))
    return body, patch


def wheel_holds(center, radius_x, radius_y, radius_z, turn):
    # Hands at ten and two. Rotate each contact along the actual wheel rim.
    holds = []
    for neutral in (30, 150):
        angle = radians(neutral + turn)
        holds.append((center[0] + radius_x*cos(angle), center[1] + radius_y*sin(angle),
                      center[2] + radius_z*sin(angle)))
    return holds


def bake_rider(directory, vehicle, vehicle_inks, *, seat, poses, grip=None, hand_poses=None,
               torso_height=18, body_scale=1, shell_density=2, half_width=32, sheet="rider.png",
               above_anchor=94):
    crop = (ORIGIN[0]-half_width, ORIGIN[1]-above_anchor, ORIGIN[0]+half_width, ORIGIN[1]+2)
    w, h = 2*half_width, above_anchor+2
    atlas = Image.new("RGBA",(len(poses)*w,8*h))
    foreground = Image.new("RGBA",atlas.size)
    for column, (pitch, sway) in enumerate(poses):
        rider, neck = polo_rider(seat, pitch, sway, torso_height, body_scale)
        holds = hand_poses[column] if hand_poses else [(s*grip[0], *grip[1:]) for s in (1,-1)]
        for heading in range(8):
            body, cover = rider_frame(directory, vehicle, vehicle_inks, rider, neck, holds, heading, body_scale, shell_density)
            at = (column*w,heading*h)
            for source, target in ((body, atlas), (cover, foreground)):
                bounds = source.getbbox()
                if bounds and not (crop[0] <= bounds[0] and crop[1] <= bounds[1]
                                   and crop[2] >= bounds[2] and crop[3] >= bounds[3]):
                    raise ValueError(f"{directory.name}: frame {column}, heading {heading}: {bounds} outside {crop}")
                target.paste(source.crop(crop), at)
    atlas.save(directory/sheet)
    foreground.save(directory/"foreground.png")

def write_steering_scene(directory, name, hand_poses, body_scale=1, shell_density=2):
    # The runtime hands and the painted occlusion masks use the exact same contacts.
    coords = ", ".join(f"{n:.5f}" for pair in hand_poses for point in pair for n in point)
    base = f"res://vehicles/{directory.name}"
    (directory/(name+".tscn")).write_text(f"""[gd_scene format=3]

[ext_resource type="PackedScene" path="res://vehicles/VisibleDriver.tscn" id="rig"]
[ext_resource type="Texture2D" path="{base}/rider.png" id="body"]
[ext_resource type="Texture2D" path="{base}/foreground.png" id="cover"]

[node name="{name}" instance=ExtResource("rig")]
scale = Vector2({shell_density/2:g}, {shell_density/2:g})
body_texture = ExtResource("body")
hand_poses = PackedVector3Array({coords})
hand_scale = {body_scale}
motion = 3

[node name="Foreground" parent="." index="1"]
texture = ExtResource("cover")
hframes = {len(hand_poses)}
""")
