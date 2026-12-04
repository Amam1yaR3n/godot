"""Move the existing facade modules to match the grill and east dining rail."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
base = Image.open(HERE.parent / "room.png").convert("RGBA")
room = base.copy()
draw = ImageDraw.Draw(room)
draw.rectangle((28,19,373,65), fill="#efdbc0")
for row, y in enumerate(range(21,56,8)):
    draw.line((28,y,373,y),fill="#dfc8a9")
    for x in range(30+row%2*12,374,25):
        draw.line((x,y+1,x,y+7),fill="#e3cdad")
for x in range(28,374):
    for row in (0,1):
        color = ("#efdbc0","#b96855")[(((x-22)//5)+row)%2]
        draw.line((x,56+row*5,x,60+row*5),fill=color)

# Copy the original pixel modules at 1:1, including the counter pass sill.
for bounds, target in [
    ((229,20,331,62),(65,20)),
    ((153,19,228,54),(171,19)),
    ((29,22,151,60),(249,22)),
]:
    room.paste(base.crop(bounds),target)
room.save(HERE / "room.png")
