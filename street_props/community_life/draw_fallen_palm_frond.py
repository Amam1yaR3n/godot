from native import Drawing, HONEY


def fallen_frond(name, dry):
    art = Drawing((48, 31), (24, 17))
    d = art.d
    outline = "#827054" if dry else "#607051"
    face = "#c1a474" if dry else "#99a373"
    for i, (x, y, length) in enumerate(
        [
            (9, 22, 7),
            (14, 19, 9),
            (19, 16, 11),
            (24, 14, 10),
            (29, 12, 9),
            (34, 10, 6),
            (38, 8, 5),
        ]
    ):
        curl = 2 if dry else 0
        d.polygon(
            [
                (x, y),
                (x + 1, y - length + 3),
                (x + 4, y - length),
                (x + 7, y - length + curl),
                (x + 4, y - length + 3),
                (x + 3, y - 2),
            ],
            face,
            outline,
        )
        if i != 3:
            d.polygon(
                [
                    (x, y),
                    (x + 5, y),
                    (x + length, y + 3),
                    (x + length + 1 - curl, y + 6),
                    (x + length - 2, y + 4),
                    (x + 3, y + 2),
                ],
                face,
                outline,
            )
    axis = [(2, 28), (9, 22), (19, 16), (29, 12), (38, 8), (46, 6)]
    d.line(axis, outline, 2)
    d.line(axis, HONEY if dry else "#b3b487")
    art.save(name, ground=True)


fallen_frond("FallenPalmFrond", False)
fallen_frond("DryPalmFrond", True)
