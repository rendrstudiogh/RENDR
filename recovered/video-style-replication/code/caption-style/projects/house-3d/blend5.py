# renders (Ken Burns) -> blur dissolve -> graded 3D top view; writes a near-lossless master
import cv2, numpy as np, subprocess, sys
kb, top, out = sys.argv[1:4]
W, H, FPS, N = 1920, 1080, 30, 45                       # 1.5 s dissolve
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def frames(p):
    c = cv2.VideoCapture(p)
    while True:
        ok, f = c.read()
        if not ok: return
        yield f
def blur(f, s): return f if s < 0.3 else cv2.GaussianBlur(f, (0, 0), s)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p',
  '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', out], stdin=subprocess.PIPE)
A = list(frames(kb)); B = frames(top)
for f in A[:-N]: enc.stdin.write(f.tobytes())
for j, (fa, fb) in enumerate(zip(A[-N:], B)):
    a = ss((j + 1) / (N + 1))
    m = cv2.addWeighted(blur(fa, 9 * a), 1 - a, blur(fb, 9 * (1 - a)), a, 0)
    enc.stdin.write(m.tobytes())
n = len(A) - N + N
for f in B: enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print(n, 'frames', n / FPS, 's')
