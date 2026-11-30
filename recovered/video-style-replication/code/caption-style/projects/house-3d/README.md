# house-3d (partial recovery)

The original README's earlier sections (v1 to v3: 360 spin, walkthrough, interior vignettes) were lost with the container. The two sections below are the exact text that was appended for v4 and v5.

## v4: exterior renders + roof-off top view (38 s)

Interior walkthroughs dropped (they read as CG). The cut is now the real renders, then a 3D top view.

1. `python kenburns2.py` makes `renders_kb2.mp4` (11 s, house_1, house_2, house_4 and the iso site render).
2. `SCENE=scene4.html node render.js frames top 28 fr_top` renders 840 frames (resumable, about 4.6 s per frame on CPU). Scene4 adds ambient occlusion, photo lawn and gravel textures, and room labels about a third of the old size.
3. `bash assemble4.sh` grades the 3D frames toward the renders (contrast, warmth, vignette, light grain), dissolves the renders into them over 1.2 s and does a 2 pass x264 encode to about 28 MB.

## v5: smoother and more realistic (36.6 s)

Same cut as v4, rebuilt for realism and smoothness:

- Bottle palms made of real leaflets (arched rachis, drooping leaflet pairs, ringed bottle trunk) coloured from house_1; soft clustered shrubs and agaves replace the faceted balls.
- Sun moved front left and fill lights lowered, so walls and palms cast visible shadows; lawn has light and dry patches.
- 4x MSAA in the post chain: no edge crawl on window frames while the camera moves.
- The 3D opens at the angle of the iso site render, and `blend5.py` joins them with a 1.5 s blur dissolve. Render crossfades lengthened to 0.9 s (`kenburns3.py`).

Rebuild: `SCENE=scene5.html node render.js frames top 28 fr_top5` (about 6.4 s per frame), then `S=<work dir> bash assemble5.sh`.
