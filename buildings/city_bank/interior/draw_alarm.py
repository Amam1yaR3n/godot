"""Wall beacon at native resolution: armed, flashing and shattered."""
from pathlib import Path
from PIL import Image, ImageDraw


def front_beacon(lit=False, broken=False):
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    # The flange is seen against the wall; the lens projects toward the viewer.
    d.ellipse((2,3,23,22), fill=(48,40,40,85))
    d.ellipse((1,2,22,20), fill="#636063", outline="#403d40")
    d.arc((2,3,21,19), 165, 282, fill="#a7a29b")
    for x in (3,20):
        d.line((x,10,x,12), fill="#39393b")
        d.point((x,10), fill="#b3afa6")
    d.ellipse((4,4,19,20), fill="#50464a", outline="#423c40")
    if broken:
        d.ellipse((5,6,18,19), fill="#3f3a3d", outline="#715255")
        d.polygon([(5,11),(6,8),(8,11),(10,10),(9,14),(6,16)],
                  fill="#904952", outline="#643e45")
        d.polygon([(12,18),(13,14),(15,15),(18,11),(17,17),(15,19)],
                  fill="#96535a", outline="#633e46")
        d.line((10,14,12,12), fill="#a58b76")
        return im
    d.ellipse((4,5,19,21), fill="#923b45", outline="#63383e")
    d.ellipse((5,6,18,18), fill="#e95450" if lit else "#b84950")
    d.arc((6,7,17,18), 170, 260, fill="#ffe3bb" if lit else "#e79e97")
    d.ellipse((9,10,15,16), fill="#ffc58e" if lit else "#ad414a")
    d.line((10,19,15,19), fill="#fa7e71" if lit else "#b35a5c")
    return im


def side_beacon(lit=False, broken=False):
    im = Image.new("RGBA", (30, 24))
    d = ImageDraw.Draw(im)
    # The back face of the collar sits at the wall anchor in all three frames.
    d.rounded_rectangle((26, 3, 29, 22), 1, fill=(45,36,36,80))
    d.rounded_rectangle((24, 2, 28, 21), 1, fill="#59565a", outline="#343236")
    d.line([(25, 3), (26, 3), (27, 4)], fill="#97908b")
    d.line((27, 5, 27, 18), fill="#716b69")
    for y in (5,18):
        d.point((27,y), fill="#aaa296")
    if broken:
        d.ellipse((23, 4, 26, 19), fill="#3c3539", outline="#514049")
        d.polygon([(24,5),(25,9),(23,10),(19,7),(22,8),(21,5)],
                  fill="#85464e", outline="#58353b")
        d.line([(24,12),(21,12),(20,11)], fill="#a18870")
        d.polygon([(24,13),(25,16),(24,18),(21,18),(18,16),(21,16),(20,13),(23,15)],
                  fill="#8c4851", outline="#5d373d")
        return im
    dome = [(11,10),(12,8),(15,5),(18,4),(24,4),(25,6),(25,17),(24,19),
            (18,19),(15,18),(12,15),(11,13)]
    d.polygon(dome, fill="#eb514e" if lit else "#b7474b", outline="#62343b")
    d.polygon([(13,14),(16,16),(20,17),(23,16),(24,14),(24,17),(23,18),(18,18),(15,17)],
              fill="#c03540" if lit else "#903b46")
    d.line([(13,11),(14,9),(17,6),(20,6)], fill="#ffe4be" if lit else "#e7a29a")
    d.polygon([(15,12),(18,10),(21,10),(22,12),(20,14),(17,14)],
              fill="#ffc188" if lit else "#a73e46")
    return im


for name, draw in (("alarm", front_beacon), ("alarm_side", side_beacon)):
    frames = [draw(), draw(lit=True), draw(broken=True)]
    width, height = frames[0].size
    sheet = Image.new("RGBA", (width * len(frames), height))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * width, 0))
    sheet.save(Path(__file__).with_name(name + ".png"))
