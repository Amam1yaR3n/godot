"""Bake vehicle pixels in front of a resident sitting on each traffic bike."""
from math import cos, pi, sin
from PIL import Image, ImageChops, ImageDraw

from vehicle_art import Model, ROOT, project, render_at_density
from beach_cruiser.draw import bicycle as cruiser, GRIP as CRUISER_GRIP
from cargo_bicycle.draw import bicycle as cargo, GRIP as CARGO_GRIP
from sport_motorcycle.draw import sportbike, GRIP as SPORT_GRIP
from cruiser_motorcycle.draw import motorcycle, GRIP as MOTOR_GRIP


def bake(directory, model, seat, grip, body_name, rolling_path="rolling.png", columns=None):
    body = Image.open(directory / body_name).convert("RGBA")
    grips = Image.open(directory / "foreground.png").convert("RGBA")
    if not (directory / rolling_path).exists():
        rolling_path = "art/rolling.png"
    rolling = Image.open(directory / rolling_path).convert("RGBA")
    if columns is None:
        columns = 12 if body_name == "pedaling.png" else 1
    w, h = body.width // columns, body.height // 8
    bw, bh = rolling.width // 12, rolling.height // 8
    result = Image.new("RGBA", body.size)
    # Match the rider atlas origin (w/2, h-2) to the bike atlas origin (bw/2, bh/2).
    crop_x, crop_y = (bw-w)//2, bh//2-h+2
    for heading in range(8):
        angle = (heading-2)*pi/4
        plane = Model()
        plane.faces = list(model.faces)
        plane.face([(seat[0]+x*cos(angle), seat[1]-x*sin(angle), seat[2]+z)
                    for x, z in [(-22,-8),(22,-8),(22,55),(-22,55)]], "#ff00dc")
        depth = render_at_density(plane, angle, (bw+160,bh+160), {}, 2)[0].crop((80,80,bw+80,bh+80))
        mask = Image.new("L",(w,h))
        mask.putdata([0 if p[:3] == (255,0,220) else 255
                      for p in depth.crop((crop_x,crop_y,crop_x+w,crop_y+h)).getdata()])
        # Clip only around the occupied seat, leaving the animated wheels to the chassis.
        sx, sy = project(seat, heading, 2)
        occupied = Image.new("L",(w,h))
        ImageDraw.Draw(occupied).rectangle((w//2+sx-28,0,w//2+sx+28,h-2+sy+1),fill=255)
        mask = ImageChops.darker(mask, occupied)
        for side in (-1,1):
            x,y = project((side*grip[0],*grip[1:]),heading,2)
            x,y = x+w//2,y+h-2
            ImageDraw.Draw(mask).rectangle((x-4,y-4,x+3,y+3),fill=0)
        for col in range(columns):
            x, y = col*w, heading*h
            bx, by = col*bw+crop_x, heading*bh+crop_y
            patch = Image.new("RGBA",(w,h))
            patch.paste(rolling.crop((bx,by,bx+w,by+h)),mask=mask)
            # Existing hand depth patches may contain the player's face or shirt.
            # Transfer only patches drawn from the bike itself.
            hand = grips.crop((x,y,x+w,y+h))
            rider = body.crop((x,y,x+w,y+h))
            hand.putalpha(ImageChops.subtract(hand.getchannel("A"),rider.getchannel("A")))
            patch.alpha_composite(hand)
            result.paste(patch,(x,y))
    result.save(directory/"resident_foreground.png")


if __name__ == "__main__":
    from delivery_scooter.draw import scooter, GRIP as SCOOTER_GRIP
    bake(ROOT/"delivery_scooter",scooter(),(0,-4.8,18.4),SCOOTER_GRIP,"rider.png", columns=3)
    bake(ROOT/"sport_motorcycle",sportbike(),(0,-7,19),SPORT_GRIP,"rider.png")
    bake(ROOT/"cruiser_motorcycle",motorcycle(),(0,-7.6,16.3),MOTOR_GRIP,"rider.png")
    bake(ROOT/"beach_cruiser",cruiser(),(0,-4.6,21.35),CRUISER_GRIP,"pedaling.png")
    bake(ROOT/"cargo_bicycle",cargo(),(0,-12.1,21.9),CARGO_GRIP,"pedaling.png")
