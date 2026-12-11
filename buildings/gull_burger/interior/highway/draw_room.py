"""The highway dining room has its sea window above the east dining rail."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from buildings.gull_burger.interior.draw_room import shell

if __name__ == "__main__":
    shell(HERE / "room.png", window_left=249)
