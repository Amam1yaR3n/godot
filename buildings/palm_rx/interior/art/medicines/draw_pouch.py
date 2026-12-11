"""Clinical pouches share cut, zipper and stitched patch; each service has its own patch."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2] / "medicines"
# Patches span five stitches on each side.
PATCHES = {
    "cross": ("00100","00100","11111","00100","00100"),
    "eye": ("00000","01110","10101","01110","00000"),
    "arrow": ("00100","00010","11111","00010","00100"),
    "shield": ("11111","10001","10001","01010","00100"),
    "rest": ("10000","10111","11111","10001","00000"),
    "double": ("10001","10101","10101","01010","00100"),
    "bars": ("10001","11011","11111","01110","00100"),
}
TYPES = {
    "trauma": ("#aa4549","#d97670","#78353d","cross"),
    "rapid_kit": ("#b98361","#dcb080","#815e50","cross"),
    "observation": ("#7b8497","#acb4bd","#535a72","eye"),
    "action_kit": ("#619387","#97b8a3","#42695f","arrow"),
    "guard_kit": ("#827952","#b8a879","#615a40","shield"),
    "aftercare": ("#9c8092","#cab0ba","#705766","rest"),
    "shield": ("#667d91","#9aafbd","#424e62","bars"),
    "sustained_guard": ("#526e75","#95a8a1","#364f59","double"),
}


def draw(name):
    main, light, dark, patch = TYPES[name]
    im = Image.new("RGBA",(23,18))
    p = ImageDraw.Draw(im)
    edge = "#422f32"
    p.polygon([(1,8),(3,5),(5,4),(17,4),(20,5),(22,8),(22,14),
               (20,16),(18,17),(4,17),(1,15),(0,13),(0,9)],fill=dark,outline=edge)
    p.rounded_rectangle((2,5,20,10),3,fill=main,outline=edge)
    p.line((4,6,16,6),fill=light)
    p.rounded_rectangle((8,0,15,6),2,fill="#82584b",outline=edge)
    p.rectangle((10,2,13,4),fill=(0,0,0,0))
    p.line((9,1,14,1),fill="#ad8070")
    p.line((2,10,19,10,21,9),fill="#765843")
    for x in range(4,20,2):
        p.point((x,10),fill="#c8a47a")
    p.rounded_rectangle((3,11,19,17),2,fill=main,outline=dark)
    p.rectangle((8,11,14,17),fill="#dec9a7",outline="#967761")
    p.rectangle((9,12,13,16),fill="#f0ddbc")
    for y,row in enumerate(PATCHES[patch],12):
        for x,bit in enumerate(row,9):
            if bit=="1":
                p.point((x,y),fill=dark)
    p.rectangle((1,10,3,13),fill="#b39252",outline="#674a37")
    p.point((2,11),fill="#f4cc7a")
    im.save(ROOT / (name + ".png"))


if __name__ == "__main__":
    draw(sys.argv[1])
