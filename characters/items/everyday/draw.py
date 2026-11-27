"""Draw one world sprite from its editable native-pixel pattern."""
import sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
name = sys.argv[1]
view = sys.argv[2] if len(sys.argv) > 2 else "pixels"
palette_text, pattern = (root / "art" / name / (view + ".txt")).read_text().strip().split("\n\n")
palette = {".": (0, 0, 0, 0)}
for line in palette_text.splitlines():
    key, color = line.split()
    palette[key] = (*bytes.fromhex(color), 255)
rows = pattern.splitlines()
assert all(len(row) == len(rows[0]) for row in rows)
sprite = Image.new("RGBA", (len(rows[0]), len(rows)))
sprite.putdata([palette[key] for row in rows for key in row])
filename = name if view == "pixels" else f"{name}_{view}"
sprite.save(root / (filename + ".png"))
