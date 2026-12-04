from native import HERE, Drawing, LEAF, GREEN, DARK_GREEN


def row(name, heads, pressed=False):
    art = Drawing((80, 24), (40, 18))
    d = art.d
    ridge = [
        (1, 14),
        (5, 10),
        (19, 10),
        (27, 9),
        (54, 10),
        (67, 9),
        (76, 11),
        (79, 15),
        (76, 20),
        (66, 21),
        (46, 20),
        (24, 21),
        (4, 20),
    ]
    d.polygon(ridge, "#b69775", "#987b60")
    for i, x in enumerate([11, 30, 49, 68]):
        y = 13 + i % 2
        if pressed:
            for dx, dy in ((-5, 1), (-1, 0), (4, 2)) if i in heads else ((0, 1),):
                d.polygon([(x+dx-3,y+dy),(x+dx-1,y+dy-2),(x+dx+4,y+dy-1),
                           (x+dx+2,y+dy+1),(x+dx-2,y+dy+2)], LEAF, GREEN)
                d.line((x+dx-1,y+dy+1,x+dx+2,y+dy-1), "#afb780")
        elif i in heads:
            for dx, dy in [(-4, -2), (1, -4), (4, -1), (2, 2), (-3, 2)]:
                d.ellipse(
                    (x + dx - 4, y + dy - 4, x + dx + 4, y + dy + 2),
                    fill=LEAF,
                    outline=DARK_GREEN,
                )
            d.ellipse((x - 5, y - 7, x + 5, y + 1), fill="#b2be86", outline=GREEN)
            d.arc((x - 3, y - 7, x + 4, y + 4), 180, 270, fill="#d9d6a2", width=2)
            d.line([(x + 2, y - 4), (x, y - 2), (x - 1, y)], "#8b9e71")
        else:
            d.polygon(
                [
                    (x - 6, y + 1),
                    (x - 3, y - 1),
                    (x + 1, y),
                    (x + 4, y - 2),
                    (x + 6, y),
                    (x + 2, y + 2),
                    (x - 3, y + 3),
                ],
                LEAF,
                GREEN,
            )
            d.rectangle((x - 1, y - 3, x + 1, y), fill="#c3ca94", outline=GREEN)
    if pressed:
        art.im.save(HERE / (name + "_pressed.png"))
    else:
        art.save(name, ground=True, pressed_texture=name + "_pressed.png" if heads else None)


row("CabbageRow", range(4))
row("CabbagePicked", [0, 2])
row("CabbageStubble", [])

row("CabbageRow", range(4), pressed=True)
row("CabbagePicked", [0, 2], pressed=True)
