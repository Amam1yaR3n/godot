"""Big Boxer tourer with hard panniers, top case, pinstripes and an open clear windshield."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collector_motorcycle_art import (
    CARBON,
    LEATHER,
    METAL,
    finish,
    running_gear,
    shell,
    tube,
)
from vehicle_art import BULB, TAIL

BLUE = ("#35435b", "#4c6080", "#7387a1")
CREAM = "#e4d5b0"
SHIELD = ("#697c88", "#a0b6bb", "#dae8df")
AXLES = (-19.2, 21.0)
GRIP = (9.2, 5.6, 23.8)


def bmw(phase):
    m = running_gear(phase, AXLES, 7.7, GRIP, 12, METAL)
    shell(
        m,
        [
            (-20, 2.7, 9.4, 16),
            (-7, 4, 7, 16.4),
            (1, 4.2, 6.4, 16.7),
            (10, 3.3, 8, 17.1),
        ],
        CARBON,
        "#393d43",
    )
    # Opposed cylinder heads stand outside the frame. Recessed fins stop at the end covers.
    for s in (-1, 1):
        tube(m, (s * 2, 2.1, 11.4), (s * 6.8, 2.2, 11.5), 2.8, METAL, sides=12)
        for offset in (4.2, 5.1, 6.0):
            tube(
                m,
                (s * offset, 2.2, 11.5),
                (s * (offset + 0.43), 2.2, 11.5),
                3.05,
                CARBON,
                sides=12,
            )
        tube(
            m,
            (s * 6.7, 2.2, 11.5),
            (s * 8.7, 2.2, 11.5),
            3.05,
            METAL,
            end_radius=2.65,
            sides=12,
        )
        tube(m, (s * 7.5, 4.2, 11.2), (s * 7.7, 5.5, 8.0), 0.88, METAL)
        tube(m, (s * 7.7, 5.5, 8.0), (s * 6.8, 1.2, 6.6), 0.95, METAL)
        tube(
            m,
            (s * 6.8, 1.2, 6.6),
            (s * 7.4, -26.6, 6.1),
            1.12,
            METAL,
            end_radius=1.6,
            sides=12,
        )
        m.cylinder((s * 7.4, -27.1, 6.1), 0.97, 0.97, 0.55, "y", CARBON)
        m.box(s * 6.4 - 1.65, -3.5, 6.8, 3.3, 6.5, 0.8, CARBON)
    shell(
        m,
        [
            (-4.6, 2.8, 14.5, 18.3),
            (-1, 5.2, 14.3, 21.2),
            (4.2, 5.95, 15.3, 22.7),
            (8.9, 4.5, 16, 22.4),
            (11, 2.7, 16.7, 20.1),
        ],
        BLUE,
        "#354052",
    )
    m.cylinder((0, 5.6, 22.7), 1.2, 1.2, 0.4, "z", METAL)
    shell(
        m,
        [
            (-17, 4.5, 15.8, 21),
            (-14.2, 5.4, 15, 20.3),
            (-10, 5.0, 13.8, 16.4),
            (-6, 4.7, 13.2, 16.1),
            (-3.3, 3.9, 14.5, 17.4),
        ],
        LEATHER,
        "#3d393e",
    )
    for s in (-1, 1):
        tube(m, (s * 4.8, -15, 13), (s * 5.1, -21.5, 23.4), 0.62, METAL)
        # Pinstripe follows the painted lid seam on the outside and back of each pannier.
        shell(
            m,
            [
                (-26, 2.2, 9.4, 15.9),
                (-24, 3.1, 8.4, 17.0),
                (-14, 3.25, 9.1, 18.6),
                (-11.8, 2, 10.8, 17.7),
            ],
            BLUE,
            "#364254",
            x_center=s * 7.2,
        )
        m.detail()
        tube(m, (s * 9.75, -24.5, 14.8), (s * 10.3, -14.0, 16.2), 0.33, CREAM)
        tube(m, (s * 9.75, -24.5, 14.8), (s * 8.7, -26.1, 14.5), 0.33, CREAM)
        m.box(s * 10.3 - 0.32, -18.5, 14.6, 0.64, 1.35, 2, METAL)
        m.part()
    shell(
        m,
        [
            (-28, 5.8, 20.8, 27.4),
            (-26, 7.2, 19.8, 29),
            (-19.5, 7.6, 20.1, 29.5),
            (-17.2, 6.8, 20.3, 28.8),
        ],
        BLUE,
        "#384457",
    )
    m.box(-5.5, -28.1, 25.3, 11, 0.4, 0.62, CREAM)
    m.box(-1.7, -28.3, 23.6, 3.4, 0.4, 0.75, TAIL)
    shell(
        m,
        [(-19, 5.5, 23, 29.4), (-18, 5.9, 22.5, 30), (-16.5, 5.1, 22.5, 28.8)],
        LEATHER,
        "#3f3a40",
    )
    # The three headlight cups mount on the same broad handlebar fairing.
    shell(
        m,
        [
            (10, 7.5, 21, 27.4),
            (12.5, 9.3, 19.9, 28.0),
            (15.4, 9.1, 18.6, 27.2),
            (17.1, 6.4, 18.5, 25.3),
            (18.5, 3.6, 18.4, 24.7),
        ],
        BLUE,
        "#354158",
    )
    for x, r, y in [(0, 2.85, 18.5), (-5.6, 1.52, 17.2), (5.6, 1.52, 17.2)]:
        m.cylinder((x, y, 21.4), r, r, 0.85, "y", METAL, 18)
        m.cylinder((x, y + 0.86, 21.4), r * 0.74, r * 0.72, 0.57, "y", BULB, 16)
    for s in (-1, 1):
        tube(m, (s * 3.1, 17.5, 24.8), (s * 8.3, 14.7, 26.3), 0.36, CREAM)
        tube(m, (s * 3, 11.7, 25.4), (s * 9.8, 8.4, 28.6), 0.45, METAL)
        m.box(s * 10 - 1.35, 7.4, 28.3, 2.7, 1.5, 1.65, METAL)
        tube(m, (s * 5.2, 14.6, 27.1), (s * 5.95, 11.3, 35.5), 0.44, SHIELD)
        tube(m, (s * 5.95, 11.3, 35.5), (s * 4.4, 10.8, 37), 0.45, SHIELD)
        m.face(
            [
                (s * 5.2, 14.6, 27),
                (s * 5.95, 11.3, 35.5),
                (s * 4.85, 11.7, 34.4),
                (s * 4.2, 14.6, 27),
            ],
            SHIELD,
        )
        m.cylinder((s * 2.3, 11.5, 27.0), 1.1, 1.1, 0.45, "z", METAL, 12)
    tube(m, (-4.4, 10.8, 37), (4.4, 10.8, 37), 0.43, SHIELD)
    m.face(
        [(-5.2, 14.6, 26.8), (5.2, 14.6, 26.8), (5.4, 13.9, 28.8), (-5.4, 13.9, 28.8)],
        SHIELD[1],
    )
    shell(
        m,
        [
            (14.2, 2.1, 11.7, 13.8),
            (18.5, 3, 14.4, 16.3),
            (22.8, 3.0, 14.1, 16),
            (27.5, 1.75, 11.2, 13.3),
        ],
        BLUE,
        "#36435b",
    )
    for s in (-1, 1):
        tube(m, (s * 1.6, 24.1, 15.3), (s * 1, 27.4, 13.2), 0.26, CREAM)
    return m


if __name__ == "__main__":
    finish(
        HERE,
        "BMWR18Transcontinental",
        bmw,
        axles=AXLES,
        radius=7.7,
        seat=(0, -7.7, 16.3),
        grip=GRIP,
        lean=2,
        lamp=(0, 19.6, 21.4),
        width=9.5,
        limits=(-28.5, 29),
        speed=278,
        accel=414,
        braking=601,
        turn=113,
        inks={"#303b50": BLUE, "#4f5a64": SHIELD, "#484a4a": METAL},
    )
