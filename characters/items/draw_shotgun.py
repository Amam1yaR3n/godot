"""Draw both native pixel layers from art/shotgun_concept.png.

Rear hand (23, 13), moving palm (49, 10), muzzle (73, 5).
The fore-end sprite is centered on its own palm anchor.
"""
from pathlib import Path

from PIL import Image, ImageDraw

out = Path(__file__).parent
edge, shadow, steel, glint = "#484551", "#59616b", "#829097", "#b7c1bb"
wood, walnut, amber, honey = "#624d47", "#916345", "#bd8653", "#e0af73"
body = Image.new("RGBA", (73, 21))
d = ImageDraw.Draw(body)

# Wide heel and slim wrist leave open space beneath the action.
d.polygon([(0, 9), (3, 6), (14, 6), (18, 8), (24, 8), (26, 11),
           (25, 14), (22, 17), (18, 17), (17, 15), (14, 15),
           (5, 19), (1, 20), (0, 19)], fill=wood, outline=edge)
d.polygon([(3, 8), (13, 7), (18, 9), (23, 9), (23, 12), (20, 15),
           (17, 13), (14, 13), (3, 17)], fill=amber)
d.line([(4, 8), (13, 8), (16, 9)], fill=honey)
d.line([(1, 10), (1, 18)], fill=shadow)
d.line([(4, 18), (13, 14), (17, 14)], fill=walnut)
d.line([(24, 15), (29, 15), (32, 12), (32, 10)], fill=edge)
d.line([(27, 10), (27, 12), (26, 13)], fill=shadow)

# Receiver, long uninterrupted barrel and shorter tube underneath.
d.polygon([(22, 4), (24, 2), (37, 2), (39, 3), (72, 3), (72, 6),
           (39, 6), (37, 10), (35, 11), (23, 11), (22, 10)], fill=edge)
d.rectangle((24, 4, 36, 9), fill=shadow)
d.rectangle((24, 4, 35, 6), fill=steel)
d.line((24, 3, 35, 3), fill=glint)
d.line((36, 4, 71, 4), fill=steel)
d.line((40, 4, 54, 4), fill=glint)
d.point((26, 8), fill=steel)
d.rectangle((36, 7, 60, 10), fill=edge)
d.line((37, 8, 59, 8), fill=steel)
d.rectangle((59, 5, 61, 9), fill=shadow)
d.point((60, 6), fill=steel)
body.save(out / "shotgun.png")

pump = Image.new("RGBA", (20, 8))
d = ImageDraw.Draw(pump)
d.polygon([(0, 2), (2, 0), (17, 0), (19, 2), (19, 5), (17, 7),
           (2, 7), (0, 5)], fill=wood, outline=edge)
d.rectangle((2, 1, 17, 5), fill=amber)
d.line((3, 1, 16, 1), fill=honey)
d.line((3, 3, 15, 3), fill=walnut)
d.line((4, 5, 16, 5), fill=walnut)
pump.save(out / "shotgun_pump.png")

# The spent hull tumbles in 45-degree steps around the center pixel of each cell.
shell_colors = {"e": edge, "r": "#a44d40", "l": "#d67b60", "b": "#e1b36d"}
shell_frames = [
    [".......", ".......", ".eeeee.", ".ebrre.", ".eeere.", ".......", "......."],
    [".......", "...ee..", "..elee.", ".elre..", ".ebee..", "..ee...", "......."],
]
shell_sheet = Image.new("RGBA", (7 * 8, 7))
for index, rows in enumerate(shell_frames):
    frame = Image.new("RGBA", (7, 7))
    pixels = ImageDraw.Draw(frame)
    for y, row in enumerate(rows):
        for x, color in enumerate(row):
            if color in shell_colors:
                pixels.point((x, y), fill=shell_colors[color])
    for quarter in range(4):
        shell_sheet.paste(frame, ((index + 2 * quarter) * 7, 0))
        frame = frame.transpose(Image.Transpose.ROTATE_90)
shell_sheet.save(out / "spent_shell.png")

# Receiver underside for the roll-in, open hold and roll-out poses.
gate_sheet = Image.new("RGBA", (19 * 4, 11))
for frame, opening in enumerate((0, 2, 4, 6)):
    gate = Image.new("RGBA", (19, 11))
    art = ImageDraw.Draw(gate)
    art.polygon([(0, 2), (3, 0), (16, 0), (18, 2), (18, 7),
                 (15, 10), (2, 10), (0, 8)], fill=edge)
    art.polygon([(1, 3), (3, 1), (15, 1), (17, 2), (16, 7),
                 (14, 9), (2, 9)], fill=steel)
    art.rectangle((3, 2, 15, 8), fill="#443c42")
    art.rectangle((4, 2, 14, 8 - opening), fill=shadow)
    art.line((4, 8 - opening, 14, 8 - opening), fill=glint)
    art.line((4, 9, 14, 9), fill=glint)
    gate_sheet.paste(gate, (19 * frame, 0))
gate_sheet.save(out / "shotgun_loading_gate.png")

# The brass end is next to the fingers; the red nose disappears into the port first.
live_shell = Image.new("RGBA", (11, 5))
art = ImageDraw.Draw(live_shell)
art.rounded_rectangle((0, 0, 10, 4), radius=1, fill="#613f3c")
art.rectangle((1, 1, 2, 3), fill="#d9a35f")
art.point((1, 1), fill="#f2d69a")
art.rectangle((3, 1, 9, 3), fill="#b64f41")
art.line((3, 1, 8, 1), fill="#e48965")
live_shell.save(out / "shotgun_live_shell.png")
