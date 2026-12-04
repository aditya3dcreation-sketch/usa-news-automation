#!/usr/bin/env bash
# Join rendered frames + soundtrack into a YouTube-ready MP4 with a title card.
# Usage: ./compose.sh <out_dir> "Title text" [output.mp4]
set -euo pipefail
OUT="$1"; TITLE="$2"; MP4="${3:-$OUT/walkthrough.mp4}"
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
SUB="3D Walkthrough  |  Ambient Sounds  |  No Talking"
ffmpeg -y -loglevel error -framerate 24 -i "$OUT/frames/f_%04d.jpg" -i "$OUT/audio.wav" \
  -vf "fade=t=in:st=0:d=1,
       drawtext=fontfile=$FONT:text='$TITLE':fontsize=54:fontcolor=white:x=(w-tw)/2:y=h*0.40:
         shadowcolor=black@0.6:shadowx=2:shadowy=2:alpha='if(lt(t,0.8),0,if(lt(t,1.6),(t-0.8)/0.8,if(lt(t,4),1,if(lt(t,5),5-t,0))))',
       drawtext=fontfile=$FONT:text='$SUB':fontsize=26:fontcolor=white:x=(w-tw)/2:y=h*0.40+70:
         shadowcolor=black@0.6:shadowx=2:shadowy=2:alpha='if(lt(t,1.2),0,if(lt(t,2),(t-1.2)/0.8,if(lt(t,4),1,if(lt(t,5),5-t,0))))',
       fade=t=out:st=29.5:d=1.5,format=yuv420p" \
  -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -shortest -movflags +faststart "$MP4"
echo "wrote $MP4"
