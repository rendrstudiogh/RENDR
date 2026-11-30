# v5: renders (Ken Burns, 0.9 s crossfades) -> 1.5 s blur dissolve -> graded 3D roof-off top view; one file under 28 MB
set -e
S=${S:-.}; D=$(cd "$(dirname "$0")" && pwd)
cd "$S"
[ -f houseclips/renders_kb3.mp4 ] || python3 "$D/kenburns3.py"
# grade the 3D toward the renders: a touch of contrast, warm highlights, soft vignette, fine grain
ffmpeg -v error -y -framerate 30 -i house3d/fr_top5/f_%04d.jpg \
  -vf "eq=contrast=1.04:saturation=0.98,colorbalance=rm=0.02:gm=0.005:bm=-0.025,vignette=angle=PI/6,noise=alls=2:allf=t,format=yuv420p" \
  -c:v libx264 -crf 12 -preset medium top_graded5.mkv
python3 "$D/blend5.py" houseclips/renders_kb3.mp4 top_graded5.mkv house_v5_master.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 house_v5_master.mp4)
VK=$(python3 -c "print(int(27.5*8*1000000/1000/$DUR))")
for p in 1 2; do
  if [ $p = 1 ]; then O="-f null /dev/null"; else O="-movflags +faststart $D/house_tour_v5.mp4"; fi
  ffmpeg -v error -y -i house_v5_master.mp4 -c:v libx264 -preset slow -b:v ${VK}k -maxrate $((VK*3/2))k -bufsize $((VK*2))k -pass $p -passlogfile fin \
    -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv $O
done
rm -f fin*.log*
echo "duration $DUR s, ${VK} kbps, $(stat -c %s $D/house_tour_v5.mp4) bytes"
