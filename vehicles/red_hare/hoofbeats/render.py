"""Extract single strikes from Mixkit #77, Horse fast gallop in the dirt.

Run with the downloaded source WAV as the only argument (requires FFmpeg).
Source: https://mixkit.co/free-sound-effects/horse/
"""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
source = sys.argv[1]
# Each run of three ends before the next recorded hoof hits. Leave the first
# millisecond of the attack intact so the strike coincides with its animation.
for surface, starts, shelf in [
    ("earth", (1.866, 5.468, 9.588), -3.0),
    ("paving", (0.320, 4.439, 2.381), -1.5),
]:
    for index, start in enumerate(starts):
        name = surface if index == 0 else f"{surface}_{index + 1}"
        subprocess.run([
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", str(start), "-i", source, "-t", "0.077",
            "-af", f"aformat=channel_layouts=mono,highpass=f=65,treble=f=2700:g={shelf},"
                   "afade=t=in:d=0.001,afade=t=out:st=0.060:d=0.017",
            "-ar", "24000", "-c:a", "pcm_s16le", "-map_metadata", "-1",
            "-metadata", "comment=Mixkit #77 - Horse fast gallop in the dirt",
            str(root / f"{name}.wav"),
        ], check=True)
