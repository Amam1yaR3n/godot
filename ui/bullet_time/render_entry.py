"""Render DarkoZL's CC0 slowdown.wav from its HQ preview (https://freesound.org/s/101118/)."""
from pathlib import Path
import subprocess
import wave

HERE = Path(__file__).resolve().parent


def render():
    # Retain the pitch fall. A parallel saturated band translates it to small speakers.
    filters = (
        "pan=mono|c0=0.5*c0+0.5*c1,aresample=48000,atrim=end=1.70,"
        "highpass=f=36,asplit=2[body][exciter];"
        "[exciter]aeval='tanh(7*val(0)+0.40)-tanh(0.40)',"
        "highpass=f=215:p=2,lowpass=f=1250,volume=0.80[harmonics];"
        "[body][harmonics]amix=inputs=2:weights='0.78 1':normalize=0,"
        "afade=t=in:d=0.004,afade=t=out:st=1.16:d=0.54,volume=-7dB"
    )
    pcm = subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", HERE / "source/slowdown-preview.mp3",
        "-filter_complex", filters, "-f", "s24le", "pipe:1",
    ], check=True, stdout=subprocess.PIPE).stdout
    # Godot imports standard PCM headers for 24-bit samples.
    with wave.open(str(HERE / "enter.wav"), "wb") as output:
        output.setparams((1, 3, 48_000, 0, "NONE", "not compressed"))
        output.writeframes(pcm)


if __name__ == "__main__":
    render()
