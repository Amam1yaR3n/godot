"""Project a native 56-wide residential bay onto both map axes."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent


def concrete(cross, along):
    distance = abs(cross)
    if not 9 <= distance <= 21:
        return None
    if along == 0:
        return "#9b907b"
    if distance in (9,21):
        return "#a79a83"
    if along == 1 or cross in (-20,10):
        return "#e0d5be"
    if (cross+along*7)%79==4:
        return "#c1b59c"
    return "#cdc3ae"


def grass_spine(cross, along):
    noise = ((along//4)*13 + (cross//3)*7) % 9
    width = 24 + (along//4*5)%4
    d = abs(cross)
    if d > width:
        return None
    inside = 9+(along//8)%2
    outside = 20-(along//6)%2
    if d == inside or d == outside:
        return "#98946e"
    if inside < d < outside:
        return "#b19b78" if d in (10,18) else "#c0a886" if noise>1 else "#c8b18f"
    if d >= width-1 or noise < 2:
        return "#94a075"
    return "#a5b783" if noise < 7 else "#b1bc8a"


def gravel(cross, along):
    grain = (cross*37 + along*29 + (cross*along)%17) % 97
    limit = 24 + ((along//3 + (4 if cross>0 else 0))*7)%4
    if abs(cross)>limit:
        return "#b1a386" if grain<9 else None
    if abs(cross)>=limit-2 and grain<47:
        return "#aaa886" if grain>16 else None
    if abs(cross)==limit-2 and grain<75:
        return "#a2977e"
    if grain<6:
        return "#d2c5a9"
    if grain<13:
        return "#aa9984"
    return "#c0ae96" if grain>58 else "#c3b29a"


def write(name, pigment):
    for east,axis in ((False,"ns"),(True,"ew")):
        width,height = (32,34) if east else (56,20)
        im = Image.new("RGBA",(width,height))
        for y in range(height):
            for x in range(width):
                across = round((y-16.5)/.6) if east else x-28
                along = x if east else y*32//20
                color = pigment(across,along)
                if color:
                    im.putpixel((x,y),tuple(bytes.fromhex(color[1:]))+(255,))
        im.save(HERE/f"{name}_{axis}.png")


if __name__=="__main__":
    write("ConcreteWheelStrips",concrete)
    write("GrassSpineDrive",grass_spine)
    write("GravelParkingEdge",gravel)
