"""Countertop foot positions and casing finishes for the jewelry shops' compact tills."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from cash_register import AGED_IRON, ENAMEL, OXBLOOD, SATIN_BRASS, compact_register
from pixel_furniture import opening_atlases


# The scene's sorting foot stays at the front of the desk. Each till sits on the worktop.
REGISTERS = {
    "magpie_silver": ((61, 30), "#b49a72", AGED_IRON),
    "morrow_trinkets": ((65, 29), "#9b9d9a", ENAMEL),
    "orla_gold": ((75, 21), "#c09a66", OXBLOOD),
    "shell_gallery": ((66, 16), "#b2ac96", ENAMEL),
    "taven": ((66, 27), "#bea06b", SATIN_BRASS),
}


def write_register(folder, desk):
    desk.save(folder / "cashier_desk.png")
    _, trim, housing = REGISTERS[folder.parent.name]
    opening_atlases(folder, "cashier", lambda opening, empty=False:
                    compact_register(opening, empty, trim=trim, housing=housing))
