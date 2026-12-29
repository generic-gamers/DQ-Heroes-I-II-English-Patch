#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Builds an English opening movie: the PS4 English picture re-encoded to the Switch file's settings
# (1920x1080, H.264 High 4.1, 2 reference frames, same bitrate and frame count) with the Switch file's own audio.
#   sh make_opening.sh <PS4 movie> <Switch movie> <output.mp4> <video kbit/s>
#   dqh1: mv002_opening.mp4 + dqh1/movie/mv002.mp4 -> mv002.mp4 14040
#   dqh2: OPEN.mp4          + dqh2/movie/OPEN.mp4  -> OPEN.mp4  14380
set -e
P="$1"; S="$2"; O="$3"; B="$4"; N=$(basename "$O" .mp4)
X="-c:v libx264 -preset medium -profile:v high -level:v 4.1 -pix_fmt yuv420p -b:v ${B}k -maxrate $((B*3/2))k -bufsize $((B*2))k -x264-params ref=2:bframes=3:b-pyramid=none:weightb=1:keyint=250:min-keyint=25 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
NF=$(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$S")
ffmpeg -v error -y -i "$P" -map 0:v -frames:v $NF $X -pass 1 -passlogfile $N -an -f mp4 /dev/null
ffmpeg -v error -y -i "$P" -i "$S" -map 0:v -map 1:a -frames:v $NF $X -pass 2 -passlogfile $N -c:a copy ${N}_tmp.mp4
ffmpeg -v error -y -i ${N}_tmp.mp4 -map 0:a -map 0:v -c copy -brand mp42 -movflags +faststart "$O"
rm -f ${N}_tmp.mp4 ${N}*.log*
