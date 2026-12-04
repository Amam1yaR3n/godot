"""Render the short electronic chirp played on the sticky indicator's rising edge."""
import math
from pathlib import Path
import wave


def render():
    rate = 48000
    duration = 0.095
    samples = bytearray()
    for n in range(round(duration * rate)):
        t = n / rate
        attack = min(1.0, t / 0.004)
        release = min(1.0, (duration - t) / 0.025)
        phase = math.tau * (1660 * t - 320 * t * t)
        tone = math.sin(phase) + 0.13 * math.sin(2 * phase)
        sample = 0.43 * tone * attack * release * math.exp(-5 * t)
        samples.extend(round(sample * 8388607).to_bytes(3, "little", signed=True))

    with wave.open(str(Path(__file__).with_name("sticky_beep.wav")), "wb") as wav:
        wav.setparams((1, 3, rate, 0, "NONE", "not compressed"))
        wav.writeframes(samples)


if __name__ == "__main__":
    render()
