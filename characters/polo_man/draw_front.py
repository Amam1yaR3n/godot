"""Directional idle frames on one 80 px canvas. Reference: art/concept.png."""
from pathlib import Path

from PIL import Image, ImageDraw

frame = Image.new("RGBA", (80, 80))
draw = ImageDraw.Draw(frame)
outline = "#63574f"
cloth_shadow = "#849aa6"
cloth = "#a0b6c1"
shoulder_light = "#bfced1"
skin = "#f5cfa7"
skin_shadow = "#deae8d"
hair = "#a17c5d"
hair_light = "#c29a72"


def bands(rows, fill):
    """Each band runs from its left inset to the mirrored right edge."""
    for top, bottom, left in rows:
        draw.rectangle((left, top, 79 - left, bottom), fill=fill)


def draw_body():
    bands([(27, 27, 26), (28, 29, 22), (30, 31, 20), (32, 39, 19),
           (40, 45, 20), (46, 51, 21), (52, 57, 22), (58, 63, 23),
           (64, 67, 24), (68, 69, 26), (70, 71, 28)], outline)
    bands([(29, 29, 26), (30, 31, 23), (32, 33, 22), (34, 39, 21),
           (40, 45, 22), (46, 51, 23), (52, 57, 24), (58, 63, 25),
           (64, 66, 26), (67, 68, 28)], cloth)
    # Narrow top plane. The collar and head overlap its centre.
    bands([(29, 29, 26), (30, 31, 23), (32, 32, 22)], shoulder_light)
    bands([(67, 67, 27), (68, 69, 28)], cloth_shadow)


def save_hand():
    hand = Image.new("RGBA", (8, 8))
    brush = ImageDraw.Draw(hand)
    brush.ellipse((0, 0, 7, 7), fill=outline)
    brush.ellipse((1, 1, 6, 6), fill=skin_shadow)
    brush.ellipse((1, 1, 5, 5), fill=skin)
    hand.save(Path(__file__).with_name("hand.png"))


def draw_front_collar():
    draw.polygon([(29, 28), (50, 28), (48, 37), (43, 35),
                  (40, 39), (36, 35), (31, 37)], fill=outline)
    draw.polygon([(30, 29), (38, 31), (36, 33), (32, 35)], fill=shoulder_light)
    draw.polygon([(49, 29), (47, 35), (43, 33), (41, 31)], fill=shoulder_light)
    draw.polygon([(36, 31), (43, 31), (40, 36)], fill=skin_shadow)


def draw_head_outline():
    bands([(6, 7, 36), (8, 9, 32), (10, 11, 30), (12, 24, 29),
           (25, 27, 30), (28, 29, 32), (30, 31, 35)], outline)


def draw_front_head():
    draw_head_outline()
    bands([(10, 11, 34), (12, 13, 32), (14, 24, 31),
           (25, 26, 32), (27, 28, 34), (29, 29, 36)], skin_shadow)
    bands([(12, 13, 34), (14, 23, 31), (24, 25, 32), (26, 27, 34)], skin)
    # Draw the sweep and its single highlight as broad, stepped pixel clusters.
    draw.polygon([(31, 18), (31, 12), (33, 12), (33, 10), (36, 10),
                  (36, 8), (43, 8), (43, 10), (46, 10), (46, 12),
                  (48, 12), (48, 18), (46, 18), (46, 16), (44, 16),
                  (44, 14), (41, 14), (41, 15), (34, 15), (34, 18)], fill=hair)
    draw.rectangle((34, 11, 40, 12), fill=hair_light)
    draw.rectangle((37, 10, 42, 11), fill=hair_light)
    for x in (35, 43):
        draw.rectangle((x, 20, x + 1, 21), fill=outline)


def draw_back_collar():
    # Low rolled collar, seen behind the nape.
    bands([(28, 29, 30), (30, 32, 29), (33, 34, 31), (35, 35, 34)], outline)
    bands([(30, 31, 31), (32, 32, 32), (33, 33, 34)], shoulder_light)


def draw_back_head():
    draw_head_outline()
    bands([(8, 9, 36), (10, 11, 33), (12, 13, 32), (14, 23, 31),
           (24, 25, 32), (26, 26, 34)], hair)
    # One stepped highlight describes the crown above the short hairline.
    draw.rectangle((35, 11, 40, 12), fill=hair_light)
    draw.rectangle((38, 10, 43, 11), fill=hair_light)
    bands([(27, 27, 34), (28, 29, 35)], skin_shadow)


