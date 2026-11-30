# Video style replication: playbook

Recovered from session `c214b048` after its container was reclaimed before branch `claude/practical-dijkstra-dywar8` reached GitHub. Two pieces of work lived in that session:

1. **RENDR caption style**: a tool that replicates a Submagic reference edit (captions, glow, colour, zooms) on raw talking-head clips, applied to client projects 1005, cpjhug and 1006.
2. **House tour**: six architectural renders of a house turned into a short tour video (exterior renders, then a 3D model with the roof lifting off and room labels).

Important: the core caption tool `rendr_style.py`, its project data (captions.json, zooms.json, word timings) and fonts were NOT in the recovered context. They exist verbatim in `RENDR_caption-style.zip`, which was sent to the user during the session for manual upload. Use that zip as the source of truth for the caption tool. This playbook carries the full style spec so the tool can also be rebuilt from scratch.

## What it makes

**Talking-head reels (caption style)**
- Input: raw 16:9 4K talking-head takes (3840x2160), several takes per project, joined in order.
- Output: vertical 9:16 at 4K, 2160x3840, keeping the source frame rate and original audio.
- Delivery: split into 2 or 3 parts so each file stays under a 30 MB upload limit, H.265 tagged `hvc1` (or H.264), 2 pass, bt709 tagged.
- Length: the sum of the takes.

**House tour**
- Input: 6 stills: 4 exterior renders (`house_1`, `house_2`, `house_3`, `house_4`), 1 isometric site model (`house_5_iso`), 1 floor plan (`house_6_plan`).
- Output: 16:9 landscape, 1920x1080, 30 fps, one file under 28 MB.
- v4: 37.8 s. v5 (final): 36.6 s. Structure: about 10 s of Ken Burns moves over 4 renders, a dissolve, then about 27 s of a 3D top view where the roof lifts off and room labels fade in.

## Style rules

### Caption style (measured from the Submagic reference by feature matching frames against the raw 4K takes)

Captions
- Font Montserrat Black (900), ALL CAPS.
- Cap height 2.5% of frame height (48 px at 1920).
- First line centred 60% down the frame; lines hang from their top edge (ASS `\an8`); line pitch 1.77x cap height.
- At most 3 words per caption, shown back to back with no gaps; wrap to 2 lines when wider than 80% of frame width.
- Colours: white `#FFFFFF`. About 1 caption in 4 gets one keyword coloured: red `#FF0006` for loss and risk (LOST, MOVE, PREPARED), green `#66FF14` for places and identity (GHANA, DIASPORA, STRUGGLE), yellow `#FAFF1B` for emphasis (MONEY, EASY, FIND, SAVED).
- Keyword drawn 1.18x larger than the white words.
- Glow: soft halo in the text's own colour, about 11 px at 1080 wide, about 45% strength at the letter edge (built as stacked blurred ASS layers).
- Shadow: blurred black drop shadow about 5 px down.
- Animation: pop from 90% to 100% scale over 150 ms, ease out (ASS `\t` scaling). No fade.

Zooms
- Centred on the frame, never on the face. Held flat, no creep.
- Level 1.14x by default (the reference used 1.25x, one at 1.30x; the user asked for 40 to 50% less).
- Zooms start only on keyword captions so each lands on a point. For client work, zooms are hand placed in a zooms JSON with a `why` per zoom.
- Smootherstep easing (zero speed at both ends): punch-ins 0.6 to 0.9 s, slow pushes 1.5 to 3.5 s, every zoom eases out over 0.7 s. Largest frame to frame change 2.7%. (The reference snapped in over 0.3 s and hard cut out, which read as jerky.)
- 2.3 to 4.5 s at 1.0x between auto zooms. Every zoom transition lands on a caption change.

Framing and colour
- 1.0x is the full-height 9:16 window cut from the 16:9 source, scaled with Lanczos (OpenCV `warpAffine`).
- Keep original colours: Rec.709 limited range end to end, conversions pinned to Rec.709 with `accurate_rnd+full_chroma_int`, output tagged bt709. Measured drift under 0.5 of 255 levels.
- The reference's grade (per channel contrast curves, +15% saturation) exists only as opt-in `--grade`. The user rejected grading.

