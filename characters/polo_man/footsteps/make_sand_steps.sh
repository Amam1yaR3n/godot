#!/bin/sh
# Source: footsteps in wet coarse sand.wav by bruno.auzet (Freesound 539175, CC0).
# Pass the approved recording (full length) as the first argument.
set -eu
source_audio=${1:?Pass the 539175 sand recording}
out=$(dirname "$0")
cut_step() {
    name=$1 start=$2 end=$3 fade_out=$4 gain=$5
    # Filter before trimming so the high-pass has settled before each onset.
    ffmpeg -hide_banner -loglevel error -y -i "$source_audio" -vn -ac 1 -ar 48000 \
        -af "aformat=sample_fmts=fltp:channel_layouts=mono,highpass=f=120,highpass=f=80,atrim=start=$start:end=$end,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=$fade_out:d=0.025,volume=${gain}dB,alimiter=limit=0.56:attack=2:release=35:level=0:latency=1" \
        -c:a pcm_s16le "$out/$name.wav"
}
cut_step sand_01 11.414 11.720 0.281 8
cut_step sand_02 12.024 12.340 0.291 10
cut_step sand_03 13.240 13.595 0.330 9
