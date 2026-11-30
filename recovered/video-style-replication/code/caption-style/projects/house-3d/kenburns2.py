import cv2, numpy as np, subprocess
W, H, FPS, DUR = 1920, 1080, 30, 3.2
def ss(x): x = min(1, max(0, x)); return x*x*x*(x*(6*x-15)+10)
# (image, start zoom, end zoom, start centre (fx,fy), end centre)  centres as fractions of the image
MOVES = [
  ('hf/house_1.png', 1.04, 1.16, (0.50, 0.52), (0.46, 0.50)),     # wide: slow push toward the entrance
  ('hf/house_2.png', 1.14, 1.14, (0.40, 0.55), (0.60, 0.50)),     # driveway: lateral pan
  ('hf/house_4.png', 1.04, 1.20, (0.50, 0.55), (0.42, 0.52)),     # front: push in to the stone panel
  ('hf/house_5_iso.png', 1.02, 1.22, (0.50, 0.50), (0.47, 0.50)), # top: slow push down onto the plot
]
enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p',
  '-c:v','libx264','-crf','14','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
  'houseclips/renders_kb2.mp4'], stdin=subprocess.PIPE)
n = int(DUR * FPS); xf = int(0.6 * FPS)
clips = []
for path, z0, z1, c0, c1 in MOVES:
    im = cv2.imread(path); im = im[6:-6, 6:-6]
    h, w = im.shape[:2]; base = max(W / w, H / h)
    frames = []
    for i in range(n):
        t = ss(i / (n - 1)); z = z0 + (z1 - z0) * t
        cx = (c0[0] + (c1[0] - c0[0]) * t) * w; cy = (c0[1] + (c1[1] - c0[1]) * t) * h
        s = base * z
        # keep the window inside the image
        hw, hh = W / 2 / s, H / 2 / s
        cx = min(max(cx, hw), w - hw); cy = min(max(cy, hh), h - hh)
        M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float64)
        frames.append(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))
    clips.append(frames)
# crossfade between clips
out = []
for k, fr in enumerate(clips):
    if k == 0: out.extend(fr); continue
    for j in range(xf):
        a = ss((j + 1) / (xf + 1)); prev = out[-xf + j]
        out[-xf + j] = cv2.addWeighted(prev, 1 - a, fr[j], a, 0)
    out.extend(fr[xf:])
for f in out: enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); print(len(out), 'frames', len(out) / FPS, 's')
