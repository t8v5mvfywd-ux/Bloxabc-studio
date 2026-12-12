#!/bin/bash
# Ep 6 base timeline: normalize the four AI clips to 1080x1920/30fps and cut them
# into 4s + 5s + 5s + 5s = 19s with short audio fades at each cut.
# Inputs clip1_hook.mp4 clip2_dog.mp4 clip3_egg.mp4 clip4_frog.mp4 must sit next
# to this script; output n1..n4.mp4, base.mp4 (silent picture + ambience track).
set -euo pipefail
cd "$(dirname "$0")"
W="."
norm () {
  ffmpeg -y -hide_banner -loglevel error -i "${1}" \
    -vf "scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p" \
    -af "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo" \
    -c:v libx264 -crf 16 -preset medium -c:a aac -b:a 192k -ar 48000 "${2}"
}
norm $W/clip1_hook.mp4 "$W/n1.mp4"
norm $W/clip2_dog.mp4 "$W/n2.mp4"
norm $W/clip3_egg.mp4 "$W/n3.mp4"
norm $W/clip4_frog.mp4 "$W/n4.mp4"
ffmpeg -y -hide_banner -loglevel error \
 -i "$W/n1.mp4" -i "$W/n2.mp4" -i "$W/n3.mp4" -i "$W/n4.mp4" \
 -filter_complex "\
 [0:v]trim=0:4,setpts=PTS-STARTPTS[v0];\
 [1:v]trim=0:5,setpts=PTS-STARTPTS[v1];\
 [2:v]trim=0:5,setpts=PTS-STARTPTS[v2];\
 [3:v]trim=0:5,setpts=PTS-STARTPTS[v3];\
 [v0][v1][v2][v3]concat=n=4:v=1:a=0[vout];\
 [0:a]atrim=0:4,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=3.95:d=0.05[a0];\
 [1:a]atrim=0:5,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=4.95:d=0.05[a1];\
 [2:a]atrim=0:5,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=4.95:d=0.05[a2];\
 [3:a]atrim=0:5,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=4.95:d=0.05[a3];\
 [a0][a1][a2][a3]concat=n=4:v=0:a=1[aout]" \
 -map "[vout]" -map "[aout]" -c:v libx264 -crf 16 -preset medium \
 -c:a aac -b:a 192k -ar 48000 "$W/base.mp4"
ffprobe -v error -show_entries format=duration -show_entries stream=width,height,r_frame_rate,codec_type -of default=nw=1 "$W/base.mp4"
