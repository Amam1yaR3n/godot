"""Kitchen service opening and a single glazed side plate at game resolution."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    frame = Image.new("RGBA", (89, 29))
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle((0, 0, 88, 28), 3, fill="#a9a79a", outline="#787c74")
    d.line((3, 1, 85, 1), fill="#dfdacc")
    d.rectangle((4, 4, 84, 21), fill="#8d8b7d", outline="#6d7269")
    d.line((5, 5, 83, 5), fill="#787c70")
    for x in (30, 59):
        d.line((x, 6, x, 19), fill="#838579")
    d.polygon([(5, 19), (83, 19), (88, 24), (87, 27), (1, 27), (0, 24)],
              fill="#bab7a5", outline="#7d8076")
    d.line((2, 24, 86, 24), fill="#e0decd")
    d.line((3, 26, 85, 26), fill="#9b9e90")
    frame.save(HERE/"service_pass.png")

    plate = Image.new("RGBA", (19, 7))
    d = ImageDraw.Draw(plate)
    d.ellipse((0, 1, 18, 6), fill="#bfbaa6", outline="#8e917e")
    d.ellipse((0, 0, 18, 5), fill="#e5dabc", outline="#aca993")
    d.arc((2, 0, 16, 4), 0, 180, fill="#a5ac91")
    d.line((5, 1, 12, 1), fill="#f2e8ce")
    plate.save(HERE/"side_plate.png")


if __name__ == "__main__":
    draw()
