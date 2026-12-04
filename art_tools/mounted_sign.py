"""Place a front-facing pixel sign at the mount projected by a building elevation."""


from PIL import Image, ImageDraw


def place_sign(target, face, mount, front_mount):
    x, y = mount
    fx, fy = front_mount
    target.alpha_composite(face, (round(x - fx), round(y - fy)))


def paint_sign(target, mount, front_mount, paint):
    face = Image.new("RGBA", target.size)
    paint(ImageDraw.Draw(face))
    place_sign(target, face, mount, front_mount)


def draw_mounted_sign(building, name, footprint, mount, paint):
    front = type(building)("Front")
    front.layer(name, footprint)
    paint(front)
    building.layer(name, footprint)
    place_sign(building.image, front.image, building.project(*mount), front.project(*mount))