Pacing, transitions, audio
- No cuts or transitions added inside a take; takes are joined in order.
- No music or SFX were added; the original audio passes through.

### House tour style

- Real renders first, 3D second. The renders carry the realism; the 3D carries the layout.
- Ken Burns per render: 3.2 s, smootherstep zoom and pan, Lanczos; zooms 1.02 to 1.22. Crossfades 0.6 s (v4), 0.9 s (v5).
- Render to 3D join: v4 plain 1.2 s dissolve; v5 1.5 s blur dissolve (outgoing frame blurs up to sigma 9 while fading, incoming sharpens from sigma 9), with the 3D camera opening at the iso render's angle.
- 3D shot: one 28 s orbit with a single smootherstep ease over the whole shot. Roof lifts (quadratic) between 10% and 27% of the shot and fades out from 20% to 27%; labels fade in from 31% to 40%. Camera v5: radius 23 to 15.5 m, height 25 to 17.5 m, azimuth -52 to 38 degrees, fov 38.
- Room labels: small dark pill sprites, name in bold caps plus area in m2, sprite scale 2.35 x 0.69 m, always on top.
- Grade on the 3D to match the renders (v5): `eq=contrast=1.04:saturation=0.98`, warm `colorbalance=rm=0.02:gm=0.005:bm=-0.025`, `vignette=angle=PI/6`, temporal grain `noise=alls=2:allf=t`.
- Lighting (v5): ACES tone mapping, exposure 1.12, sun 3.3 from front left (-13, 24, 30) with 4096 soft shadows, hemisphere 0.62, environment 0.38, fill 0.32, GTAO ambient occlusion, 4x MSAA.

## Pipeline

### A. Caption style reel

1. Transcribe. `rendr_style.py` uses faster-whisper by default and writes `<out>.words.json`. In the session HuggingFace was blocked, so transcription ran in Node with npm-bundled models: Whisper small (ONNX, npm `sts-whisper-small`, via `@huggingface/transformers` v3) for the words, Vosk (npm `vosk-stt`, Zamia English model, grammar constrained to the Whisper words) for timing, joined by a DP forced alignment. Fix typos in the words JSON by hand.
2. Write the caption script (`captions.json`): 1 to 3 words per entry, start time, optional `colors` map. For client work this is hand written.
3. Place zooms (`zooms.json`): start, end, level, type (punch or push), and a `why`. For 1006 a `build_script.py` generated both JSON files.
4. Render:
   ```bash
   pip install -r requirements.txt   # ffmpeg on PATH, opencv<5
   python rendr_style.py take1.mp4 take2.mp4 ... -o final.mp4 \
     --script projects/<name>/captions.json --zooms projects/<name>/zooms.json --crop-x 0.43
   ```
   Measured crop-x per project: 1005 = 0.438, cpjhug = 0.43, 1006 = 0.415.
5. Split for upload: cut the 4K output into 2 or 3 parts and encode each 2 pass to land under 30 MB (x265 with `-tag:v hvc1`, bt709 tags).

### B. House tour (v5, final)

All paths relative to the work dir that holds `hf/` (the source renders), `houseclips/` and `house3d/` (three.js r0.169 in `node_modules`, Playwright).

```bash
cd house3d
python3 derive_v5.py                                   # v4 parts -> _head5.js, _site5.js, _shots5.js
cp _house4.js _house5.js
cat _head5.js _house5.js _site5.js _shots5.js > scene5.html
PREVIEW='[["top",0],["top",0.5],["top",1]]' SCENE=scene5.html node render.js preview   # check stills
SCENE=scene5.html node render.js frames top 28 fr_top5   # 840 JPEG frames, resumable, about 6.4 to 7.2 s each
cd ..
S=$PWD bash /path/to/caption-style/projects/house-3d/assemble5.sh
```
`assemble5.sh` runs `kenburns3.py` if `houseclips/renders_kb3.mp4` is missing, grades the frames, runs `blend5.py` for the blur dissolve, then a 2 pass x264 encode at a bitrate computed for 27.5 MB (decimal).

