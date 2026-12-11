"""Interior versions of the fitted doors in the tenants' entrance artwork.

The leaf, lock stile and rebate are drawn at their in-room sizes. Related shops use
the same manufacturer's hardware. Four-light sashes, reeded and etched panes are
opaque privacy glass on the staff side of the buildings.
"""

from draw import Door


def leaf(colors, width=29, height=51):
    door = Door(width, height, colors)
    door.casing()
    return door


def glazing(d, bounds, color="#91a7a0", glint="#c3ceba", reeded=False):
    x, y, r, b = bounds
    p = d.draw
    p.rectangle(bounds, fill=d.dark)
    p.rectangle((x + 1, y + 1, r - 1, b - 1), fill=color)
    if reeded:
        for k in range(x + 2, r - 1, 3):
            p.line((k, y + 2, k, b - 2), glint)
    else:
        p.line((x + 3, y + 6, x + 6, y + 3), glint)
        p.point((x + 3, y + 8), glint)
    p.line((x + 1, b + 1, r, b + 1), d.light)


def kick(d, bounds, color, light):
    x, y, r, b = bounds
    d.draw.rectangle(bounds, fill=color, outline=d.dark)
    d.draw.line((x + 1, y + 1, r - 1, y + 1), light)
    for a in (x + 2, r - 2):
        d.draw.point((a, b - 1), d.dark)


def bay_pantry():
    # Amber stile, square paper-window and recessed foot panel of PantryDoor.
    d = leaf("#564c3e #796143 #a98a63 #c4a87d #b9aa83")
    glazing(d, (6, 7, 22, 26), "#839d8c", "#c2cbb0")
    d.draw.rectangle((9, 18, 17, 22), fill="#d8c7a4", outline="#a58a60")
    d.draw.line((11, 20, 15, 20), "#a98557")
    d.panel((6, 35, 22, 45), "#9b7a53")
    d.mortise(21, 26, "#a9a795", "#dbd5bc")
    return d


def citrus_market():
    # Market's oak crates, green shutters and shallow framed staff-door window.
    d = leaf("#515747 #6c7960 #89977a #bdc3a6 #b7a17c")
    glazing(d, (7, 8, 21, 20), "#9cae96", "#d1d5b6")
    d.draw.line((14, 9, 14, 19), d.dark)
    for x in (9, 14, 19):
        d.draw.line((x, 35, x, 45), "#738368")
    d.mortise(21, 25, "#baa67d", "#deceac")
    return d


def corner_mart():
    d = leaf("#534f45 #766c57 #aa9b78 #cebf98 #a59e85")
    glazing(d, (5, 5, 23, 29), "#8da79c", "#c0d0bf")
    d.draw.rectangle((8, 18, 18, 24), fill="#d5c5a2", outline="#9b775f")
    d.draw.line((10, 20, 16, 20), "#a36550")
    kick(d, (5, 39, 23, 46), "#989d90", "#c1c3aa")
    d.mortise(21, 27, "#a7a898", "#e0d3b8")
    return d


def fresh_supermarket():
    # Cream metal stiles and the split panes of the Fresh Market vestibule.
    d = leaf("#505a50 #6b7767 #a0ae97 #c6cbb2 #b9bda5", 31, 52)
    glazing(d, (6, 6, 24, 29), "#8ea797", "#c1ceb5")
    d.draw.line((15, 7, 15, 28), d.dark, width=2)
    d.draw.line((7, 23, 23, 23), "#d5cfac")
    kick(d, (5, 41, 25, 48), "#8c9b87", "#b9c1ac")
    d.mortise(23, 29, "#a4a995", "#d2d4bd")
    return d


def cuban_bakery():
    # The painted teal leaf and tall brass pull of La Miga's own kitchen entrance.
    d = leaf("#4e574b #516d61 #738d76 #a4b094 #b4a17e")
    glazing(d, (6, 6, 22, 25), "#829e91", "#becebc")
    d.panel((6, 32, 22, 45), "#688473")
    d.mortise(21, 25, "#b9a472", "#dfc995")
    return d


def concha_bakery():
    # Concha uses La Miga's actual FrontDoor in a pale plaster and biscuit-wood surround.
    d = leaf("#68594b #8a715a #ae9273 #d7c0a0 #b6aa93", 27, 49)
    glazing(d, (5, 7, 21, 25), "#a6b8a4", "#dbd8ba", True)
    d.panel((6, 33, 20, 43), "#b99c79")
    d.mortise(19, 24, "#b99e75", "#ead7ad")
    return d


def diner():
    d = leaf("#505854 #687d77 #92a59a #b4beb0 #aaa995")
    glazing(d, (6, 5, 22, 26), "#8ca79e", "#c3d3c2")
    kick(d, (5, 34, 23, 45), "#a6ada4", "#ccd0bc")
    d.draw.line((7, 36, 20, 36), "#8b9990")
    d.mortise(21, 25, "#acb3a6", "#dedfcb")
    return d


def gull_burger():
    # Retain the narrow metal leaf, tall viewing pane and brass-coloured hardware.
    d = leaf("#57564b #72766a #96a297 #b3beb0 #c1ad80", 27, 49)
    glazing(d, (6, 6, 20, 26), "#819992", "#bacbb8")
    d.draw.line((5, 34, 21, 34), "#bd9a76")
    kick(d, (5, 40, 21, 45), "#969d8f", "#bbc2ae")
    d.mortise(19, 25, "#b49466", "#dec18a")
    return d


