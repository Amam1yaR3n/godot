"""BuckMe membership card faces, drawn directly on the phone's 120 × 81 grid."""
from pathlib import Path

from PIL import Image, ImageDraw

SIZE = (120, 81)


def blank(rim, metal, enamel, radius):
    image = Image.new("RGBA", SIZE)
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((0, 0, 119, 80), radius, fill=rim)
    pen.rounded_rectangle((1, 1, 118, 79), radius - 1, fill=metal)
    pen.rounded_rectangle((3, 3, 116, 77), max(1, radius - 3), fill=enamel)
    return image, pen


def silver_bay():
    image, p = blank("#405462", "#aac1c7", "#293f54", 6)
    p.line((6, 1, 108, 1), "#e1e7df")
    p.rectangle((4, 5, 115, 43), fill="#a6c1c7")
    # Two headlands, a distant pier, a few breaks in the surface of the bay.
    p.polygon([(4, 28), (10, 26), (16, 26), (22, 22), (28, 23), (37, 29),
               (49, 28), (55, 32), (4, 32)], fill="#809fa9")
    p.polygon([(69, 32), (82, 26), (93, 25), (104, 20), (115, 19), (115, 33)], fill="#708e99")
    p.rectangle((4, 32, 115, 48), fill="#608d9b")
    p.line((78, 31, 109, 31), "#546a72")
    for x in (82, 90, 99, 107):
        p.line((x, 32, x, 35), "#546e79")
    for x, y, width in [(9, 35, 8), (64, 35, 9), (98, 37, 13), (6, 43, 15),
                        (73, 40, 13), (88, 45, 9), (18, 47, 8), (52, 46, 12)]:
        p.line((x, y, x + width, y), "#8fb4ba")
    # Separate jib, mast, mainsail and hull. The narrow strip of sky is rigging space.
    p.line((49, 7, 49, 39), "#445866")
    p.polygon([(48, 8), (41, 9), (45, 11), (48, 10)], fill="#a4544c")
    p.polygon([(46, 13), (45, 31), (26, 33)], fill="#f2e9cf", outline="#657780")
    p.line([(29, 32), (43, 29), (45, 18)], "#d1cbb8")
    p.polygon([(51, 8), (70, 33), (51, 29)], fill="#fff4d9", outline="#667781")
    p.polygon([(52, 14), (66, 31), (52, 27)], fill="#e7d7b6")
    p.line((22, 38, 74, 35), "#f0e4c8")
    p.polygon([(20, 37), (44, 38), (75, 34), (69, 40), (58, 43), (30, 43)],
              fill="#324c60", outline="#263b50")
    p.line([(25, 38), (46, 40), (68, 37)], "#9aaeb0")
    p.line([(12, 42), (24, 42), (29, 44), (54, 44)], "#d2e0d6")
    p.line((4, 49, 115, 49), "#b4c9ca")
    return image


def golden_shore():
    image, p = blank("#674036", "#dcab57", "#502d38", 5)
    p.rounded_rectangle((2, 2, 117, 78), 3, outline="#f5d98e")
    p.rectangle((4, 4, 115, 48), fill="#d58e62")
    # The rays, striped setting sun and reflected light share one horizon.
    for top in (-48, 0, 31, 60, 91, 132):
        # Clip the rays to the picture window so the foil frame remains continuous.
        ray = Image.new("RGBA", (112, 45))
        ImageDraw.Draw(ray).polygon([(44, 31), (top, 0), (top + 4, 0)], fill="#edb777")
        image.alpha_composite(ray, (4, 4))
    p.ellipse((34, 18, 62, 45), fill="#ffe191")
    p.rectangle((4, 35, 115, 48), fill="#b87759")
    for x, y, w in [(32, 35, 31), (37, 37, 23), (32, 40, 21), (43, 42, 16), (37, 45, 13)]:
        p.line((x, y, x + w, y), "#f5c77a")
    # Striped lighthouse above the rocky point.
    p.polygon([(4, 34), (11, 30), (23, 30), (33, 37), (42, 40), (4, 40)], fill="#865449")
    p.line([(4, 37), (13, 34), (22, 34), (32, 38)], "#a96a51")
    p.polygon([(13, 30), (15, 14), (20, 14), (23, 31)], fill="#f3c47b", outline="#5b4041")
    p.rectangle((15, 21, 20, 24), fill="#9e4f43")
    p.rectangle((14, 13, 21, 15), fill="#563b40")
    p.rectangle((16, 10, 19, 12), fill="#ffe6a1")
    p.line([(14, 10), (17, 7), (21, 10)], "#634344")
    # A stepped waterfront hotel seen from the opposite shore.
    p.polygon([(60, 40), (72, 35), (88, 34), (99, 31), (115, 30), (115, 47)],
              fill="#744348")
    for x, top, width, bottom in [(72, 26, 12, 35), (83, 23, 9, 34),
                                   (92, 15, 13, 33), (105, 21, 10, 32)]:
        p.rectangle((x, top, x + width - 1, bottom), fill="#a76550")
        p.rectangle((x, top, x + 2, bottom - 1), fill="#f6cd85")
        p.line((x, top, x + width - 1, top), "#ffdc94")
        for wx in range(x + 4, x + width - 1, 4):
            p.line((wx, top + 3, wx, bottom - 3), "#67434a")
    p.rectangle((95, 11, 100, 16), fill="#f3c882")
    p.line((98, 7, 98, 12), "#7a4d44")
    p.line([(62, 39), (85, 36), (115, 34)], "#f2bd73")
    # Stepped border and shell clasp separate illustration and account balance.
    p.line([(4, 51), (10, 51), (13, 48), (107, 48), (110, 51), (115, 51)], "#ebbd70")
    p.polygon([(53, 47), (56, 44), (60, 43), (64, 44), (67, 47), (61, 51), (59, 51)],
              fill="#d69c56", outline="#815045")
    for x in (55, 59, 63, 66):
        p.line((60, 50, x, 45), "#ffe1a0")
    return image


