#!/bin/sh
# Rebuild with: sh edit_uzi_audio.sh /path/to/Uzi-single.mp3 /path/to/UZI-Reloading.mp3
# Inputs are the Freesound HQ previews. Cue times are in seconds.
set -eu
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 SHOT_SOURCE RELOAD_SOURCE" >&2
    exit 2
fi
out_dir=$(dirname "$0")

# Keep one attack and taper its room tail before the following attack peaks.
ffmpeg -hide_banner -loglevel error -y -i "$1" \
    -af "pan=mono|c0=0.5*c0+0.5*c1,atrim=start=0.0185:end=0.175,asetpts=PTS-STARTPTS,highpass=f=42,afade=t=in:d=0.001,afade=t=out:st=0.087:d=0.0695,volume=-4dB" \
    -map_metadata -1 -metadata artist=ermfilm \
    -metadata comment="Edited from Uzi-single_96kHz-24bit.wav, https://freesound.org/s/162435/ — CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Trimmed, downmixed, filtered and faded." \
    -ar 48000 -c:a pcm_s16le "$out_dir/uzi_shot.wav"

# Preserve the pitch of the separate movements. The main click lands at 0.56 s,
# halfway through the 1.12 s reload. Leave the softer return movement at 0.93 s.
ffmpeg -hide_banner -loglevel error -y -i "$2" -filter_complex "
    [0:a]pan=mono|c0=0.5*c0+0.5*c1,aresample=48000,highpass=f=60,asplit=4[a][b][c][d];
    [a]atrim=start=0:end=0.265,asetpts=PTS-STARTPTS,afade=t=out:st=0.25:d=0.015,adelay=30[a1];
    [b]atrim=start=0.775:end=0.955,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=0.163:d=0.017,adelay=295[b1];
    [c]atrim=start=1.735:end=1.958,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=0.205:d=0.018,adelay=490[c1];
    [d]atrim=start=1.995:end=2.360,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=0.345:d=0.020,volume=-5dB,adelay=750[d1];
    [a1][b1][c1][d1]amix=inputs=4:normalize=0,volume=-7dB,apad=whole_dur=1.12[reload]
" -map "[reload]" -map_metadata -1 -metadata artist=KeshaFilm \
    -metadata comment="Edited from UZI Reloading, https://freesound.org/s/628693/, CC0. Retimed and mixed." \
    -ar 48000 -c:a pcm_s16le "$out_dir/uzi_reload.wav"
