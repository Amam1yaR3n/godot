#!/bin/sh
# Rebuild with: sh characters/items/edit_ak47_audio.sh
set -eu
out=$(dirname "$0")
src="$out/art/ak47_sfx_candidates"

# Keep the initial attack intact. The tail can overlap one subsequent shot.
ffmpeg -hide_banner -loglevel error -y -i "$src/fs_163457_AK47-Shot.mp3" \
    -af "aformat=sample_fmts=fltp,volume=-5dB,atrim=end=0.275,afade=t=out:st=0.205:d=0.070" \
    -map_metadata -1 -metadata artist=LeMudCrab -metadata comment="AK47 Shot, CC0, https://freesound.org/s/163457/" \
    -ar 48000 -c:a pcm_s16le "$out/ak47_shot.wav"

# Align the two clicks with the hand animation at 0.125 and 0.98 seconds.
# Extend only the quiet gap between them, keeping the recorded pitch.
ffmpeg -hide_banner -loglevel error -y -i "$src/fs_674742_AK-47-Assault-Rifle-being-unloaded-and-r.mp3" \
    -filter_complex "
    [0:a]aformat=sample_fmts=fltp,volume=-5dB,asplit[a][b];
    [a]atrim=start=0.173:end=0.720,asetpts=PTS-STARTPTS,afade=t=in:d=0.006,apad=pad_dur=0.034[first];
    [b]atrim=start=0.720,asetpts=PTS-STARTPTS[second];
    [first][second]concat=n=2:v=0:a=1,atrim=end=1.4,afade=t=out:st=1.35:d=0.05[reload]" \
    -map "[reload]" -map_metadata -1 -metadata comment="CC0, https://freesound.org/s/674742/" \
    -ar 48000 -c:a pcm_s16le "$out/ak47_reload.wav"
