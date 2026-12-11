"""Superleggera V4: paired biplane aero blades, white shoulder flashes and a raised monoposto."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collector_motorcycle_art import (
    CARBON,
    GOLD,
    LEATHER,
    METAL,
    finish,
    running_gear,
    shell,
    side_face,
    tube,
)
from vehicle_art import BULB, TAIL

RED = ("#983c3c", "#cd4944", "#ef7060")
WHITE = "#efdfcf"
AXLES = (-16.7, 16.5)
GRIP = (7, 8.1, 23.8)


def ducati(phase):
    m = running_gear(phase, AXLES, 7.1, GRIP, 11.7)
    shell(
        m,
        [(-19, 2.5, 16, 20), (-13, 4.4, 13, 19), (-4, 3.9, 10, 18), (10, 4, 7, 19)],
        CARBON,
        "#383339",
    )
    shell(
        m,
        [(-23, 1.4, 20.8, 22.4), (-20, 3.15, 19.6, 23.1), (-12, 4, 16, 19.5)],
        RED,
        "#703639",
    )
    shell(
        m,
        [(-15, 3.35, 17.6, 20.1), (-9, 4.0, 15.9, 18.8), (-3.2, 3.8, 16.8, 19.4)],
        LEATHER,
        "#42383b",
    )
    shell(
        m,
        [
            (-4.6, 3.7, 15.6, 20.1),
            (-1.2, 5.6, 15.2, 23.6),
            (4.8, 6.1, 15.8, 25.3),
            (8.5, 4.4, 17, 22.8),
        ],
        RED,
        "#883a38",
    )
    m.cylinder((0, 4.3, 25.25), 1.3, 1.3, 0.25, "z", METAL, 12)
    shell(
        m,
        [
            (8.6, 5.0, 17.1, 25.1),
            (13, 6.1, 15.5, 24.6),
            (18.9, 5.65, 16.4, 22.8),
            (21.5, 1, 18.4, 20.0),
        ],
        RED,
        "#793a37",
    )
    shell(
        m,
        [
            (10, 4.0, 24.5, 29.1),
            (13, 4.5, 22.9, 27.2),
            (17, 3.5, 21.6, 24.5),
            (19.8, 0.8, 20.7, 21.6),
        ],
        ("#414047", "#66545b", "#93828a"),
        "#47424b",
    )
    shell(
        m,
        [(11, 2.2, 12.7, 14.5), (16.5, 2.9, 13.8, 15.6), (21, 2.0, 11.5, 13.7)],
        CARBON,
        "#3a393c",
    )
    for s in (-1, 1):
        m.part("#823d3b")
        side_face(
            m,
            s,
            [
                (4, -6, 6.2),
                (5.9, -1.5, 14),
                (6.4, 5.5, 19.1),
                (6.0, 16, 21),
                (5.2, 13.8, 13.2),
                (3.7, 8, 5.6),
            ],
            RED,
        )
        m.detail()
        side_face(
            m,
            s,
            [(6.5, 4.5, 18), (6.25, 13.5, 20.1), (6.3, 11, 18.1), (6.5, 5.4, 16.9)],
            WHITE,
        )
        side_face(
            m,
            s,
            [(5.45, -1.4, 21.5), (5.7, 3.3, 23.3), (5.6, 2.1, 21.9), (5.4, -0.7, 20.6)],
            WHITE,
        )
        side_face(
            m, s, [(6.35, 6.5, 16.8), (6.4, 10.5, 17.6), (6.2, 8.1, 14.9)], CARBON[0]
        )
        side_face(
            m,
            s,
            [(1.5, 21.24, 20.1), (5, 19.4, 21.5), (4.9, 19.65, 20.7), (2, 21.1, 19.5)],
            BULB,
        )
        for z in (15.8, 19):
            m.part("#3d3840")
            wing = [
                (s * 4.9, 12.4, z),
                (s * 10.35, 12.8, z + 0.25),
                (s * 10.6, 17.3, z + 0.8),
                (s * 5, 16.1, z + 0.6),
            ]
            m.solid(wing, [(x, y, h + 0.68) for x, y, h in wing], CARBON)
        tube(m, (s * 10.45, 16.8, 16.5), (s * 10.4, 16.6, 19.7), 0.4, CARBON)
        tube(m, (s * 4.5, 13, 24), (s * 7.8, 11, 27.7), 0.42, METAL)
        m.box(s * 7.8 - 1, 10, 27.3, 2.4, 2.0, 1.2, CARBON)
    m.part()
    tube(m, (4, -3, 6.1), (4.4, -11.5, 8.9), 1.6, METAL)
    m.box(-1.25, -23.1, 21.25, 2.5, 0.5, 0.8, TAIL)
    return m


if __name__ == "__main__":
    finish(
        HERE,
        "DucatiSuperleggeraV4",
        ducati,
        axles=AXLES,
        radius=7.1,
        seat=(0, -8, 19),
        grip=GRIP,
        lean=22,
        lamp=(3.4, 20.1, 20.8),
        width=6.5,
        limits=(-24, 24),
        speed=386,
        accel=605,
        braking=745,
        turn=168,
        inks={"#773635": RED, "#37343b": CARBON, "#775b3b": GOLD},
    )