Verification used every time: sample frames at fixed timestamps into a contact sheet (`ffmpeg -ss T -frames:v 1`, `xstack`), read one full resolution late frame, confirm size with `stat` against the decimal MB limit.

## Mechanical vs judgment

Mechanical (a script runs it, no AI):
- Transcription and forced alignment once models are present.
- Rendering captions from a script JSON, zooms from a zoom JSON, crop, scale, colour-safe encode, splitting into size-capped parts.
- Ken Burns moves, 3D frame rendering, grading, blur dissolve, 2 pass size-targeted encode.
- Deriving v5 scene parts from v4 (`derive_v5.py`).

Judgment (needs a creative decision):
- Which words are keywords and which colour each gets (the auto word list only approximates Submagic's picks).
- Where zooms go and whether each is a punch or a push (the `why` field).
- Fixing transcription errors and splitting lines into natural 1 to 3 word groups.
- Crop-x per project when the face is off centre.
- House: which renders to use, the camera path, label sizes, how realistic is realistic enough, matching the 3D look to the renders, and when to drop a section that reads as CG (the interiors).

## Tools and services

- ffmpeg with libx264, libx265, libass, xfade.
- Python 3 with opencv-python 4.x (pinned below 5), numpy.
- faster-whisper (default transcriber in `rendr_style.py`).
- Node 22 (22.22.0), `@huggingface/transformers` v3, npm `sts-whisper-small` (Whisper small ONNX), npm `vosk-stt` with the Zamia English model.
- three.js r0.169 (npm `three`), Playwright with headless Chromium on SwiftShader (`--use-angle=swiftshader --enable-unsafe-swiftshader`).
- Montserrat Black (SIL OFL), bundled in `caption-style/fonts/`.
- Higgsfield was considered for the house video; uploads were blocked by the network policy and the user later said not to spend credits. Nothing in the final pipeline uses it.

## What the user liked and rejected

Liked
- The caption look replicated from the reference ("everything else is relatively good").
- Smooth, intentional zooms after easing was added and the level was reduced.
- House v3: "almost perfect" on the exterior shots.
- House v4 onward: the opening real-render section ("the start looked somewhat realistic").

Rejected
- Colour grading on the reels: keep the original colours.
- Strong zooms: reduce by 40 to 50% and make each one intentional.
- Anything not 4K for the reels; files over the upload limit.
- House v1: flat camera moves over stills. Wanted a 3D 360.
- House interior walkthroughs and vignettes: "didn't look good and realistic".
- Oversized room labels ("bedroom is too big").
- The end of v3 looking "too digital".
- Spending Higgsfield credits.
- v4 still not smooth or realistic enough, which led to v5.

## Gotchas

- OpenCV 5 dropped `CascadeClassifier`; pin `opencv-python<5` or the auto crop silently centres.
- ffmpeg's default RGB/YUV conversion drifted colours by about 2.5 levels and left files untagged. Always pass Rec.709 matrices, `accurate_rnd+full_chroma_int` and bt709 tags.
- Upload limits are usually decimal MB: a 30,214,655 byte file is 28.8 MiB but 30.2 MB and can be rejected. Target 27.5 MB decimal.
- Long renders died with container restarts (exit 137) and left mp4 files without a moov atom. Render one JPEG per frame and skip existing frames so a rerun resumes.
- SwiftShader already uses all 4 cores; running parallel render processes gains nothing.
- GTAO drew dark slabs at windows because transparent glass and sprites entered its depth/normal pass. Hide sprites and transparent meshes in `overrideVisibility`.
- Titles on white renders were invisible: use ASS `BorderStyle 3` dark boxes.
- Fill and hemisphere light washed out sun shadows until they were lowered; test with a sun-only debug render to confirm shadows exist.
- EffectComposer render targets have no MSAA by default; pass a `WebGLRenderTarget` with `samples: 4` or edges crawl while the camera moves.
- The iso site render and the 3D model disagree on the site layout (render: driveway gate on the side wall; model: gate on the front wall), so a pixel-matched morph between them is impossible. Correct the 3D site if the iso render is the true design.
- Camera paths collided with geometry (palm in a doorway, wardrobes filling frame); preview stills at several t values before a full render.
- Network policy blocked HuggingFace, raw GitHub, upload.higgsfield.ai and a CloudFront host; npm and PyPI worked, which is why models came from npm packages.
- `git push` returned 403 all session because the Claude GitHub App had no access to the repo, and the work was lost when the container was reclaimed. Confirm push access before long work.
- Python: `open(f, 'w').write(x + open(f).read())` truncates the file before reading it. Read first, then write.

## File index

Paths are relative to `code/`. VERBATIM means the exact final content was in context. REBUILT means reconstructed or newly written during recovery.

| File | Status | Notes |
| --- | --- | --- |
| `caption-style/README.md` | VERBATIM | Caption tool docs and full style spec, as of the last read in session. |
| `caption-style/projects/house-3d/README.md` | REBUILT | The v4 and v5 sections are verbatim; the earlier v1 to v3 sections were lost and replaced by a one-line note. |
| `caption-style/projects/house-3d/kenburns2.py` | VERBATIM | Ken Burns over 4 renders, 0.6 s crossfades. |
| `caption-style/projects/house-3d/kenburns3.py` | VERBATIM | Generated from kenburns2.py by the same sed used in session (0.9 s crossfades, writes renders_kb3.mp4). |
| `caption-style/projects/house-3d/blend5.py` | VERBATIM | Blur dissolve from renders into the 3D. |
| `caption-style/projects/house-3d/assemble5.sh` | VERBATIM | v5 grade, blend and 2 pass encode. |
| `caption-style/projects/house-3d/assemble4.sh` | REBUILT | Encode block matches the original; the grade and xfade graph are reconstructed from notes. |
| `scratchpad/house3d/render.js` | VERBATIM | Playwright driver: preview, resumable frames, direct mp4. |
| `scratchpad/house3d/_head4.js` | VERBATIM | Scene setup, AO, lights, textures, materials (v4). |
| `scratchpad/house3d/_site4.js` | VERBATIM | Lot, lawn, paving, walls, v4 palms and shrubs. |
| `scratchpad/house3d/_shots4.js` | VERBATIM | Roof fade, labels, camera shots (v4). |
| `scratchpad/house3d/derive_v5.py` | REBUILT | New during recovery: applies the exact v5 edits to the v4 parts. |
| `scratchpad/house3d/_head5.js` | VERBATIM | Output of derive_v5.py; matches the v5 file used for the final render. |
| `scratchpad/house3d/_site5.js` | VERBATIM | Output of derive_v5.py (real-leaflet bottle palms, soft shrubs, agaves, lawn patches). |
| `scratchpad/house3d/_shots5.js` | VERBATIM | Output of derive_v5.py (iso-matched opening, clear ending). |

Not recovered (not in context; use `RENDR_caption-style.zip` where noted):
- `caption-style/rendr_style.py`, `requirements.txt`, `fonts/`: in the zip.
- `caption-style/projects/1005/`, `cpjhug/`, `1006/` (captions.json, zooms.json, transcripts, word timings, build_script.py): in the zip.
- `scratchpad/house3d/_house4.js` (the house geometry, rooms, furniture, labels; about 400 lines), so `scene4.html` and `scene5.html` cannot be rebuilt until it is recreated. The house-3d folder in the zip holds the scene files that existed when the zip was made, which may include an earlier `scene3.html` with the same house code.
- Earlier house files: `scene.html` to `scene3.html`, `plan3d.py`, `kenburns.py`, `assemble3.py`, `titles.ass`, `titles3.ass`, `frames_job.sh`, `render_all.sh`.
- Texture images (`stone.jpg`, `tx_lawn.jpg`, `tx_gravel.jpg`): binary, cropped from the renders.
