from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUTPUT = Path(__file__).resolve().parents[1]

# The HUD theme draws the button around this native-pixel glyph.
mask = Image.new("1", (18, 18))
draw = ImageDraw.Draw(mask)
draw.ellipse((3, 3, 14, 14), fill=1)
for box in [(7, 1, 10, 5), (7, 12, 10, 16), (1, 7, 5, 10), (12, 7, 16, 10),
            (3, 3, 5, 5), (12, 3, 14, 5), (3, 12, 5, 14), (12, 12, 14, 14)]:
    draw.rectangle(box, fill=1)
draw.ellipse((6, 6, 11, 11), fill=0)
mask = mask.convert("L")
gear = Image.new("RGBA", mask.size)
gear.paste("#222222", mask=mask.filter(ImageFilter.MaxFilter(3)))
gear.paste("#efefef", mask=mask)
gear.save(OUTPUT / "gear.png")
