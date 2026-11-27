"""Rebuild the 48 kHz shotgun cues: python3 characters/items/render_shotgun_audio.py.

Requires ffmpeg on PATH. The original CC0 previews live in
art/shotgun_sfx_candidates. Scene player gains set their final balance.
"""
from pathlib import Path
import subprocess
import wave

OUT = Path(__file__).resolve().parent
SOURCES = OUT / "art" / "shotgun_sfx_candidates"


def render(source, target, graph, channels=1):
    pcm = subprocess.check_output([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(SOURCES / source), "-filter_complex", graph, "-map", "[cue]",
        "-ar", "48000", "-ac", str(channels), "-f", "s24le", "pipe:1",
    ])
    # Godot imports classic PCM WAV headers, including packed 24-bit samples.
    with wave.open(str(OUT / target), "wb") as wav:
        wav.setparams((channels, 3, 48000, 0, "NONE", "not compressed"))
        wav.writeframes(pcm)


# AnthonyChan0, Mossberg 500A - 1 shot and echo (freesound.org/s/159706).
# Keep the stereo field. Ease the echo down ahead of the rear stop.
render("fire_AnthonyChan0_159706.mp3", "shotgun_shot.wav", (
    "[0:a]atrim=start=0.217:end=1.117,asetpts=PTS-STARTPTS,"
    "highpass=f=32,volume=-4.5dB,"
    "volume='1-0.55*clip((t-0.12)/0.17,0,1)':eval=frame,"
    "afade=t=in:d=0.001,afade=t=out:st=0.61:d=0.29[cue]"
), channels=2)

# awrmacd, Pump Action Shotgun (freesound.org/s/387190).
# Move the two halves of the first take independently, preserving their pitch.
# Their main transients sit at source 0.164 / 0.499 and game 0.330 / 0.570.
render("pump_awrmacd_387190.mp3", "shotgun_cycle.wav", (
    "[0:a]aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,highpass=f=75,asplit[back][front];"
    "[back]atrim=start=0:end=0.242,asetpts=PTS-STARTPTS,"
    "afade=t=in:d=0.002,afade=t=out:st=0.215:d=0.027,adelay=166:all=1[a];"
    "[front]atrim=start=0.367:end=0.565,asetpts=PTS-STARTPTS,"
    "afade=t=in:d=0.004,afade=t=out:st=0.181:d=0.017,volume=4.5dB,adelay=438:all=1[b];"
    "[a][b]amix=inputs=2:normalize=0,apad=whole_dur=0.64[cue]"
))

# morganpurkis, Inserting Shell (freesound.org/s/379976).
# The recording's crest at 0.070 lands halfway through the 0.540 s gesture.
render("insert_morganpurkis_379976.mp3", "shotgun_shell.wav", (
    "[0:a]aresample=48000,atrim=start=0.004:end=0.226,asetpts=PTS-STARTPTS,"
    "highpass=f=85,afade=t=in:d=0.002,afade=t=out:st=0.193:d=0.029,"
    "adelay=204:all=1[cue]"
))
