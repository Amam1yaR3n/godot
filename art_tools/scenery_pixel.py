"""Small native-pixel drawing surface for island scenery."""
from pathlib import Path
from PIL import Image, ImageDraw
from pixel_outline import ink_silhouette


class Scenery:
    def __init__(self, size):
        self.art = Image.new("RGBA", size)
        self.pen = ImageDraw.Draw(self.art)
        self.shadow = Image.new("RGBA", size)
        self.shade = ImageDraw.Draw(self.shadow)

    def ground_shadow(self, footprint, contact):
        self.shade.polygon(footprint, fill=(61, 71, 60, 48))
        self.shade.ellipse(contact, fill=(63, 63, 53, 72))

    def save(self, source, ink, materials=None):
        ink_silhouette(self.art, ink, materials)
        directory = Path(source).resolve().parent
        self.art.save(directory / "sprite.png")
        self.shadow.save(directory / "shadow.png")
