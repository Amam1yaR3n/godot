from tile_art import atlas, draw, rotations, tile

patch = tile()
p = draw(patch)
p.polygon(
    [(3, 5), (26, 5), (28, 7), (28, 25), (3, 25)], fill="#bdc3b7", outline="#a2aa9d"
)
p.line((4, 6, 25, 6), fill="#cdd0c1")
p.line((8, 20, 10, 20), fill="#b4bcaf")
rub = tile()
p = draw(rub)
for x, y in [(0, 0), (6, 3)]:
    p.line(
        [
            (4 + x, 24 + y),
            (9 + x, 22 + y),
            (14 + x, 18 + y),
            (18 + x, 13 + y),
            (20 + x, 8 + y),
        ],
        fill=(91, 96, 84, 110),
        width=2,
    )
    p.line((20 + x, 7 + y, 21 + x, 4 + y), fill=(91, 96, 84, 65))
sand = tile()
p = draw(sand)
for x, y, w, c in [
    (5, 4, 2, "#dfc49b"),
    (8, 6, 2, "#e7d0aa"),
    (2, 8, 1, "#dac19c"),
    (11, 10, 1, "#d2b48c"),
    (15, 12, 2, "#e6cda6"),
    (7, 12, 1, "#dbc099"),
    (17, 19, 1, "#e5cba4"),
    (23, 23, 1, "#dcc29d"),
]:
    p.line((x, y, x + w - 1, y), fill=c)
tiles = [patch] + rotations(rub) + rotations(sand)
atlas("18_wear", tiles)
