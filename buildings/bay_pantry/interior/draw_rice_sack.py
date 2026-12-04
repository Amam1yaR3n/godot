"""One tied rice sack, drawn at its window-display size."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (24, 23))
d = ImageDraw.Draw(image)
edge, fold, cloth = "#816a50", "#b49370", "#dfc9a1"
body = [(8,5),(15,5),(18,7),(20,10),(22,17),(21,19),(23,21),
        (22,22),(1,22),(0,21),(2,19),(2,15),(4,10),(6,7)]
d.polygon(body, fill=cloth, outline=edge)
d.polygon([(18,8),(20,11),(21,17),(19,20),(15,21),(12,21),(16,18)],fill="#cdb18a")
d.line((3,21,5,19,3,16),fill=fold)
d.line((18,21,20,19),fill=fold)
d.polygon([(4,10),(8,11),(17,11),(20,10),(21,15),(17,17),(7,17),(3,16)],
          fill="#789383",outline="#607d6c")
d.line((4,11,8,12,15,12), fill="#aac0a6")
d.line((9,16,12,13,15,13), fill="#e6c989")
d.point((11,13), fill="#f0d89c")
d.point((14,15), fill="#e6c989")
d.line((5,9,8,7), fill="#eddbb8")
d.polygon([(8,5),(5,2),(6,1),(9,2),(10,0),(13,0),(14,2),(17,1),(18,2),(15,5)],
          fill="#d7bd96",outline=edge)
d.line((8,2,10,4),fill="#ead3ac")
d.line((9,5,15,5), fill="#926e48")
d.line((14,6,16,8), fill="#a88355")
image.save(Path(__file__).with_name("rice_sack.png"))
