"""Native HUD pixels. The handset design reference is in art/concept.png."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent
W, H = 150, 296
SLATE = "#46595e"
ARC = "#506468"
LOWER_ARC = "#485d62"
screen = Image.new("RGB", (W, H), SLATE)
d = ImageDraw.Draw(screen)
d.ellipse((-235, 187, 195, 490), fill=ARC)
d.ellipse((-280, 223, 168, 512), fill=LOWER_ARC)

phone = Image.new("RGBA",(W,H))
f = ImageDraw.Draw(phone)
# Side buttons have a dark seat and a thin metal face.
for x, y, h in [(1,61,8),(1,76,17),(1,98,17),(146,85,26)]:
    f.rounded_rectangle((x,y,x+2,y+h),1,fill="#242430")
    f.line((x+1,y+1,x+1,y+h-1),fill="#8a8594")
for bounds,r,color in [((3,1,146,294),16,"#23212c"),((4,2,145,293),15,"#a7a3aa"),
                       ((5,3,144,292),14,"#565661"),((6,4,143,291),13,"#201e29"),
                       ((7,5,142,290),12,"#100f19")]:
    f.rounded_rectangle(bounds,r,fill=color)
mask = Image.new("L",(W,H))
ImageDraw.Draw(mask).rounded_rectangle((9,7,140,288),11,fill=255)
phone.paste(screen,(0,0),mask)
chrome = Image.new("RGBA", (W, H))
f = ImageDraw.Draw(chrome)
f.rounded_rectangle((68,11,81,15),2,fill="#171522")
f.point((78,13),fill="#54526e")
ink = "#fff2e8"
for i in range(4):
    f.rectangle((108+i*2,16-i,108+i*2,16),fill=ink)
f.rounded_rectangle((119,12,128,16),1,outline=ink)
f.rectangle((121,14,125,14),fill=ink)
f.point((129,14),fill=ink)
f.rounded_rectangle((55,280,94,282),1,fill=ink)
chrome.save(OUT / "screen_chrome.png")
phone.alpha_composite(chrome)
phone.save(OUT/"handset.png")

# The same home screen seen over the character's shoulder, in the prop's casing.
front = Image.open(OUT.parent.parent / "characters/items/everyday/mobile_phone.png").convert("RGBA")
panel = ImageDraw.Draw(front)
panel.rectangle((1, 2, 7, 12), fill=SLATE)
panel.line((3, 4, 5, 4), fill="#b6c5c4")
panel.polygon([(1, 9), (7, 11), (7, 12), (1, 12)], fill=ARC)
front.save(OUT / "handheld_screen.png")

# Independent small silhouette for the map HUD.
icon = Image.new("RGBA",(26,28))
f = ImageDraw.Draw(icon)
f.rounded_rectangle((1,2,24,25),5,fill="#23212be8",outline="#181922")
f.rounded_rectangle((7,3,18,24),2,fill="#c4bbc5",outline="#171720")
f.rectangle((9,6,16,20),fill=SLATE)
f.rectangle((9,16,14,20),fill=ARC)
f.rectangle((15,17,16,20),fill=ARC)
f.line((12,22,14,22),fill="#4e4755")
icon.save(OUT/"launcher.png")
