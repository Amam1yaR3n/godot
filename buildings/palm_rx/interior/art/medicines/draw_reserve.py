"""Flagship ampoules with an open card back, retaining lip and a printed use mark."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2] / "medicines"
VERSIONS = {
    "endurance": ("#55775d","#9bb08a","#374f42",["01010","10101","00000"]),
    "focus_rescue": ("#8b7596","#c0a4bd","#554461",["01110","10101","01110"]),
    "marathon": ("#97794e","#cfb584","#6c563d",["00100","00010","11111"]),
    "deep_focus": ("#5d7394","#a0b3c7","#3c5069",["11111","01010","00100"]),
    "relay": ("#578980","#a4bdab","#345f57",["10100","01010","10100"]),
}


def draw(name):
    mid, light, dark, mark = VERSIONS[name]
    im = Image.new("RGBA",(15,22))
    p = ImageDraw.Draw(im)
    edge, paper = "#423a33","#ecd8af"
    p.polygon([(1,7),(1,3),(3,1),(5,1),(5,0),(9,0),(10,1),(12,1),(13,3),
               (13,7),(14,10),(14,20),(13,21),(1,21),(0,20),(0,10)],fill=mid,outline=edge)
    p.line((3,2,11,2),fill=light)
    p.rectangle((1,7,13,14),fill=paper,outline="#776d55")
    p.polygon([(5,6),(9,6),(9,8),(11,10),(11,15),(4,15),(3,14),(3,10),(5,8)],
              fill="#bc792e",outline="#6f4a2b")
    p.line((5,10,5,13),fill="#f7ca78")
    p.rounded_rectangle((4,3,10,6),1,fill="#ac9a7c",outline="#645743")
    p.line((5,4,9,4),fill="#f2dec1")
    p.polygon([(0,12),(4,12),(5,14),(9,14),(10,12),(14,12),(14,20),(13,21),
               (1,21),(0,20)],fill=mid,outline=dark)
    p.line((1,13,3,13),fill=light)
    p.rectangle((1,16,13,20),fill=paper,outline="#b8a78e")
    for y,row in enumerate(mark,17):
        for x,b in enumerate(row,5):
            if b=="1":
                p.point((x,y),fill=dark)
    im.save(ROOT / (name+".png"))


if __name__ == "__main__":
    draw(sys.argv[1])