def red_roost():
    d = leaf("#5d5149 #746a5d #a8ada1 #cdc7b1 #b3997b")
    glazing(d, (6, 6, 22, 24), "#8ca79d", "#b7c9b8")
    d.draw.rectangle((5, 27, 23, 32), fill="#98695d", outline="#78584d")
    kick(d, (5, 40, 23, 46), "#9caaa0", "#c4ccba")
    d.mortise(7, 29, "#a5aa99", "#dfd2b5", left=True)
    return d


def produce_market():
    d = leaf("#455b50 #577968 #799a84 #a6b8a1 #b8a27c")
    glazing(d, (6, 6, 22, 24), "#789b91", "#b8c9b5")
    d.draw.rectangle((8, 16, 19, 21), fill="#d6c9a4", outline="#86866d")
    d.draw.line((10, 18, 17, 18), "#bf9767")
    d.panel((6, 34, 22, 45), "#7b9980")
    d.mortise(21, 25, "#a6a38b", "#d8cfad")
    return d


def marlin_liquors():
    # Fluted amber wood and diamond inlay from the bottle shop entrance.
    d = leaf("#594d40 #805f44 #a6825c #c2a178 #c5a16d")
    d.panel((5, 6, 23, 46), "#b29770")
    for x in (9, 19):
        d.draw.line((x, 9, x, 43), "#94714d")
    d.draw.line((6, 23, 21, 23), "#8b714f")
    d.draw.polygon(
        [(14, 17), (18, 23), (14, 29), (10, 23)], fill="#caac77", outline="#90714d"
    )
    d.mortise(21, 27, "#c09c65", "#e3c892")
    return d


def palm_rx():
    d = leaf("#54584b #706951 #9a8469 #b9a88b #b8af91", 25, 50)
    glazing(d, (5, 5, 19, 31), "#97a895", "#c9ceaf")
    d.panel((5, 35, 19, 44), "#9c876c")
    d.mortise(17, 26, "#a49e82", "#dbd0af")
    return d


def bayview_hospital():
    # The hospital's blue-grey metal and the horizontal privacy band on the lobby doors.
    d = leaf("#58676a #778a89 #aab9af #cbd3c4 #abbbb5", 27, 51)
    glazing(d, (6, 6, 20, 28), "#8eaaa8", "#c2d4c8")
    d.draw.rectangle((7, 21, 19, 24), fill="#c9d4c8")
    kick(d, (5, 38, 21, 46), "#95a5a0", "#c0ccc0")
    d.mortise(19, 27, "#a4b2aa", "#dce1d1")
    return d


def community_clinic():
    d = leaf("#535f53 #768477 #a8b39f #c9ceba #b5b7a1", 25, 48)
    glazing(d, (5, 7, 19, 23), "#98ada0", "#cfd7c2")
    d.draw.line((6, 18, 18, 18), "#cbd4c0", width=2)
    kick(d, (5, 37, 19, 43), "#a1aa99", "#c6caba")
    d.mortise(17, 24, "#9eaa9d", "#d6d9c8")
    return d


def ridge_arms():
    # Ribbed translucent upper pane and solid lower slab of the Ridge Arms stockroom.
    d = leaf("#645647 #8b7b65 #bcaa8a #d2bea0 #ad9372", 24, 46)
    glazing(d, (5, 6, 18, 25), "#9da99a", "#c1c7b1", True)
    d.panel((5, 30, 18, 40), "#bdac8f")
    d.mortise(16, 23, "#a39577", "#d3c4a0")
    return d


def sloop_tavern():
    # SloopDoor's octagonal porthole, brass rim and dark wooden foot rail.
    d = leaf("#514b41 #796149 #a48766 #c1a37c #b89b64", 26, 49)
    p = d.draw
    for x in (8, 17):
        p.line((x, 6, x, 43), "#927658")
    ring = [(9, 8), (16, 8), (20, 12), (20, 17), (16, 21), (10, 21), (6, 17), (6, 12)]
    p.polygon(ring, fill=d.trim, outline=d.dark)
    p.ellipse((9, 11, 17, 18), fill="#8fa4a0", outline=d.dark)
    p.line((10, 15, 13, 12), "#c8cbbb")
    p.line((6, 41, 20, 41), d.dark, width=2)
    d.mortise(18, 26, "#b49a67", "#e1c78e")
    return d


def walkup_coffee():
    # Four-light green sash and fluted base of Copper Cup's street door.
    d = leaf("#4c594b #627960 #8d9e81 #b0b79b #bbab82", 27, 49)
    for x in (6, 14):
        for y in (6, 14):
            glazing(d, (x, y, x + 6, y + 6), "#86a398", "#b3c7af")
    for x in (7, 12, 17):
        d.draw.line((x, 31, x, 43), "#728a70")
        d.draw.line((x + 1, 32, x + 1, 43), "#a1ac8c")
    d.mortise(19, 23, "#b0a071", "#dbcb9d")
    return d


MODELS = (
    bay_pantry,
    citrus_market,
    corner_mart,
    fresh_supermarket,
    cuban_bakery,
    concha_bakery,
    diner,
    gull_burger,
    red_roost,
    produce_market,
    marlin_liquors,
    palm_rx,
    bayview_hospital,
    community_clinic,
    ridge_arms,
    sloop_tavern,
    walkup_coffee,
)