def black_tide():
    image, p = blank("#161923", "#9a764d", "#171e27", 4)
    p.rounded_rectangle((2, 2, 117, 78), 2, outline="#e7c983")
    gold, bright = "#c9aa71", "#f7dfa1"
    # Large engraved breaker. The hook surrounds open black enamel.
    crest = [(5, 43), (15, 42), (24, 38), (32, 33), (42, 23), (50, 17),
             (57, 13), (66, 10), (76, 9), (85, 11), (91, 15), (95, 20),
             (95, 25), (93, 28), (88, 30), (91, 26), (90, 22), (87, 21),
             (87, 25), (84, 27), (85, 22), (82, 20), (77, 19), (71, 20),
             (65, 23), (61, 28), (60, 33), (63, 38), (70, 41), (80, 43),
             (90, 43), (100, 40), (109, 35), (114, 35), (114, 48), (5, 48)]
    p.polygon(crest, fill="#28505a", outline=gold)
    p.polygon([(15, 46), (32, 38), (49, 22), (62, 16), (70, 14),
               (63, 20), (55, 28), (51, 36), (53, 42), (60, 47)], fill="#356772")
    p.polygon([(34, 47), (45, 37), (51, 29), (60, 21), (55, 29),
               (53, 37), (57, 42), (66, 47)], fill="#234149")
    p.line([(19, 44), (29, 40), (46, 26), (56, 20), (65, 17)], "#83a296")
    p.line([(39, 47), (48, 39), (52, 31), (59, 23)], "#74978d")
    p.line([(70, 21), (65, 26), (63, 31), (64, 35), (70, 40)], gold)
    # Split foam into ivory lips separated by dark slivers.
    p.polygon([(49, 20), (57, 13), (66, 10), (76, 9), (85, 11),
               (90, 15), (87, 15), (83, 13), (79, 13), (78, 15),
               (74, 13), (68, 13), (63, 16), (60, 15), (55, 18)], fill=bright)
    p.line([(83, 17), (87, 17), (91, 20), (92, 23)], "#e8c38b")
    p.line([(7, 46), (14, 43), (22, 43), (29, 46), (33, 46)], gold)
    p.line([(80, 46), (91, 45), (102, 40), (107, 39), (111, 40)], "#97aa92")
    for x, y in [(94, 13), (99, 18), (98, 25), (77, 6)]:
        p.point((x, y), bright)
    for x, y, radius in [(24, 17, 3), (104, 24, 2), (36, 11, 1)]:
        p.line((x-radius, y, x+radius, y), gold)
        p.line((x, y-radius-1, x, y+radius+1), gold)
        p.point((x, y), bright)
    # Inlaid corners on all four sides and a central diamond seal in the rail.
    for ox, oy, sx, sy in [(4, 4, 1, 1), (115, 4, -1, 1),
                           (4, 76, 1, -1), (115, 76, -1, -1)]:
        p.line([(ox, oy+9*sy), (ox+9*sx, oy), (ox, oy), (ox, oy+9*sy)], gold)
        p.point((ox+2*sx, oy+2*sy), bright)
    p.line((7, 50, 112, 50), "#6e6352")
    p.polygon([(55, 50), (60, 47), (65, 50), (60, 53)], fill=gold)
    p.line([(57, 50), (60, 48), (62, 49)], bright)
    return image


if __name__ == "__main__":
    sheet = Image.new("RGBA", (SIZE[0] * 3, SIZE[1]))
    for index, face in enumerate((silver_bay(), golden_shore(), black_tide())):
        sheet.paste(face, (index * SIZE[0], 0))
    sheet.save(Path(__file__).with_name("buckme_cards.png"))
