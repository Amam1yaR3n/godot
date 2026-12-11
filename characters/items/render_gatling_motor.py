"""Seamless synthetic rotor loop. Playback pitch follows the gameplay warm-up."""
from pathlib import Path

import numpy as np
import soundfile as sf

rate = 48000
t = np.arange(rate // 2) / rate
phase = 2 * np.pi * t
whirr = np.sin(phase * 104 + 0.65 * np.sin(phase * 26))
whirr += 0.38 * np.sin(phase * 312) + 0.16 * np.sin(phase * 520)
teeth = (0.5 + 0.5 * np.cos(phase * 26)) ** 9
rattle = teeth * (0.28 * np.sin(phase * 950) + 0.18 * np.sin(phase * 1334))
sf.write(Path(__file__).with_name("gatling_motor.wav"), 0.45 * (whirr + rattle),
         rate, subtype="PCM_24")
