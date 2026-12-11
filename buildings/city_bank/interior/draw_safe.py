"""Native City Bank safe. The cabinet stays anchored through all three states."""
from pathlib import Path

from PIL import Image, ImageDraw

FRAME = (60, 58)
INK = "#263235"
RECESS = "#303c3f"
FRAME_DARK = "#405154"
STEEL = "#617474"
EDGE = "#899794"
LIGHT = "#aab4aa"
BRONZE = "#70543b"
BRASS = "#b78c55"
GOLD = "#dcc08a"


def cabinet(d):
    # Flat enamel plates with a folded edge at the top and a low cast plinth.
    d.rectangle((9, 8, 55, 46), fill=FRAME_DARK, outline=INK)
    d.polygon([(9,9),(9,4),(11,2),(53,2),(55,4),(55,9)],
              fill="#718685", outline=INK)
    d.line([(10,7),(10,4),(12,3),(52,3)], fill=EDGE)
    d.line((10,8,54,8), fill="#586d6e")
    d.rectangle((8,9,56,13), fill="#53676a", outline=INK)
    d.line((10,10,54,10), fill=EDGE)
    d.line((10,14,10,44), fill="#6c7d7c")
    d.line((54,14,54,44), fill="#344447")
    d.polygon([(9,44),(55,44),(56,46),(56,48),(54,49),(10,49),(8,48),(8,46)],
              fill="#516366", outline=INK)
    d.line((10,45,54,45), fill=EDGE)
    d.line((10,48,54,48), fill=FRAME_DARK)
    for x in (12, 52):
        d.point((x,5), fill="#526566")


def hinges(d):
    for y in (18, 35):
        d.rounded_rectangle((11,y,15,y+5), radius=1, fill="#768382", outline=INK)
        d.line((12,y+1,12,y+4), fill=LIGHT)
        d.point((13,y+1), fill=EDGE)


def closed(d):
    # The shadow around the door is a single seam inside the cabinet frame.
    d.rounded_rectangle((13,13,52,43), radius=2, fill=INK)
    d.rounded_rectangle((15,14,51,42), radius=2, fill=STEEL)
    d.line([(16,39),(16,17),(18,15),(48,15)], fill=EDGE)
    d.line([(50,17),(50,39),(48,41),(17,41)], fill=FRAME_DARK)
    # A recessed rotary dial with four index marks and a raised brass knob.
    d.ellipse((19,20,34,35), fill=RECESS)
    d.ellipse((20,20,33,33), fill=BRONZE, outline=FRAME_DARK)
    d.ellipse((21,21,32,32), fill=BRASS)
    d.arc((21,21,32,32), 155, 275, fill=GOLD)
    for tick in [(26,22,26,23),(22,27,23,27),(30,27,31,27),(26,30,26,31)]:
        d.line(tick, fill=BRONZE)
    d.ellipse((24,24,29,29), fill="#947247", outline="#694f39")
    d.line([(25,26),(26,25),(27,25)], fill="#e5cc98")
    d.line((26,27,27,26), fill=BRONZE)
    d.line((26,20,27,20), fill=LIGHT)
    for x, y in ((18,17), (48,39)):
        d.point((x,y), fill="#475b5d")
        d.point((x,y-1), fill="#94a39a")
    # The elbow handle casts one step of shade onto the front plate.
    d.ellipse((38,23,43,29), fill=FRAME_DARK, outline=RECESS)
    d.line([(40,26),(46,26),(46,32)], fill=RECESS, width=3)
    d.line([(40,25),(46,25),(46,31)], fill=BRONZE, width=3)
    d.line([(40,25),(46,25),(46,30)], fill=BRASS)
    d.line((40,24,45,24), fill=GOLD)


def bundle(d, x, bottom, width, height):
    # The front paper edges and wrapping band turn over the top of the stack.
    y = bottom - height
    d.rectangle((x,y,x+width-1,bottom), fill="#718365", outline="#3b4e42")
    d.line((x+1,bottom-1,x+width-2,bottom-1), fill="#96a482")
    d.polygon([(x,y),(x+2,y-2),(x+width-1,y-2),(x+width-1,y)],
              fill="#afbc91", outline=None)
    d.line((x+3,y-2,x+width-2,y-2), fill="#ced2a8")
    d.line((x+3,y-1,x+4,y-1), fill="#788d69")
    d.point((x+width-3,y-1), fill="#788d69")
    if height >= 5:
        d.line((x+1,bottom-3,x+width-3,bottom-3), fill="#536e54")
    band = x + width//2
    d.polygon([(band,y),(band+1,y-2),(band+3,y-2),(band+2,y)], fill="#ebd6aa")
    d.rectangle((band,y+1,band+2,bottom-1), fill="#c6ae87")


