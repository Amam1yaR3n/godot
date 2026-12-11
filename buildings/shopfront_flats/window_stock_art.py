"""Merchandise for the bakery, florist and fishmonger in the three-bay frontage."""
from PIL import Image, ImageDraw
from window_stock import goods, on_shelf, prop


def pane(wall, counter):
    panel = Image.new("RGBA", (40, 27), wall)
    pen = ImageDraw.Draw(panel)
    pen.line((19, 0, 19, 24), fill="#7e8b81")
    pen.rectangle((0, 24, 39, 26), fill=counter)
    pen.line((0, 24, 39, 24), fill="#dacaaa")
    return panel


def bakery(style):
    panel = pane("#92998b", "#977859")
    if style == 0:
        on_shelf(panel, prop("buildings/cuban_bakery/interior/loaf_basket.png"), 0, 23)
    else:
        pen = ImageDraw.Draw(panel)
        pen.rectangle((0, 12, 20, 14), fill="#806854", outline="#6c5e4d")
        pen.line((1, 12, 19, 12), fill="#d3b493")
        on_shelf(panel, goods("Croissant"), 2, 11)
        on_shelf(panel, goods("Croissant"), 3, 23)
        on_shelf(panel, goods("RolledPaperBag" if style == 1 else "Sandwich"), 22, 23)
    return panel


def bouquet(pen, x, baseline, colors, tall):
    # Three cut stems overlap the folded lip of the galvanized flower bucket.
    for dx, rise, color in zip((-4, 1, 5), (4, 0, 3), colors):
        y = baseline - tall + rise
        pen.line((x, baseline-6, x+dx, y), fill="#4d7059")
        pen.polygon([(x+dx-3,y),(x+dx-1,y-3),(x+dx+2,y-2),
                     (x+dx+3,y+1),(x+dx,y+3),(x+dx-2,y+2)], fill=color, outline="#816957")
        pen.point((x+dx, y-1), fill="#f5d897")
    pen.polygon([(x-5,baseline-7),(x+5,baseline-7),(x+3,baseline),
                 (x-3,baseline)], fill="#97aaa0", outline="#546e65")
    pen.line((x-4,baseline-6,x+4,baseline-6), fill="#d0d5bb")


def florist(style):
    panel = pane("#929b88", "#93755f")
    pen = ImageDraw.Draw(panel)
    pink = ("#d88b78", "#e5b18f", "#d88479")
    yellow = ("#e6bd70", "#ecd4a0", "#d9a25f")
    if style == 0:
        bouquet(pen, 12, 23, pink, 20)
        bouquet(pen, 29, 23, yellow, 13)
    else:
        pen.rectangle((0, 17, 18, 23), fill="#ac8e6a", outline="#796650")
        pen.line((1, 18, 17, 18), fill="#cfb18b")
        bouquet(pen, 8, 16, yellow if style == 1 else pink, 13)
        bouquet(pen, 28, 23, pink if style == 1 else yellow, 19)
    return panel


def fish(pen, x, y, color):
    pen.polygon([(x,y),(x+3,y-3),(x+9,y-3),(x+13,y-1),(x+17,y-4),
                 (x+16,y+2),(x+13,y+1),(x+8,y+4),(x+3,y+3)],
                fill=color, outline="#526662")
    pen.line((x+4,y-2,x+8,y-2), fill="#d1d4ba")
    pen.point((x+2,y), fill="#495859")


def fishmonger(style):
    panel = pane("#879c98", "#758989")
    pen = ImageDraw.Draw(panel)
    pen.polygon([(0,18),(3,13),(36,13),(39,18),(39,23),(0,23)],
                fill="#bbcfca", outline="#617778")
    pen.line((1,20,38,20), fill="#e2e3ce")
    fish(pen, 2, 16, "#9baea9" if style != 1 else "#c68d77")
    if style == 0:
        fish(pen, 20, 13, "#cc967c")
    else:
        # The dock market's counter scale has a shallow pan and a round dial.
        pen.rectangle((24,14,35,17), fill="#94a79e", outline="#596e69")
        pen.rectangle((27,7,32,14), fill="#a4b6ac", outline="#667c74")
        pen.ellipse((26,6,33,13), fill="#e2dbc1", outline="#6e8278")
        pen.line((29,9,31,7), fill="#9d6b53")
        pen.polygon([(21,3),(38,3),(35,6),(24,6)], fill="#b6c6ba", outline="#63796f")
    return panel


def windows():
    frames = []
    for bread, flowers, seafood in ((0,0,0), (1,1,1), (2,0,1), (0,2,1), (1,2,0)):
        frame = Image.new("RGBA", (196, 27))
        for x, display in ((0,bakery(bread)), (78,florist(flowers)), (156,fishmonger(seafood))):
            frame.paste(display, (x, 0))
        frames.append(frame)
    return frames
