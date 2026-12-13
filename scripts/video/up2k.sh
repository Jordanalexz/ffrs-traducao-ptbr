#!/bin/bash
# upscale opening to 2560x1440 in 300-frame chunks (keyframe aligned), encode each chunk to VP9 IVF
set -e
SRC=op/enc/check.ivf; E=tools/esrgan/realesrgan-ncnn-vulkan.exe; W=up/work; mkdir -p $W/seg
TOTAL=4260; CH=300
enc() { # $1=start
  local s=$1 d=$W/c$1
  local A="-framerate 30 -i $d/out/%05d.png -vf scale=2560:1440:flags=lanczos -c:v libvpx-vp9 -pix_fmt yuv420p -colorspace smpte170m -color_primaries smpte170m -color_trc smpte170m -color_range tv -b:v 4500k -maxrate 9000k -bufsize 9000k -g 60 -keyint_min 60 -row-mt 1 -tile-columns 2 -deadline good -cpu-used 2 -auto-alt-ref 1 -lag-in-frames 25"
  ffmpeg -hide_banner -v error -y $A -pass 1 -passlogfile $d/p -f null - && ffmpeg -hide_banner -v error -y $A -pass 2 -passlogfile $d/p $W/seg/s$(printf %05d $s).ivf && rm -rf $d && echo "encoded $s"
}
for ((s=0; s<TOTAL; s+=CH)); do
  [ -f $W/seg/s$(printf %05d $s).ivf ] && continue
  d=$W/c$s; rm -rf $d; mkdir -p $d/in $d/out
  e=$((s+CH-1))
  ffmpeg -hide_banner -v error -y -i $SRC -vf "select='between(n\,$s\,$e)'" -fps_mode passthrough -start_number 0 $d/in/%05d.png
  $E -i $d/in -o $d/out -n realesr-animevideov3 -s 2 -f png >/dev/null 2>&1
  rm -rf $d/in
  echo "upscaled $s ($(ls $d/out | wc -l) frames)"
  enc $s &
done
wait
echo ALLDONE