def breached(d, filled):
    # The two shelf lips remain visible through the torn front plate.
    d.rectangle((13,13,52,43), fill="#232b30")
    d.polygon([(14,15),(18,18),(18,38),(14,42)], fill="#414b4e")
    d.polygon([(47,18),(50,15),(50,41),(47,38)], fill="#394044")
    for y in (28,41):
        d.polygon([(15,y),(18,y-3),(47,y-3),(50,y)], fill="#515e5d")
        d.line((15,y,50,y), fill="#84908a")
        d.line((16,y+1,49,y+1), fill="#384647")
    if filled:
        bundle(d,18,27,14,5)
        bundle(d,35,27,12,3)
        bundle(d,20,40,12,3)
        bundle(d,34,40,13,5)
    # Scorched enamel rises across the header where the upper plate tore away.
    d.polygon([(29,14),(34,11),(37,10),(40,6),(44,6),(48,4),(46,8),
               (43,10),(46,10),(41,14)], fill="#555b5c")
    d.polygon([(34,13),(40,9),(44,8),(42,11),(39,14)], fill="#414548")
    d.polygon([(13,13),(32,13),(29,15),(25,15),(22,19),(18,18),
               (15,23),(13,25)], fill="#726964", outline=INK)
    d.polygon([(14,14),(29,14),(25,15),(21,18),(18,17),(14,21)], fill=STEEL)
    d.line([(15,20),(18,17),(21,18),(25,15)], fill="#b5b5a4")
    d.polygon([(28,14),(34,12),(39,11),(35,14),(32,18),(30,16)],
              fill="#788587", outline=INK)
    d.line([(29,14),(32,15),(34,13)], fill=EDGE)

    # The right edge curls out from the frame, showing its dark reverse.
    d.polygon([(50,12),(54,13),(53,19),(54,23),(57,26),(56,30),
               (51,33),(49,37),(46,38),(47,34),(50,30),(53,28),
               (52,25),(48,23),(47,19)], fill="#574f4d", outline=INK)
    d.polygon([(50,14),(53,14),(51,19),(53,22),(56,25),(56,27),
               (51,24),(48,22),(48,19)], fill="#788686")
    d.line([(48,21),(50,23),(53,24),(56,26)], fill="#bdbaa6")
    d.line([(47,36),(49,32),(53,30),(55,28)], fill=EDGE)
    d.polygon([(46,44),(48,40),(52,39),(54,36),(53,41),(50,43),(48,46)],
              fill="#625d59", outline=INK)
    d.line([(47,44),(49,41),(52,40)], fill=LIGHT)
    d.rectangle((11,19,14,21), fill=RECESS)
    d.line((12,19,14,19), fill=EDGE)

    # A broken section lies face-up on the floor, foreshortening the brass dial.
    d.ellipse((2,48,32,56), fill=(42,39,34,72))
    d.polygon([(2,50),(5,44),(8,39),(13,40),(16,38),(19,41),
               (22,41),(23,44),(29,45),(28,49),(30,50),(26,53),
               (24,55),(18,54),(15,56),(9,55),(2,53)], fill="#4c4e4d", outline=INK)
    d.polygon([(3,50),(7,44),(9,40),(13,41),(16,39),(19,42),
               (22,42),(23,45),(28,46),(26,49),(28,50),(24,53),
               (18,52),(15,54),(9,53)], fill=STEEL)
    d.line([(4,49),(8,43),(9,41),(13,42)], fill=EDGE)
    d.line([(16,40),(19,43),(21,43),(23,46),(27,47)], fill="#c3bdab")
    d.line([(16,54),(18,52),(23,52)], fill="#a59c8c")
    d.polygon([(5,49),(7,47),(8,47),(7,50),(10,51),(8,52),(4,51)], fill="#525b5b")
    d.ellipse((9,42,20,50), fill=RECESS)
    d.ellipse((10,42,19,48), fill=BRASS, outline=BRONZE)
    d.arc((10,42,19,48), 170, 300, fill=GOLD)
    d.ellipse((13,44,16,46), fill=BRONZE)
    d.line((14,44,15,44), fill=GOLD)
    d.line([(21,48),(24,49),(23,51)], fill=BRONZE, width=2)
    d.line((21,48,24,49), fill=BRASS)
    d.polygon([(34,52),(37,49),(40,50),(39,52),(36,53)], fill=FRAME_DARK, outline=INK)
    d.line((35,51,37,50), fill=EDGE)


def frame(open_door=False, filled=False):
    im = Image.new("RGBA", FRAME)
    pen = ImageDraw.Draw(im)
    cabinet(pen)
    if open_door:
        breached(pen, filled)
    else:
        closed(pen)
        hinges(pen)
    return im


if __name__ == "__main__":
    poses = (frame(), frame(True, True), frame(True))
    atlas = Image.new("RGBA", (FRAME[0]*len(poses), FRAME[1]))
    for index, pose in enumerate(poses):
        atlas.paste(pose, (FRAME[0]*index, 0))
    atlas.save(Path(__file__).with_name("safe.png"))
