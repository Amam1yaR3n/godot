"""Serie Oro: an inset round headlight, stitched saddle, star wheels and four underseat outlets."""

from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collector_motorcycle_art import (
    CARBON,
    GOLD,
    METAL,
    finish,
    running_gear,
    shell,
    side_face,
    tube,
)
from vehicle_art import BULB, TAIL

AGO_RED = ("#823839", "#b64445", "#e06a61")
SILVER = ("#8c8884", "#bfbbb2", "#e3ded0")
SADDLE = ("#69483d", "#916252", "#b37d62")
AXLES = (-16.2, 16)
GRIP = (7.7, 7.5, 24.1)


def star_wheel(m, axle, width, phase):
    for s in (-1, 1):
        x = s * (width / 2 + 0.82)

        def point(r, t):
            return (x, axle + r * cos(t), 7.2 + r * sin(t))

        for i in range(20):
            t = i * tau / 20
            u = t + tau / 20
            m.face(
                [point(4.6, t), point(4.6, u), point(5.25, u), point(5.25, t)], GOLD[1]
            )
        for i in range(5):
            t = phase + i * tau / 5
            m.face(
                [
                    point(0.65, t - 0.5),
                    point(4.8, t - 0.24),
                    point(4.7, t + 0.05),
                    point(1.5, t + 0.42),
                ],
                GOLD[2],
            )


def agusta(phase):
    m = running_gear(phase, AXLES, 7.2, GRIP, 11.8)
    for axle, width in zip(AXLES, (5.4, 3.9)):
        star_wheel(m, axle, width, phase)
    shell(
        m,
        [(-11, 2.9, 9, 15), (-4, 4.7, 6.4, 17.5), (5, 5, 5.7, 18.2), (12, 3.8, 9, 19)],
        CARBON,
        "#3e3b3f",
    )
    shell(
        m,
        [
            (-22.1, 2.8, 20.6, 22.2),
            (-20.2, 4.1, 19, 23.4),
            (-13, 4.15, 15.7, 20.1),
            (-3.3, 3.2, 14.6, 17.8),
        ],
        AGO_RED,
        "#763838",
    )
    shell(
        m,
        [(-21, 2.3, 22.2, 23.4), (-18.7, 3.2, 22, 24.2), (-16, 2.7, 20.4, 22.9)],
        SILVER,
        "#877d74",
    )
    shell(
        m,
        [
            (-16.5, 3, 18.3, 22.1),
            (-13.7, 3.9, 16.9, 20.3),
            (-9.8, 4, 15.9, 18.7),
            (-4.5, 3.7, 16.3, 19.1),
        ],
        SADDLE,
        "#674a41",
    )
    for y, z in [(-8, 18.75), (-10.5, 18.8), (-13, 19.65)]:
        tube(m, (-2.6, y, z - 0.3), (2.6, y, z - 0.3), 0.22, SADDLE[0])
    shell(
        m,
        [
            (-4.9, 3.4, 16.3, 19.9),
            (-2.2, 5, 16.4, 23.5),
            (3.6, 5.75, 17, 25),
            (7.6, 4.5, 18.2, 24.1),
            (9, 3.2, 18.2, 22.8),
        ],
        SILVER,
        "#847d79",
    )
    m.cylinder((0, 3, 25), 1.35, 1.35, 0.24, "z", METAL)
    shell(
        m,
        [
            (8.4, 3.7, 17.3, 24.7),
            (11.1, 5.35, 16.6, 26.6),
            (15.5, 6.35, 16, 24.6),
            (18.7, 5.1, 15.9, 23.3),
            (20.1, 3.6, 16.1, 22.3),
        ],
        AGO_RED,
        "#713738",
    )
    shell(
        m,
        [
            (9.2, 3.4, 24.5, 28),
            (11, 4.2, 24.8, 29.5),
            (14, 4.35, 23.5, 28.8),
            (16.2, 3.6, 22.6, 26.8),
            (18, 2.35, 21.8, 24.3),
        ],
        ("#664e49", "#947366", "#ba9781"),
        "#675249",
    )
    shell(
        m,
        [
            (11, 2, 12.4, 14.4),
            (15.5, 2.85, 13.8, 15.9),
            (19.5, 2.4, 13, 15.3),
            (22.5, 1.7, 11, 13.1),
        ],
        AGO_RED,
        "#74393a",
    )
    m.cylinder((0, 19.8, 19.7), 2.9, 2.87, 1.4, "y", METAL, 20)
    m.cylinder((0, 21.2, 19.7), 2.3, 2.15, 0.65, "y", BULB, 20)
    for s in (-1, 1):
        m.part("#863c3b")
        side_face(
            m,
            s,
            [
                (4.8, -4.2, 16.8),
                (6.05, 3.5, 19),
                (5.5, 11, 23.2),
                (6.35, 15.5, 23),
                (5.8, 15.5, 18.1),
                (5.2, 5.8, 14.6),
            ],
            AGO_RED,
        )
        m.part("#837e7a")
        side_face(
            m,
            s,
            [
                (5.2, -4, 7.0),
                (5.4, 4, 9.2),
                (5.8, 7.7, 15.7),
                (6.32, 13.7, 17.8),
                (5.5, 12.7, 11.2),
                (4.8, 8.5, 5.5),
                (3.6, -5, 5.7),
            ],
            SILVER,
        )
        m.part()
        # Two pairs open rearward beneath the saddle lip, stepped in height and length.
        for x, z, tip in [(2.35, 18.2, -22.6), (4.72, 17.0, -21.35)]:
            tube(
                m,
                (s * x, -11.7, z - 2.7),
                (s * x, tip, z + 1.45),
                1.2,
                METAL,
                end_radius=1.45,
                sides=12,
            )
            tube(
                m,
                (s * x, tip, z + 1.45),
                (s * x, tip - 0.35, z + 1.55),
                0.87,
                CARBON[0],
                sides=10,
            )
        tube(m, (s * 4.6, 11, 23.9), (s * 8.1, 9.8, 27.5), 0.43, METAL)
        m.cylinder((s * 8.1, 9.4, 27.4), 1.45, 1.45, 0.8, "y", CARBON, 12)
    m.box(-1.4, -22.3, 21.1, 2.8, 0.4, 1.0, TAIL)
    return m


if __name__ == "__main__":
    finish(
        HERE,
        "MVAgustaSuperveloce1000",
        agusta,
        axles=AXLES,
        radius=7.2,
        seat=(0, -8.3, 18.8),
        grip=GRIP,
        lean=17,
        lamp=(0, 21.7, 19.7),
        width=6.2,
        limits=(-23.5, 23.5),
        speed=373,
        accel=575,
        braking=720,
        turn=161,
        inks={"#763637": AGO_RED, "#807a75": SILVER, "#805f3f": GOLD},
    )
