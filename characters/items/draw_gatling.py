"""Native side view and four rotor phases. Rear palm (11,16), front palm (33,6).

Silhouette reference: art/gatling_gtasa_reference.jpg, GTA: San Andreas,
Rockstar Games. https://www.grandtheftwiki.com/File:Minigun-GTASA-ingame.jpg
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
SIZE = (84, 30)
INK = "#343336"
SEAM = "#48494b"
STEEL = "#6b7576"
LIGHT = "#9ba7a1"
OLIVE = "#767861"
RIM = "#a1a18a"


def draw_frame(phase):
    frame = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(frame)

    # Project the flutes around the horizontal axis. The far tube is drawn first.
    profiles = [
        [(9, 0), (15, 0), (20, 1), (10, 2), (16, 3)],
        [(9, 0), (14, 0), (20, 1), (11, 2), (17, 3)],
        [(9, 0), (13, 0), (19, 1), (12, 2), (18, 3)],
        [(10, 0), (15, 0), (20, 1), (9, 2), (14, 3)],
    ]
    for y, depth in profiles[phase]:
        tip = 80 + (depth % 3)
        d.rectangle((32, y, tip, y + 2), fill=INK)
        d.line((34, y + 1, tip - 1, y + 1), fill=[SEAM, STEEL, LIGHT, STEEL][depth])

    def band(x, width):
        d.polygon([(x, 10), (x+2, 8), (x+width, 8), (x+width+1, 10),
                   (x+width+1, 20), (x+width-1, 22), (x+1, 22), (x, 20)],
                  fill=STEEL, outline=INK)
        d.line((x+2, 9, x+width-1, 9), fill=LIGHT)
        d.rectangle((x+1, 16, x+width, 20), fill=SEAM)

    band(52, 4)
    band(72, 4)

    # Back grip, low receiver and near-side circular housing.
    d.polygon([(2, 10), (6, 8), (18, 8), (19, 12), (14, 15),
               (12, 21), (8, 22), (7, 19), (9, 13), (2, 14)], fill=SEAM, outline=INK)
    d.line((4, 10, 14, 10), fill=STEEL)
    d.polygon([(11, 13), (17, 9), (31, 8), (40, 10), (43, 13), (43, 20),
               (38, 23), (22, 25), (12, 22)], fill=OLIVE, outline=INK)
    d.polygon([(13, 14), (18, 10), (31, 9), (38, 11), (32, 14)], fill=RIM)
    d.polygon([(28, 17), (34, 13), (41, 13), (41, 19), (37, 22), (28, 22)],
              fill=SEAM)
    d.line([(30, 17), (35, 14), (40, 14)], fill=STEEL)
    d.rounded_rectangle((9, 16, 27, 27), radius=4, fill=SEAM, outline=INK)
    d.line((14, 17, 21, 17), fill=STEEL)
    d.ellipse((19, 16, 30, 27), fill=OLIVE, outline=INK)
    d.arc((20, 17, 29, 26), 165, 280, fill=RIM)
    d.ellipse((23, 20, 26, 23), fill=SEAM)
    # The top handle bridges a genuinely transparent opening.
    d.polygon([(18, 10), (20, 4), (23, 2), (33, 2), (36, 4), (37, 10),
               (33, 10), (32, 6), (24, 6), (23, 10)], fill=STEEL, outline=INK)
    d.line((23, 3, 32, 3), fill=LIGHT)
    return frame


if __name__ == "__main__":
    sheet = Image.new("RGBA", (SIZE[0] * 4, SIZE[1]))
    for phase in range(4):
        sheet.paste(draw_frame(phase), (phase * SIZE[0], 0))
    sheet.save(ROOT / "gatling_spin.png")
