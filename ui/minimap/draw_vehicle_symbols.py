"""Tintable dashboard symbols, drawn at two texels per HUD unit."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def car_front():
    tile = Image.new("RGBA", (22, 18))
    draw = ImageDraw.Draw(tile)
    draw.polygon([(2, 8), (4, 6), (6, 2), (7, 1), (14, 1), (15, 2),
                  (17, 6), (19, 8), (20, 9), (20, 13), (18, 14),
                  (3, 14), (1, 13), (1, 9)], fill="white")
    draw.polygon([(7, 3), (14, 3), (16, 7), (5, 7)], fill=0)
    draw.rectangle((1, 6, 3, 7), fill="white")
    draw.rectangle((18, 6, 20, 7), fill="white")
    draw.rectangle((3, 9, 6, 10), fill=0)
    draw.rectangle((15, 9, 18, 10), fill=0)
    draw.rectangle((8, 12, 13, 12), fill=0)
    draw.rectangle((3, 14, 5, 16), fill="white")
    draw.rectangle((16, 14, 18, 16), fill="white")
    return tile


def map_car(face_color, edge_color):
    face = car_front().getchannel("A")
    silhouette = face.copy()
    # Glass, lights and grille share a dark backing on both land and water.
    draw = ImageDraw.Draw(silhouette)
    draw.polygon([(7, 2), (14, 2), (17, 8), (4, 8)], fill=255)
    draw.rectangle((3, 9, 18, 12), fill=255)
    icon = Image.new("RGBA", face.size, edge_color)
    icon.putalpha(silhouette.filter(ImageFilter.MaxFilter(3)))
    icon.paste(face_color, mask=face)
    return icon


def fuel_pump():
    tile = Image.new("RGBA", (22, 18))
    draw = ImageDraw.Draw(tile)
    draw.rounded_rectangle((3, 1, 13, 15), radius=1, fill="white")
    draw.rectangle((5, 3, 11, 6), fill=0)
    draw.rectangle((2, 15, 14, 16), fill="white")
    draw.line([(15, 2), (19, 6), (19, 12), (18, 14), (16, 14),
               (15, 13), (15, 10), (13, 9)], fill="white", width=2)
    draw.rectangle((17, 6, 19, 8), fill="white")
    return tile


if __name__ == "__main__":
    sheet = Image.new("RGBA", (88, 18))
    sheet.paste(car_front(), (0, 0))
    sheet.paste(fuel_pump(), (22, 0))
    sheet.paste(map_car("#76e6d0", "#173133"), (44, 0))
    sheet.paste(map_car("#bdbdbd", "#303030"), (66, 0))
    sheet.save(Path(__file__).with_name("vehicle_symbols.png"))
