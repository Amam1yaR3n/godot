from native import Drawing, GREEN


def garden(name, wet):
    art = Drawing((93, 54), (46, 27))
    d = art.d
    sod = [
        (3, 28),
        (9, 18),
        (16, 14),
        (23, 17),
        (32, 16),
        (41, 10),
        (46, 6),
        (59, 4),
        (72, 7),
        (82, 13),
        (89, 23),
        (89, 32),
        (84, 39),
        (74, 43),
        (61, 43),
        (45, 49),
        (30, 50),
        (16, 47),
        (7, 40),
    ]
    mud = [
        (10, 29),
        (17, 21),
        (20, 18),
        (15, 12),
        (19, 11),
        (27, 17),
        (36, 17),
        (49, 10),
        (63, 9),
        (76, 14),
        (83, 22),
        (84, 29),
        (77, 34),
        (60, 36),
        (48, 40),
        (32, 44),
        (19, 41),
        (12, 36),
    ]
    d.polygon(sod, "#a1b78a")
    d.polygon(mud, "#9e8e74")
    basin = [
        (13, 31),
        (20, 23),
        (35, 22),
        (47, 15),
        (58, 12),
        (69, 14),
        (78, 19),
        (81, 25),
        (78, 31),
        (61, 34),
        (45, 39),
        (31, 42),
        (20, 38),
    ]
    d.polygon(basin, "#879e90" if wet else "#a7967e")
    for x, y, w in [(22, 27, 8), (41, 33, 11), (56, 17, 6), (65, 20, 7), (34, 37, 5)]:
        d.line((x, y, x + w, y), "#afc0a9" if wet else "#b19f84")
    for x, y in [(15, 35), (55, 14), (68, 37)]:
        for dx, h in [(-5, 6), (-2, 9), (2, 10), (4, 5)]:
            d.line(
                [(x + dx // 3, y), (x + dx // 2, y - h + 2), (x + dx, y - h)], GREEN, 2
            )
            d.point((x + dx, y - h), "#c0bd8c")
    for x, y, r in [(78, 37, 5), (70, 40, 3)]:
        d.ellipse((x - r, y - 3, x + r, y + 2), fill="#aba998", outline="#828575")
        d.line((x - 2, y - 2, x, y - 2), "#c5bfa7")
    art.save(name, ground=True)


garden("RainGarden", True)
garden("DryRainGarden", False)
