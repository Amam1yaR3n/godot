"""Coastal grass with hanging, flattened spikelets."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (33, 35)


def draw():
    plant = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(plant)
    for stem in [[(9,31),(10,21),(13,12),(17,6),(21,3),(26,3)],
                 [(11,31),(16,23),(19,16),(23,12),(28,11)]]:
        d.line(stem, fill="#796d50")
    for x,y in [(16,7),(20,4),(25,3),(21,14),(26,11)]:
        d.line((x,y,x+1,y+2),fill="#827454")
        d.polygon([(x+1,y+1),(x+3,y+2),(x+4,y+6),(x+1,y+4)],
                  fill="#cfb375",outline="#8f7955")
        d.line((x+2,y+2,x+3,y+4),fill="#e5cd94")
    for tip,knee,shoulder,color in [
        ((2,19),(5,21),(8,24),"#83916a"),((17,12),(13,15),(9,22),"#97a47a"),
        ((24,19),(18,20),(14,23),"#7d9068"),((3,26),(6,26),(8,27),"#adac7e"),
        ((23,25),(18,25),(14,26),"#99a57a")]:
        d.polygon([(9,31),shoulder,knee,tip,(knee[0]+1,knee[1]+2),(12,31)],
                  fill=color,outline="#5c7054")
    plant.save(HERE/"sprite.png")
    shade = Image.new("RGBA", SIZE)
    d=ImageDraw.Draw(shade)
    d.ellipse((7,29,23,33), fill=(78,76,57,44))
    d.line([(11,31),(22,30),(28,31)],fill=(79,76,55,35))
    shade.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
