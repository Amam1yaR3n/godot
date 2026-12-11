"""H2 Carbon with a faceted nose, central projector, exposed trellis and asymmetric silencer."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collector_motorcycle_art import (
    CARBON,
    GLASS,
    LEATHER,
    METAL,
    finish,
    running_gear,
    shell,
    side_face,
    tube,
)
from vehicle_art import BULB, TAIL

MIRROR = ("#484951", "#727785", "#a7adb7")
LIME = ("#5a763b", "#8caa4a", "#c0cd69")
AXLES = (-17, 16.8)
GRIP = (7.2, 7.1, 23.5)


def kawasaki(phase):
    m = running_gear(phase, AXLES, 7.3, GRIP, 11.3, METAL)
    shell(
        m,
        [(-7, 3.4, 6.5, 15.8), (0, 4.5, 5.2, 16.3), (9.7, 3.9, 6.1, 17.9)],
        CARBON,
        "#35363d",
    )
    shell(
        m,
        [(-23, 1.5, 21.4, 23.6), (-18, 4.4, 18.3, 24), (-12, 4.3, 15.3, 20.5)],
        MIRROR,
        "#42434b",
    )
    shell(
        m,
        [(-15, 3.8, 17, 20.7), (-9, 3.8, 16, 19), (-4, 3.4, 16.7, 19.3)],
        LEATHER,
        "#36353c",
    )
    shell(
        m,
        [
            (-5, 3.3, 16.2, 20),
            (-2.5, 5.1, 16.5, 23.5),
            (3.8, 6.25, 17.3, 25.2),
            (8.1, 4.5, 18.4, 23.6),
        ],
        MIRROR,
        "#434650",
    )
    m.cylinder((0, 3.3, 25.3), 1.2, 1.2, 0.3, "z", METAL, 12)
    shell(
        m,
        [
            (9, 4.2, 17.3, 25.3),
            (13, 6.65, 16.5, 24.8),
            (17, 6.8, 15.7, 23.7),
            (21, 2.1, 16.8, 20.8),
        ],
        MIRROR,
        "#43444e",
    )
    shell(
        m,
        [
            (9.6, 3.6, 24.1, 29.4),
            (12.1, 4.2, 24, 28.7),
            (16.8, 3.3, 22.1, 25.1),
            (19.9, 1.3, 20.6, 22),
        ],
        GLASS,
        "#454956",
    )
    shell(
        m,
        [(11.8, 2, 13, 14.6), (16.8, 2.85, 14.3, 15.8), (22, 1.6, 11.6, 13.2)],
        CARBON,
        "#42414b",
    )
    for s in (-1, 1):
        # Each member ends at a common welded node; openings expose the motor casting.
        nodes = [
            (s * 4.6, -13, 16.7),
            (s * 5, -4.1, 17.1),
            (s * 4.7, -1.3, 9),
            (s * 5.5, 5.7, 18.1),
            (s * 4.9, 10.1, 19.1),
        ]
        for i, j in [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (3, 4)]:
            tube(m, nodes[i], nodes[j], 0.77, LIME)
        m.part("#42434a")
        side_face(
            m,
            s,
            [
                (6.5, 15.1, 22.7),
                (6.0, 8.4, 22.5),
                (5.5, 4.8, 19.0),
                (6.25, 10.2, 19.4),
                (5.1, 10.7, 12.0),
                (3.9, 7.8, 7.4),
                (4.3, 12.2, 8.9),
                (6.75, 17.7, 20.4),
            ],
            MIRROR,
        )
        m.detail()
        side_face(
            m,
            s,
            [
                (2, 20.9, 19.25),
                (5.95, 18.5, 20.1),
                (6.55, 17.3, 21.9),
                (3.2, 19.8, 21.1),
            ],
            CARBON[0],
        )
        side_face(
            m,
            s,
            [(2.1, 20.85, 21.1), (6.5, 17.25, 22.35), (6.2, 17.35, 22.7)],
            "#c1c4cb",
        )
        side_face(m, s, [(3.3, 16, 24.3), (4.15, 12.7, 26), (4.3, 13.0, 25.5)], LIME[2])
        tube(m, (s * 4.8, 12, 24), (s * 9, 10.5, 27.5), 0.52, CARBON)
        m.box(s * 9 - 1.5, 9.4, 27, 3, 2.4, 1.8, MIRROR)
    m.part()
    m.cylinder((0, 20.25, 18.8), 2.25, 2.0, 1.3, "y", CARBON, 8)
    m.cylinder((0, 21.58, 18.8), 1.3, 1.24, 0.55, "y", BULB, 8)
    tube(m, (-3.8, -1, 6.5), (-5.9, -8.4, 8.5), 1.05, METAL)
    tube(m, (-5.9, -8.4, 8.5), (-6.4, -19, 13.8), 1.7, METAL, end_radius=2.55, sides=6)
    tube(m, (-6.4, -19, 13.8), (-6.45, -19.45, 14.0), 1.45, CARBON, sides=6)
    m.box(-1.9, -23.12, 22.1, 3.8, 0.5, 0.85, TAIL)
    return m


if __name__ == "__main__":
    finish(
        HERE,
        "KawasakiNinjaH2Carbon",
        kawasaki,
        axles=AXLES,
        radius=7.3,
        seat=(0, -8, 19),
        grip=GRIP,
        lean=20,
        lamp=(0, 22, 18.8),
        width=6.8,
        limits=(-24.5, 24.5),
        speed=399,
        accel=628,
        braking=716,
        turn=153,
        inks={"#3e414b": MIRROR, "#4b613a": LIME, "#37363f": CARBON},
    )
