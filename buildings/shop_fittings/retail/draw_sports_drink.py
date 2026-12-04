"""One squeeze bottle with an orange valve, lime drink and lightning label."""
from pathlib import Path
from PIL import Image

palette = {
    ".": (0, 0, 0, 0),
    "K": "#49493b", "o": "#cf783a", "O": "#edaa59", "b": "#925739",
    "s": "#497969", "t": "#6ca38a", "h": "#b8d1ac",
    "l": "#a6b564", "g": "#85974f", "L": "#c4ca7e",
    "w": "#eee4bd", "a": "#c2bfa5",
}
rows = [
    "....KKK....",
    "....KOK....",
    "..KKKobKK..",
    "..KOOooob..",
    "..KbobobK..",
    "...KsssK...",
    "..KhttssK..",
    ".KhhhtttsK.",
    "KthttttttsK",
    "KtLLLLllgsK",
    ".KawwwwasK.",
    ".KaawwassK.",
    ".KawwawasK.",
    ".KawwaaasK.",
    "KtLwllggssK",
    "KtLLllggssK",
    "KtllllggssK",
    ".KsgggggsK.",
    "..KKKKKKK..",
]
im = Image.new("RGBA", (len(rows[0]), len(rows)))
for y, row in enumerate(rows):
    assert len(row) == im.width
    for x, key in enumerate(row):
        im.paste(palette[key], (x, y, x + 1, y + 1))
im.save(Path(__file__).with_name("sports_drink.png"))
