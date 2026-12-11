"""Cash case in hand, and the open case during the vault handoff."""
from pathlib import Path
from PIL import Image, ImageDraw

here = Path(__file__).resolve().parent
notes = Image.open(here.parents[1] / "characters/items/cash/banknotes.png")
sheet = Image.new("RGBA", (72, 30))
for i in range(3):
    im = Image.new("RGBA", (24, 30))
    p = ImageDraw.Draw(im)
    p.rounded_rectangle((7, 2, 16, 10), 2, outline="#35403a", width=2)
    p.line((9, 3, 14, 3), fill="#737b6b")
    p.rounded_rectangle((0, 8, 23, 24), 2, fill="#537062", outline="#32463d")
    p.line((2, 9, 21, 9), fill="#82967b")
    p.line((1, 13, 22, 13), fill="#354d40")
    for x in (2, 19):
        p.rectangle((x, 10, x+2, 11), fill="#bd9c60")
        p.line((x, 22, x+2, 22), fill="#ad8d53")
    p.rectangle((10, 12, 13, 16), fill="#d9b773", outline="#786541")
    if i:
        p.rounded_rectangle((1, 15, 22, 27), 2, fill="#293e34", outline="#39483c")
        if i == 1:
            im.alpha_composite(notes, (4, 16))
        p.rectangle((1, 24, 22, 27), fill="#526b58", outline="#34493e")
    sheet.paste(im,(i*24,0))
sheet.save(here/"cash_case.png")
