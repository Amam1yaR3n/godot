"""Render mono game cues from the retained CC0 Freesound previews with FFmpeg."""
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "art" / "audio_candidates"


def render(source, output, filters):
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(SOURCES / source),
        "-af", ",".join(["aformat=sample_fmts=fltp", "pan=mono|c0=0.5*c0+0.5*c1", *filters]),
        "-map_metadata", "-1", "-ar", "48000", "-c:a", "pcm_s16le", str(HERE / output),
    ], check=True)


if __name__ == "__main__":
    # qubodup / sidohzen, CC0: https://freesound.org/s/171971/
    render("fs_171971_Explosion-short-sidohzen-165808.mp3", "grenade_blast.wav", [
        "highpass=f=55", "equalizer=f=3200:t=o:w=1.2:g=-2.8", "lowpass=f=7600",
        "volume=-4.8dB", "afade=t=out:st=0.74:d=0.38", "atrim=duration=1.12",
    ])
    # animationIsaac, CC0: https://freesound.org/s/207322/
    render("fs_207322_Short-Explosion-wav.mp3", "sticky_blast.wav", [
        "highpass=f=50", "equalizer=f=140:t=o:w=1.2:g=-2", "lowpass=f=6600",
        "volume=-5.8dB", "alimiter=limit=0.45:level=0:attack=2:release=45:latency=1",
        "afade=t=out:st=0.58:d=0.40", "atrim=duration=0.98",
    ])
