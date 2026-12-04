"""Draw LA MIGA's room shell in native game pixels."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, CLAY, CORAL = "#68584f", "#aa7464", "#dda18a"
CREAM, LIGHT, JADE, GREEN = "#edd4af", "#f7e5c6", "#577c6e", "#779583"


def room():
    image = Image.new("RGBA", (400, 259))
    d = ImageDraw.Draw(image)
    outline = [(20, 14), (377, 14), (377, 181), (295, 249), (20, 249)]
    d.polygon(outline, fill=EDGE)
    # Warm cement tiles with an inlaid border. Clip paving to the cutaway.
    floor = Image.new("RGBA", image.size, "#dcc9a6")
    f = ImageDraw.Draw(floor)
    for row, y in enumerate(range(62, 257, 16)):
        for col, x in enumerate(range(18, 398, 24)):
            color = ("#ddcaa9", "#dfcdad", "#dfcbab", "#decbaa")[(row * 3 + col) % 4]
            f.rectangle((x+1, y+1, x+23, y+15), color)
            f.line((x, y, x+23, y), "#cfbb9b")
            f.line((x, y, x, y+15), "#d3bf9f")
    border = [(32, 68), (364, 68), (364, 175), (284, 239), (32, 239), (32, 68)]
    f.line(border, "#bc9479", width=3)
    f.line([(36, 72), (360, 72), (360, 172), (282, 235), (36, 235), (36, 72)], "#c1b49a")
    mask = Image.new("1", image.size)
    ImageDraw.Draw(mask).polygon([(23,61),(374,61),(374,180),(294,246),(23,246)], fill=1)
    image.paste(floor, mask=mask)

    # Plaster, the facade's diamond tile wainscot, and a timber skirting.
    d.rectangle((23, 17, 374, 46), CORAL)
    d.rectangle((23, 39, 374, 42), "#e6af95")
    d.rectangle((23, 43, 374, 60), JADE)
    for x in range(24, 374, 12):
        d.line((x,45,x,59), "#628574")
    d.line((23,52,374,52), "#648775")
    for x in range(34, 370, 32):
        d.polygon([(x,47),(x+4,51),(x,55),(x-4,51)], "#d5c397")
        d.point((x,50), LIGHT)
    for y, col in ((43,EDGE),(44,CREAM),(60,EDGE),(61,CREAM),(62,"#bca58a")):
        d.line((23,y,374,y),col)
    d.rectangle((20,13,377,18), CREAM, outline=EDGE)
    d.line((22,14,375,14), LIGHT)
    # High arched lights anchor the window end of the shop.
    for x in (298, 332):
        for pad, color in ((0,EDGE),(1,CREAM),(3,JADE),(4,"#b9cfbe")):
            box=(x+pad,19+pad,x+27-pad,44-pad)
            d.pieslice(box,180,360,fill=color)
            d.rectangle((x+pad,32,x+27-pad,52-pad),color)
        d.polygon([(x+5,36),(x+14,26),(x+18,26),(x+5,41)], "#d9e2cb")
        d.line((x+13,23,x+13,48), "#97ae9d")
        d.line((x+4,36,x+23,36), "#97ae9d")
        d.rectangle((x-1,51,x+28,54), CREAM, outline="#997e66")
    # Turn the glazed bay onto the right-hand return. Parallel jambs stay vertical.
    bay = image.crop((288,13,378,63))
    d.rectangle((288,13,377,62), (0,0,0,0))
    for column in range(bay.width):
        drop = column // 3
        image.paste(bay.crop((column,0,column+1,bay.height)), (288+column,13+drop))
    # Front wall is cut down to the sill; the service hatch is inset on the left.
    d.rectangle((20,60,25,245), CLAY, outline=EDGE)
    d.line((22,61,22,242), CREAM)
    d.rectangle((372,91,377,180), CLAY, outline=EDGE)
    d.line((374,92,374,179), CREAM)
    d.rectangle((20,240,295,249), JADE, outline=EDGE)
    d.rectangle((21,239,294,242), CREAM, outline="#987e66")
    d.rectangle((37,235,150,246), GREEN, outline=EDGE)
    d.rectangle((39,233,148,238), CREAM, outline="#977f68")
    for x in (39,146):
        d.rectangle((x,224,x+2,236), JADE, outline=EDGE)
    # Two diagonal jambs flank a continuous tiled, brass-edged doorstep.
    d.polygon([(292,239),(314,221),(320,226),(295,248)], CLAY, outline=EDGE)
    d.line((293,239,314,222), CREAM, width=2)
    d.polygon([(350,192),(372,174),(377,180),(356,198)], CLAY, outline=EDGE)
    d.line((351,192,373,175), CREAM, width=2)
    d.polygon([(315,221),(350,192),(361,204),(326,234)], "#d4c1a0", outline="#947d65")
    d.line((324,230,357,202), LIGHT)
    # A woven mat follows the diagonal opening and stops inside the jambs.
    d.polygon([(296,208),(331,179),(343,192),(308,221)], "#69897a", outline="#536e61")
    for dx, dy in ((2,2),(9,10)):
        d.line((298+dx,207+dy,330+dx,181+dy), "#a7b39a")
    image.save(HERE / "room.png")


if __name__ == "__main__":
    room()
