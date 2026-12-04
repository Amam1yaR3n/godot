"""Regenerate the scoped rifle and its matching cabinet, hand and magazine plates."""
from pathlib import Path
from runpy import run_path

if __name__=="__main__":
    run_path(str(Path(__file__).resolve().parents[2]/"buildings/ridge_arms/workbench/sniper/draw_parts.py"),run_name="__main__")
