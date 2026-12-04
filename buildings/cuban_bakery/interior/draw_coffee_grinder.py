"""Countertop grinder with a smoked hopper, dosing spout and metal catch cup."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (16, 30))
d = ImageDraw.Draw(image)
edge, enamel = "#5b665c", "#879b86"
d.rounded_rectangle((2,16,13,29), 2, fill=enamel, outline=edge)
d.rectangle((4,20,11,26), "#58645a")
d.rounded_rectangle((5,23,10,27), 1, fill="#c7c4aa", outline="#827f6e")
d.line((6,24,9,24), "#e5d7b9")
d.rectangle((1,27,14,29), enamel, outline=edge)
d.line((3,28,12,28), "#b8c3a8")
d.rounded_rectangle((1,14,14,20), 2, fill=enamel, outline=edge)
d.line((3,15,11,15), "#bcc7ab")
d.line((6,18,9,18), "#d9ceb1")
d.line((7,21,9,21), "#575a50")
d.rectangle((5,11,10,14), "#adae99", outline="#71786b")
d.polygon([(1,3),(14,3),(13,8),(10,12),(5,12),(2,8)], "#c7aa86", outline="#846e5b")
d.polygon([(3,7),(5,7),(6,8),(9,6),(12,7),(12,8),(10,11),(6,11)], "#8d6851")
d.line((4,4,4,6), "#edcf9e")
d.rounded_rectangle((0,0,15,4), 2, fill=enamel, outline=edge)
d.line((3,1,10,1), "#bfcaac")
image.save(Path(__file__).with_name("coffee_grinder.png"))
