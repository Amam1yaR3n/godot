"""Materials and native pixel canvas shared by Red Roost's food-service props."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PAPER, CREAM = "#f5e4c5", "#ddc6a4"
RED, WINE = "#ba6858", "#8b4d46"
GOLD, CRUST, TOAST = "#e7bd79", "#d19a5f", "#976d49"
STEEL, RIM, DARK = "#b5b6a6", "#858a7e", "#5d665d"
BRASS, BRASS_SHADE = "#d3a76c", "#91734e"


def canvas(width, height):
    image = Image.new("RGBA", (width, height))
    return image, ImageDraw.Draw(image)
