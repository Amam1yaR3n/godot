"""Four-way character acting. The left profile mirrors the right in CharacterRig."""
import json
from pathlib import Path

from PIL import Image

import draw_front as hero

HERE = Path(__file__).parent
VIEWS = ("front", "back", "side")
# Shift of the collar relative to the planted hem (x, y), change in shoulder
# half-width, and head follow-through (x, y). Coordinates use the rig's 80px grid.
SHAPES = json.loads((HERE.parent/"action_shapes.json").read_text())


def layers(view):
    hero.frame.paste((0,0,0,0), (0,0,80,80))
    if view == "side":
        hero.draw_side_body()
    else:
        hero.draw_body()
    getattr(hero, f"draw_{view}_collar")()
    shirt = hero.frame.copy()
    hero.frame.paste((0,0,0,0), (0,0,80,80))
    getattr(hero, f"draw_{view}_head")()
    return shirt, hero.frame.copy()


def pose(shirt, head, key):
    dx, dy, shoulder_width, head_x, head_y = key
    picture = Image.new("RGBA", (80,80))
    collar, hem = 27, 71
    top = collar + dy
    for y in range(top, hem+1):
        t = (hem-y)/(hem-top)
        sy = hem-round(t*(hem-collar))
        strip = shirt.crop((0,sy,80,sy+1))
        bounds = strip.getbbox()
        if bounds:
            left, _, right, _ = bounds
            spread = round(t*shoulder_width)
            strip = strip.crop((left,0,right,1))
            strip = strip.resize((max(1,strip.width+2*spread),1), Image.Resampling.NEAREST)
            picture.paste(strip, (left-spread+round(t*dx),y))
    picture.alpha_composite(head,(dx+head_x,dy+head_y))
    return picture


if __name__ == "__main__":
    for name, sequence in (("melee", ("punch", "swing", "rise")), ("hit", ("hit",))):
        sheet = Image.new("RGBA", (400*len(sequence),240))
        for row,view in enumerate(VIEWS):
            shirt,head = layers(view)
            for stage,action in enumerate(sequence):
                for column,key in enumerate(SHAPES[action][view]):
                    sheet.paste(pose(shirt,head,key), ((stage*5+column)*80,row*80))
        sheet.save(HERE/(name+".png"))
