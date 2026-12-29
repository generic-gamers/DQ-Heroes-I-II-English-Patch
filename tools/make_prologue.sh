#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Builds the English dqh2/movie/PROLOGUE.mp4: the picture of the PS4 English PROLOGUE_EN.mp4 re-encoded to the
# Switch movie format (1280x720, H.264 Main@3.2, ~9.3 Mbit/s, 750 frames) with the Switch file's own stereo audio.
#   sh make_prologue.sh <PS4 movie/PROLOGUE_EN.mp4> <Switch RomFS dqh2/movie/PROLOGUE.mp4> <output PROLOGUE.mp4>
set -e
P="$1"; S="$2"; O="$3"
X="-c:v libx264 -preset slow -profile:v main -level:v 3.2 -pix_fmt yuv420p -b:v 9300k -maxrate 12000k -bufsize 12000k -x264-params ref=2:bframes=3:b-pyramid=none:keyint=150:min-keyint=30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
VF="scale=1280:720:flags=lanczos,setsar=1"
ffmpeg -v error -y -i "$P" -map 0:v -frames:v 750 -vf $VF $X -pass 1 -passlogfile prologue2p -an -f mp4 /dev/null
ffmpeg -v error -y -i "$P" -i "$S" -map 0:v -map 1:a -frames:v 750 -vf $VF $X -pass 2 -passlogfile prologue2p -c:a copy prologue_tmp.mp4
ffmpeg -v error -y -i prologue_tmp.mp4 -map 0:a -map 0:v -c copy -brand mp42 -movflags +faststart "$O"
rm -f prologue_tmp.mp4 prologue2p*
