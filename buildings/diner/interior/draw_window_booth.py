"""A fixed pair of inward-facing diner seats with a pedestal table."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(85,42))
d=ImageDraw.Draw(im)
ink, red, shadow = "#865c50","#b97562","#a06555"
piping, glint = "#e1b398","#d8957c"
for right in (False,True):
    seat=Image.new("RGBA",(85,42))
    d=ImageDraw.Draw(seat)
    def poly(points,fill,edge=None):
        d.polygon([(84-x if right else x,y) for x,y in points],fill=fill,outline=edge)
    def line(points,fill):
        d.line([(84-x if right else x,y) for x,y in points],fill=fill)
    poly([(3,32),(26,32),(26,40),(24,41),(4,41),(3,39)],"#858780","#6c7069")
    line([(5,38),(23,38)],"#a9aba1")
    poly([(1,6),(4,2),(9,1),(12,3),(15,8),(15,18),(24,18),(28,23),
          (28,34),(26,37),(2,37),(0,34)], red,ink)
    poly([(12,17),(22,17),(27,20),(27,27),(13,27),(11,23)],"#c3856c",shadow)
    poly([(2,7),(5,3),(9,3),(12,7),(13,14),(13,25),(11,27),
          (8,22),(3,21)],"#c1816b",ink)
    line([(4,7),(6,4),(7,4),(7,20)],piping)
    line([(2,22),(6,22),(9,24),(11,28),(23,28),(26,30)],piping)
    line([(15,20),(23,20)],glint)
    # Shadows on the two seats still belong to the same northwest light.
    if right:
        d.line((59,23,61,20),fill=glint)
    bounds=(56,0,85,42) if right else (0,0,29,42)
    filename="booth_west.png" if right else "booth_east.png"
    seat.crop(bounds).save(Path(__file__).with_name(filename))
d=ImageDraw.Draw(im)
d.ellipse((35,33,49,39),fill="#aeb4ab",outline="#747d74")
d.line((37,35,40,34),fill="#dedfcb")
d.rectangle((40,23,44,35),fill="#aab2a8",outline="#757f77")
d.line((41,25,41,33),fill="#d3d7c7")
d.rounded_rectangle((23,9,61,26),3,fill="#b09577",outline="#89735e")
d.rounded_rectangle((23,8,61,23),3,fill="#e6d5b5",outline="#99846c")
d.line((26,10,57,10),fill="#f1e4ca")
d.line((25,24,59,24),fill="#cab69a")
im.save(Path(__file__).with_name("window_booth.png"))
