"""Draw one editable stock pattern into its native-size PNG."""
from pathlib import Path
import argparse
from PIL import Image


def draw(pattern):
    palette_source, pixels = pattern.read_text().strip().split("\n\n")
    palette = {".": (0,0,0,0)}
    for line in palette_source.splitlines():
        key, color = line.split()
        palette[key] = tuple(bytes.fromhex(color)) + (255,)
    rows = pixels.splitlines()
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError(f"Inconsistent row width in {pattern}")
    image = Image.new("RGBA",(width,len(rows)))
    image.putdata([palette[key] for row in rows for key in row])
    image.save(pattern.with_suffix(".png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pattern", type=Path)
    draw(parser.parse_args().pattern)
