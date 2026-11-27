"""Right-facing Uzi prop. Grip at (14, 15), flash origin at (38, 7).

Silhouette reference: Tiia Monto, Tampere Police Museum, CC BY-SA 3.0
https://commons.wikimedia.org/wiki/File:Uzi.jpg
Project palette reference: art/revolver_in_game.png
"""
from pathlib import Path

from PIL import Image

# A folded stock, a boxy receiver and a long central magazine stay visible
# around the rig's 8-pixel hand. Dots and trailing space are transparent.
rows = [
    "....ooo...................ooo",
    "...ohsso........oo.......ohsso",
    "...osddooooooooohsooooooossddo",
    "..ohhhhhhlllllllllllllllhhhhhho",
    "..ohmmmmmmmmmdddddddmmmmmmmmhho",
    "..ommmllllmmmsssssddmmmmssssssooo",
    ".oommmssssmmmdddddssmmmmmmmmoohhoooooo",
    ".osmmmmmmmmmmmmmmmmmoossssssoommhmmmmo",
    ".osssshhhhhhmsssssssowgwggwgoossdsssso",
    "oosssmmmmmmmssssssssogdgdgdgosssoooooo",
    "ohhhhssssssooossssssogdgdgdgoo",
    "ommmmmmmmmmoogwwggsooooooooo",
    "ossoooooooo.ogwwggo..s.....o",
    "oso.........ogwgggo..ss....o",
    "oso.........ogwgggo.......o",
    "oo..........ogggggoooooooo",
    "............osggggo",
    "............ooooooo",
    ".............ommsso",
    ".............ommsso",
    ".............ommsso",
    "............ossssso",
    "............ooooooo",
]
palette = {
    "o": "#494650",  # warm outline
    "l": "#c3c9c2", "h": "#a1afb1", "m": "#778893",
    "s": "#5d6976", "d": "#50545e",
    "w": "#968776", "g": "#72675f",
}
sprite = Image.new("RGBA", (max(map(len, rows)), len(rows)))
for y, row in enumerate(rows):
    for x, pixel in enumerate(row):
        if pixel != ".":
            sprite.putpixel((x, y), (*bytes.fromhex(palette[pixel][1:]), 255))
sprite.save(Path(__file__).with_name("uzi.png"))

# Preserve the short exposed base in the aim sprite. The rest of the straight
# magazine becomes visible below the hand only during the reload.
magazine = Image.new("RGBA", (7, 15))
for y, row in enumerate([".oooooo", ".olmmso", ".ohmsso"] + [".ommsso"] * 7):
    for x, pixel in enumerate(row):
        if pixel != ".":
            magazine.putpixel((x, y), (*bytes.fromhex(palette[pixel][1:]), 255))
magazine.paste(sprite.crop((12, 18, 19, 23)), (0, 10))
magazine.save(Path(__file__).with_name("uzi_magazine.png"))
sprite.paste((0, 0, 0, 0), (12, 18, 19, 23))
sprite.save(Path(__file__).with_name("uzi_empty.png"))