def draw_side_body():
    # A shallow shoulder turn leads into one gently tapered shirt front.
    draw.polygon([(32, 27), (46, 27), (49, 29), (51, 32), (51, 38),
                  (48, 66), (47, 69), (45, 71), (33, 71), (30, 69),
                  (28, 64), (26, 41), (26, 33), (28, 30)], fill=outline)
    draw.polygon([(32, 29), (45, 29), (48, 31), (49, 33), (49, 38),
                  (46, 66), (45, 68), (44, 69), (34, 69), (32, 67),
                  (30, 63), (28, 41), (28, 34), (30, 31)], fill=cloth)
    draw.polygon([(28, 35), (30, 31), (33, 29), (45, 29),
                  (47, 31), (34, 32), (30, 35)], fill=shoulder_light)
    draw.polygon([(32, 66), (35, 67), (46, 67), (44, 69),
                  (34, 69)], fill=cloth_shadow)


def draw_side_collar():
    draw.polygon([(32, 28), (47, 28), (50, 32), (49, 38),
                  (44, 35), (36, 34), (32, 32)], fill=outline)
    draw.polygon([(34, 29), (46, 30), (48, 32), (48, 35),
                  (44, 33), (36, 32)], fill=shoulder_light)


def draw_side_head():
    # The short horizontal step in front of the eye is the nose in profile.
    draw.polygon([(35, 6), (43, 6), (47, 8), (49, 11), (50, 14),
                  (50, 20), (51, 21), (51, 22), (50, 23), (49, 27),
                  (48, 30), (44, 31), (36, 31), (32, 28), (29, 24),
                  (28, 19), (28, 13), (30, 9)], fill=outline)
    draw.polygon([(34, 13), (46, 12), (48, 15), (48, 20), (49, 21),
                  (49, 22), (48, 23), (47, 27), (45, 29), (37, 29),
                  (33, 26), (31, 21)], fill=skin_shadow)
    draw.polygon([(39, 14), (47, 14), (48, 17), (48, 20), (49, 21),
                  (48, 22), (47, 26), (44, 27), (39, 26)], fill=skin)
    draw.polygon([(30, 14), (32, 10), (36, 8), (43, 8), (46, 10),
                  (48, 13), (47, 15), (43, 15), (41, 17), (40, 21),
                  (38, 21), (37, 19), (35, 19), (35, 22), (37, 23),
                  (35, 26), (32, 24), (30, 20)], fill=hair)
    draw.rectangle((32, 12, 38, 13), fill=hair_light)
    draw.rectangle((35, 10, 41, 11), fill=hair_light)
    draw.rectangle((46, 18, 47, 19), fill=outline)



def save_gait_cycle(running, directory=Path(__file__).parent):
    # Two contacts, weight transfers, passing poses and rises per full stride.
    # The head travels with the shoulders; the hem stays close to the ground.
    shoulder_drop = (0, 3, 0, -2, 0, 3, 0, -2)
    side_lean = (1, 3, 2, 0, 1, 3, 2, 0)
    if running:
        shoulder_drop = (0, 4, -1, -3, 0, 4, -1, -3)
        side_lean = (5, 8, 7, 5, 5, 8, 7, 5)
    # In this overhead view, a forward lean projects down the screen for
    # the front pose and up for the back pose. Keep the hem at the ground.
    pitch = {"front": 3, "back": -3, "side": 0}
    atlas = Image.new("RGBA", (80 * len(shoulder_drop), 80 * 3))
    for row, view in enumerate(("front", "back", "side")):
        with Image.open(directory / (view + ".png")) as idle:
            for phase, drop in enumerate(shoulder_drop):
                lean = side_lean[phase] if view == "side" else 0
                upper_shift = drop + (pitch[view] if running else 0)
                top = 32 + upper_shift
                bottom = 71 - (2 if running else 1) * int(drop < 0)
                pose = Image.new("RGBA", idle.size)
                pose.paste(idle.crop((0, 0, 80, 32)), (lean, upper_shift))
                for y in range(top, bottom + 1):
                    depth = (y - top) / (bottom - top)
                    source_y = 32 + round(39 * depth)
                    dx = round(lean * (1 - depth))
                    pose.paste(idle.crop((0, source_y, 80, source_y + 1)), (dx, y))
                atlas.paste(pose, (phase * 80, row * 80))
    atlas.save(directory / ("run.png" if running else "walk.png"))

if __name__ == "__main__":
    draw_body()
    shared_body = frame.copy()
    draw_front_collar()
    draw_front_head()
    frame.save(Path(__file__).with_name("front.png"))

    frame.paste(shared_body)
    draw_back_collar()
    draw_back_head()
    frame.save(Path(__file__).with_name("back.png"))

    frame.paste((0, 0, 0, 0), (0, 0, *frame.size))
    draw_side_body()
    draw_side_collar()
    draw_side_head()
    frame.save(Path(__file__).with_name("side.png"))

    save_hand()
    save_gait_cycle(running=False)
    save_gait_cycle(running=True)
