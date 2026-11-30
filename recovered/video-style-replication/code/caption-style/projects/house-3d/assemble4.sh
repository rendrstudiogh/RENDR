# exterior renders (11 s) -> 1.2 s dissolve -> graded 3D roof-off top view (28 s); one file under 28.5 MB (decimal)
# REBUILT during recovery: lines 10 to 20 match the original, the grade and filter graph above them are reconstructed.
set -e
D=/home/user/RENDR/caption-style/projects/house-3d
cd /tmp/claude-0/-home-user-RENDR/c214b048-306d-55c3-a13f-5b431215bb35/scratchpad
ffmpeg -v error -y -framerate 30 -i house3d/fr_top/f_%04d.jpg \
  -vf "eq=contrast=1.05:saturation=1.07,colorbalance=rm=0.025:gm=0.005:bm=-0.03,vignette=angle=PI/6,noise=alls=3:allf=t,format=yuv420p" \
  -c:v libx264 -crf 12 -preset medium top_graded.mkv
FC="[0:v]settb=AVTB,fps=30,format=yuv420p[a];[1:v]settb=AVTB,fps=30,format=yuv420p[b];[a][b]xfade=transition=fade:duration=1.2:offset=9.8[v]"
ffmpeg -v error -y -i houseclips/renders_kb2.mp4 -i top_graded.mkv -filter_complex "$FC" -map "[v]" -c:v libx264 -crf 14 -preset slow \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv house_top_master.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 house_top_master.mp4)
VK=$(python3 -c "print(int(27.5*8*1000000/1000/$DUR))")
for p in 1 2; do
  if [ $p = 1 ]; then O="-f null /dev/null"; else O="-movflags +faststart $D/house_tour_final.mp4"; fi
  ffmpeg -v error -y -i house_top_master.mp4 -c:v libx264 -preset slow -b:v ${VK}k -maxrate $((VK*3/2))k -bufsize $((VK*2))k -pass $p -passlogfile fin \
    -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv $O
done
rm -f fin*.log*
echo "duration $DUR s, ${VK} kbps, $(stat -c %s $D/house_tour_final.mp4) bytes"
