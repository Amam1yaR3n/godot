"""Regenerate the native factory carbine and inventory sprites from the shared pixel artwork."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    source = Path(__file__).resolve().parents[2] / "buildings/ridge_arms/workbench/carbine/draw_parts.py"
    runpy.run_path(str(source))["export_factory"]()
