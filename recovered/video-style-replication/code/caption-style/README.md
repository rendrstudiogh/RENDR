# RENDR caption style

Replicates the Submagic edit style from the reference clip (AI Captions + AI Auto Zooms) on any talking head footage, from raw clips to a finished 4K (2160x3840) vertical video that keeps the footage's original colours.

Every number below was measured from the reference, not eyeballed: frames were feature matched against the raw 4K takes to recover crop, zoom curve and colour grade, and captions were measured in pixels.

## Quick start

```bash
pip install -r requirements.txt          # needs ffmpeg on PATH too
python rendr_style.py take1.mp4 take2.mp4 take3.mp4 -o final.mp4
```

Clips are joined in the order given. The first run transcribes with faster-whisper and saves `final.words.json`; fix any typos in it and rerun with `--words final.words.json`.

| Flag | What it does |
| --- | --- |
| `--words words.json` | Use your own word timings instead of transcribing |
| `--script captions.json` | Exact captions: `[{"start": 0.0, "text": "LOST IT", "colors": {"LOST": "red"}}]` |
| `--zooms zooms.json` / `none` | Exact zoom events, or no zooms. Default plans them automatically |
| `--seed N` | Different auto zoom plan |
| `--zoom-level 1.14` | Auto zoom amount (default 1.14) |
| `--crop-x 0.438` | Left edge of the 9:16 window as a fraction of source width. Default finds the face |
| `--highlight "ghana=green,broke=red"` | Force keyword colours |
| `--highlight-every 4` | Roughly one coloured caption in N |
| `--size 4k` / `1080p` / `WxH` | Output size (default 4k) |
| `--grade` | Apply the reference's contrast/saturation grade (off by default) |
| `--no-pop` | Turn off the caption pop-in |
| `--keep` | Save the `.ass` subtitles and zoom plan next to the output |

## The style spec

**Captions**
- Font: Montserrat Black (900), ALL CAPS. Bundled in `fonts/` (SIL OFL).
- Size: cap height = 2.5% of frame height (48 px at 1920).
- Position: first line centred 60% down the frame; lines hang from their top edge, line pitch 1.77x cap height.
- Max 3 words per caption, back to back with no gaps; wraps to 2 lines when wider than 80% of frame width.
- Colours: white `#FFFFFF`; one keyword in about 1 caption in 4: red `#FF0006` (loss, risk: LOST, MOVE, PREPARED), green `#66FF14` (places, identity: GHANA, DIASPORA, STRUGGLE), yellow `#FAFF1B` (emphasis: MONEY, EASY, FIND, SAVED).
- Keyword drawn 1.18x larger than the white words.
- Glow: soft halo in the text's own colour, about 11 px at 1080 wide, ~45% strength at the letter edge.
- Shadow: blurred black drop shadow, offset ~5 px down.
- Animation: pops from 90% to 100% scale over 150 ms with ease out. No fade.

**Zooms**
- Centred on the frame, never on the face. Held flat, no creep.
- Level 1.14x by default. The reference used 1.25x (one at 1.30x); dialled back ~45% for a calmer look. Use `--zoom-level 1.25` for the original punch.
- Auto zooms only start on keyword captions, so each one lands on a point being made. For client work, hand-place them in a zooms JSON (see `projects/cpjhug/zooms.json`, each with a `why`).
- Timing matches the reference; motion is smoothed. The reference snapped in over 0.3 s and hard cut back out, which reads as jerky (up to 30% of the frame in one frame). Here every move uses smootherstep easing (zero speed at both ends): quick punch-ins 0.6 to 0.9 s, slow pushes 1.5 to 3.5 s, and every zoom eases back out over 0.7 s. Largest frame to frame change: 2.7%.
- 2.3 to 4.5 s at 1.0x between auto zooms. Every transition lands on a caption change.

**Framing and colour**
- 1.0x = full height 9:16 window cut from the 16:9 source, scaled with Lanczos.
- Original colours: Rec.709 limited range end to end, YUV/RGB conversions pinned to Rec.709 with accurate rounding, output tagged bt709. Measured drift vs the source: under 0.5 of 255 levels (ffmpeg's default conversion drifted 2.5 and left the file untagged).
- The reference also carried a grade (per channel contrast curves, +15% saturation). It is kept as an opt-in `--grade`.

## Known limits

- Keyword colours are a word list approximation of Submagic's AI picks. They will not match every time; use `--highlight` or `--script` when it matters.
- 4K from 16:9 4K footage is upscaled: a 9:16 window of a 3840x2160 frame holds 1216x2160 real pixels, so the 2160x3840 output is a 1.78x Lanczos upscale (about 2.2x inside a 1.25x zoom). It looks clean but is not native 4K detail. Shoot vertical, or 6K/8K, for true 4K vertical.
- Face detection for auto crop needs OpenCV 4.x (OpenCV 5 dropped the Haar detector). Without it the crop centres.

## Project 1005

`projects/1005/` holds the exact caption script and zoom list lifted from the reference for the eight 1005 takes. Rebuild with:

```bash
python rendr_style.py 1005-1.mp4 1005-2.mp4 1005-3.mp4 1005-4.mp4 1005-5.mp4 1005-6.mp4 1005-7.mp4 1005-8.mp4 \
  -o 1005_final.mp4 --script projects/1005/captions.json --zooms projects/1005/zooms.json --crop-x 0.438
```

## Project cpjhug

`projects/cpjhug/` holds the transcript, word timings, hand-written caption script and 5 intentional zooms for the eleven cpjhug takes. Transcribed with Whisper small (words) aligned against Vosk (timing). Rebuild with:

```bash
python rendr_style.py cpjhug-{1..11}.mp4 -o cpjhug_final.mp4 \
  --script projects/cpjhug/captions.json --zooms projects/cpjhug/zooms.json --crop-x 0.43
```

## Project 1006

`projects/1006/` holds the transcript, word timings, caption script (`build_script.py` generates `captions.json` and `zooms.json`) and 7 intentional zooms for the eight 1006_1 takes. Rebuild with:

```bash
python rendr_style.py 1006_1-{1..8}.mp4 -o 1006_final.mp4 \
  --script projects/1006/captions.json --zooms projects/1006/zooms.json --crop-x 0.415
```
