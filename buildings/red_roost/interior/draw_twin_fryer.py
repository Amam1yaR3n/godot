"""Twin oil wells and a removable wire basket, drawn at their in-game scale."""
from service_pixels import canvas, HERE, STEEL, RIM, DARK

body, d = canvas(59, 17)
d.polygon([(0,11),(3,5),(55,5),(58,11),(58,16),(0,16)], STEEL, outline=DARK)
d.line((3,6,54,6), "#dbd9c5")
for x in (4,24):
    d.polygon([(x,11),(x+2,6),(x+16,6),(x+17,11)], "#7f7962", outline="#667168")
    d.line((x+3,7,x+14,7), "#968869")
    d.line((x+2,11,x+16,11), "#dbd7bd")
for x in (45,49,53):
    d.line((x,7,x+1,10), RIM)
d.line((1,12,57,12), "#e0ddc8")
d.rectangle((2,14,56,15), "#9fa497")
body.save(HERE / "twin_fryer.png")

basket, d = canvas(30, 22)
wire, bright, shade = "#949f94", "#c8cbb7", "#67756c"
# The back wall and the near wall have separate rows of openings through to the oil.
d.line([(1,14),(4,9),(24,9),(26,14)], shade, width=2)
d.line((4,10,24,10), wire)
for x in (6,11,16,21):
    d.line((x,11,x-1,14), wire)
for x in (4,9,14,19,24):
    d.line((x,15,x,19), wire)
d.line((3,17,24,17), shade)
d.line([(1,14),(3,20),(23,20),(26,14)], shade, width=2)
d.line((4,19,23,19), wire)
d.line([(1,14),(3,9),(5,8),(23,8),(25,10),(26,14),(1,14)], shade, width=2)
d.line([(2,13),(4,9),(22,9)], bright)
d.line((2,14,25,14), bright)
# The doubled wire joins on either side of the back rim, leaving a gap below the grip.
d.line([(14,9),(15,6),(22,3)], shade, width=2)
d.line([(17,9),(18,7),(23,4)], bright)
d.line((21,4,28,1), "#45584c", width=4)
d.line((22,3,28,1), "#758674", width=2)
basket.save(HERE / "fryer_basket.png")
