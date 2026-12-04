#!/bin/sh
# Source: WALKING THROUGH GRASS.wav by trexlasso (Freesound 630006, CC0).
# Pass the approved recording or its mono audition copy as the first argument.
set -eu
source_audio=${1:?Pass the 630006 grass recording}
out=$(dirname "$0")
cut_step() {
    name=$1 start=$2 end=$3 fade_out=$4
    # Filter before trimming so the high-pass has settled before each onset.
    ffmpeg -hide_banner -loglevel error -y -i "$source_audio" -vn -ac 1 -ar 48000 \
        -af "aformat=sample_fmts=fltp:channel_layouts=mono,highpass=f=120,highpass=f=80,atrim=start=$start:end=$end,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=$fade_out:d=0.025,volume=33.5dB,alimiter=limit=0.56:attack=2:release=35:level=0:latency=1" \
        -c:a pcm_s16le "$out/$name.wav"
}
cut_step grass_01 1.150 1.440 0.265
cut_step grass_02 1.625 1.880 0.230
cut_step grass_03 2.720 3.004 0.259
cut_step grass_04 3.530 3.844 0.289
