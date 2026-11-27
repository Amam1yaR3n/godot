"""Hand-drawn tidal sandstone, with bands following its eroded front."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
art = Image.new("RGBA", (59, 29))
d = ImageDraw.Draw(art)
outline = [(2,13),(5,9),(11,6),(18,4),(24,4),(29,6),(34,6),(40,9),(45,10),(51,13),(53,16),(51,18),(44,19),(38,21),(30,21),(25,23),(13,24),(6,22),(3,19)]
d.polygon(outline,fill="#ac7960",outline="#826e59")
band = [(3,15),(10,17),(17,17),(22,15),(31,15),(35,16),(42,15),(50,15),(51,17),(43,17),(37,19),(31,18),(25,18),(20,20),(11,21),(5,19)]
d.polygon(band,fill="#dfc69b")
d.line([(6,19),(12,21),(20,20)],fill="#b89674")
d.polygon([(2,13),(6,9),(12,6),(18,4),(24,4),(29,6),(34,6),(40,9),(45,10),(51,13),(52,15),(44,16),(36,17),(30,15),(22,16),(17,18),(10,18),(4,16)],fill="#d2aa78",outline="#977d60")
d.polygon([(5,13),(9,9),(17,6),(23,5),(21,7),(15,8),(12,11),(8,12)],fill="#e6c895")
d.polygon([(22,14),(29,10),(33,9),(38,10),(33,12),(31,14)],fill="#c2996e")
# The projecting lip turns underneath at the overhang; the strata stay softer.
d.line([(4,16),(10,18),(17,18),(22,16),(30,15),(36,17),(44,16),(51,15)],fill="#947455")
d.line([(14,17),(17,14),(19,13),(20,11),(24,10)],fill="#b2906b")
d.line([(31,21),(32,19),(34,18)],fill="#926e54")
d.line([(42,14),(45,13),(47,13)],fill="#e3c08c")
art.save(HERE / "sprite.png")
shadow = Image.new("RGBA", art.size)
s = ImageDraw.Draw(shadow)
s.polygon([(3,19),(32,15),(53,16),(57,18),(51,21),(39,23),(25,26),(10,25)],fill=(107,80,57,46))
shadow.save(HERE / "shadow.png")
