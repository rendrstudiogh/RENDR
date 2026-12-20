# 3:15 (Breathe) pipeline

- `../template.html` is the animation source. `cast.js` is injected at `/*CAST*/` to make `../index.html`.
- `mix7.py` builds the voice track (pitch up, per-shot pacing), the song bed (one continuous run, sped up 5%, one steady low-pass until the chorus drop, then the full chorus), the shot timeline and the captions. It expects the Fish Audio takes and the song file as local inputs; the song is not stored in this repo.
- `rec3.js` renders frames from `../index.html?capture` (run 4 in parallel: `node rec3.js START END`), then encode with ffmpeg at 30 fps and mux `mix7.wav`.
- `shots2.js` renders single check frames: `node shots2.js 1.5 20 44`.

Only the silent export and the voiceover are stored here. Add the music inside the Shorts or TikTok editor, or re-run the mix locally with your own copy of the track.
