# Song Story style bible (locked: version 3)

Reference: `index.html` (live, scrubbable) and `dejavu-dark-v3.mp4` (1080x1920, 30fps, 16s).

## 1. Line and fill
- One outline for everything: `#16151c`, 7px at 1080 wide. Round joins and caps.
- Flat fills only. No gradients or shading on characters or props. Depth comes from light (section 4), never from rendering.

## 2. Characters
- Real body proportions: full arms with a mitten hand and thumb, foreshortened knees when seated, shoes.
- Heads carry the personality: each character has a unique head shape and a solid black hair mass.
- Face kit: white oval eyes with a black dot pupil, a short brow line, a hooked nose line in a darker skin tone, and a simple mouth (smile, talk, open laugh, sad).
- Clothing: one colour block top with one diagonal accent stripe, plain trousers, contrasting shoes.
- Every character owns one colour. The audience tracks the story by colour.

| Character | Skin | Top | Accent | Trousers | Shoes |
|---|---|---|---|---|---|
| Him | #7a4a2e | #2f7a7e | #f2b631 | #3b3a48 | #f4f1ea |
| New girl | #d9a074 | #f2b631 | #e0785f | #2d4a6e | #e0785f |
| Narrator | #f0c4a0 | #8a5cf0 | #f4f1ea | #22212b | #22212b |

Ghost or memory version of a character: no fill, dashed outline in `#b57bff`.

## 3. Sets
- A wall, a floor and at most three props. If a prop does not help the story, it goes.
- Living room base: wall `#3d5470`, floor `#26324a`, couch `#c4614c` / `#a84f3d`, rug `#34425f`.

## 4. Light (the part that sells it)
- The room defaults to darkness: an overlay of `#02030a` at 94% opacity. Light sources cut holes in it.
- Light rigs built so far:
  - **TV flicker:** cold blue from the front, flickering intensity, throws large head shadows on the back wall.
  - **Window moon:** a hard shaft from the window, light blue, landing on the story's key spot.
  - **Lamp warm:** orange pool, used only for memories and the past.
  - **Phone glow:** purple white, from below the face; her colour, because the light is her.
  - **Moon through blinds:** striped light across the body.
  - **Clock red:** a small red pool that marks the hour.
- Rigs still to build: streetlight sweep, car headlights, fridge light.
- Colour meaning: cold = now and what we pretend, warm = the past and the truth.
- Rule: faces are never fully dark unless the beat is about darkness.

## 5. Story and edit
- Shots are held 3 to 5 seconds with slow camera drift, joined by 0.3 second crossfades. No hard cuts, no flashy transitions.
- Mix three shot types: wide (the room, the light), close-up (a face, for feeling), phone screen insert (lock screen, chat, call). Phone inserts carry plot for free.
- Cut between two worlds by colour when the story has two people (his cold room, her warmer room).
- Each beat changes one thing only.
- Captions: Archivo Black, ALL CAPS, white with a thick black stroke, one keyword in `#f2b631`. 1 to 4 words, one line, about 1.5 seconds each, sitting at about 70% of frame height (clear of the Shorts UI).
- Captions are second person narration ("YOU TYPE THE TRUTH,") and are original, never song lyrics.
- The story follows the song's emotional shape, not its words: verse build = restlessness, pre chorus = walls up and tension, chorus = the truth exposed.
- End on a light change (a light dies, a light stays), then the title card with a song credit.

## 6. Ship checks
- Watch the export on a phone at half brightness before posting.
- Add music from the YouTube Shorts audio library in the app, not baked into the export.
