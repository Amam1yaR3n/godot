from native import Drawing

art = Drawing((45, 18), (17, 14))
d = art.d
colors = [("#ac9d67", "#796f4c"), ("#ba936a", "#856b50"), ("#b97c62", "#895e4f")]
for x, y, index, side in [
    (7, 11, 2, 1),
    (12, 13, 0, -1),
    (19, 12, 1, 1),
    (22, 10, 0, -1),
    (11, 8, 2, 1),
    (17, 6, 1, -1),
    (5, 9, 1, -1),
    (10, 4, 0, 1),
    (26, 13, 0, 1),
    (32, 14, 2, -1),
    (37, 9, 1, 1),
    (41, 14, 0, 1),
]:
    face, edge = colors[index]
    points = [
        (x - 4 * side, y - 2),
        (x, y - 2),
        (x + 3 * side, y),
        (x + 4 * side, y + 2),
        (x, y + 2),
        (x - 3 * side, y),
    ]
    d.polygon(points, face, edge)
    d.line((x - 2 * side, y - 1, x + side, y), face)
art.save("SweptLeaves", ground=True)
