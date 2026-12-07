# Shorts with real-world materials

The other kit in this skill: you write `short.py` and it is built inside Blender, with no window.
Real scanned walls, roofs, trees and skies from Poly Haven (free for any use), tall or wide, 1 to 2 hours for 10 seconds with Blender's full render, or about a minute with the quick draw.
Use it only when the user asks for real materials or a wide video; everything else is in [SKILL.md](SKILL.md), and setup and the first questions are the same.
The first Short that uses real-world assets downloads them from Poly Haven by itself (the example: 13 assets, 118 MB).

The look: flat cartoon people (a plain white head a little wider than tall, about a quarter of their height, sunk a little into a tall bean-shaped body that is the clothes; one bold near-black outline, thin on the lit side and heavy on the shadow side; eyes, brows and mouths drawn as bold as the outline; hair down to the sides of the face with a parting and light bands; shaded clothes; long thin legs and arms with ball hands) standing large in a sunny, richly detailed 3D world (real grass blades, sided houses, trees, a blue sky), lit by a real sun.

## The order of work

Never skip ahead.
A full render is the most expensive step, so it happens once, at the end.

1. **Story first.**
   Agree the story with the user in a few lines before any code: who, what they want, what goes wrong, how it ends.
   A boring Short stays boring in Blender.
   Blender changes the picture; it does not change the story, the voice or the cuts.
2. **Shot list.**
   Three to six shots for a 10 to 20 second Short.
   For each: seconds from and to, what the viewer must see, and the lens (wide for the place, long for a face).
   Alternate wide shots and close-ups; a close-up of a reaction is where the laugh is.
3. **Write `short.py`** in its own folder, from the pattern below.
   In the commands below, `run.py` means the file in this skill's own folder (for example `python3 .claude/skills/blender-shorts/run.py my-short/short.py`); everything it makes goes to `out/` next to `short.py`.
4. **Check without rendering**: `python3 run.py my-short/short.py`
   This prints the checks only.
   Fix every FAIL line.
   Read every warn line and decide.
5. **Test frames.**
   Quick draw first, since it takes seconds: `python3 run.py my-short/short.py --fast --stills auto` (frames land in `out/fast-stills/`).
   With real light, when the Blender render is the goal: `python3 run.py my-short/short.py --stills auto --quality good`
   Or name the moments in seconds: `--stills 0.5,3.8,8.9`.
   Look at them yourself: the quick draw writes one picture per moment in `out/fast-stills/`; the Blender test frames also make `out/sheet.png` and print an estimate for the whole Short.
   Fix the worst thing first, then render the test frames again.
   Expect many rounds; that is where the quality comes from.
6. **Movement check**: on the quick draw, `--fast --final` is already fast (well under a minute for 10 seconds), so use that video; for the Blender render, `--final --quality draft --scale 50` renders the whole Short small and fast.
   Cut frames from the video (6 a second is enough) and check the walking, the timing and the camera moves.
   Stills cannot show you movement.
7. **The final, once**: `--fast --final` for the quick draw, or `--final --quality good` for the Blender render (see "Two ways to draw the same Short").
   For the Blender render, tell the user the estimate that the Blender test frames printed before you start, and run it in the background.
   (In `--fast` runs the first line still names the Blender settings; the quick draw ignores them.)

## The pattern for `short.py`

```python
from kit import *

new_short("my-short", seconds=10)                 # always first

# materials (colours are written as they look on screen)
siding = mat_bricks("siding", "#d7e3ee", mortar="#8fa0b3", brick=(7.0, 0.17))   # long thin "bricks" = house siding
trim = mat("trim", "#ffffff", rough=0.4, coat=0.3)
concrete = mat("concrete", "#c9c6bf", rough=0.85, bump=0.35, bump_size=0.02, mottle=0.25)

# the place: z is up, metres, every shape's origin is the centre of its base
ground("earth", 400, mat("lawn floor", "#1f4d17", rough=1.0))
grass("lawn", area=(-7, -7, 8, 4), per_m2=1500)   # real blades; thick near the camera
grass("lawn far", area=(-14, 4, 16, 8), per_m2=600)
box("house", (18, 6.8, 5.8), at=(-1, 12.4, 0), material=siding)
tree("oak", at=(-6, 5.6), height=7.5, crown=3.0)
clouds(count=10, size=9, height=(60, 110))

# light: the sun to one side of the camera, never straight behind it
light_the_scene("sunny", sun_from=238, film="vivid")

# people: flat cut-outs that always face the camera; "left"/"right" are as the viewer sees them
kid = flat_person("Juno", at=(-0.95, 1.0), height=1.45, shirt="#ffb703", hair="top", looks="right")
man = flat_person("Mr Bell", at=(4.6, 0.85), height=1.85, shirt="#2b3a55", hat="brim", looks="left",
                  detail="tie", detail_colour="#c1121f", moustache=True)

# the story, in seconds
kid.expression(0, eyes="happy", mouth="grin")
kid.hop(0.2, 0.75)
kid.talk(0.3, 1.5, rest="grin")
man.walk(0.2, 2.6, to=(1.4, 0.85))
man.expression(3.9, eyes="half", mouth="flat", brows="angry")
man.arm("left", 3.2, 3.6, up=25, bend=125)        # hand to chin

# cameras and shots
wide = camera("wide", at=(0.35, -5.4, 1.15), look_at=(0.35, 1.0, 1.5), lens=35, fstop=6.3, focus=kid.head)
move(wide, 0, 3.2, at=(0.35, -4.7, 1.2), ease="inout")   # a slow push-in
shot(wide, 0, 3.2)
close = camera("on him", at=(0.9, -2.3, 1.55), look_at=(1.4, 0.85, 1.5), lens=60, fstop=3.2, focus=man.head)
shot(close, 3.2, 10)

finish(__file__)                                  # always last
```

A complete 10-second example is in `examples/five-cents/short.py`.

## What the kit gives you

| You want | Use |
| --- | --- |
| Flat people | `flat_person(name, at, height, shirt, pants, hair, hat, detail, moustache, looks, seat, chair)`; detail: stripe, tie, buttons, apron, lanyard, zip; `seat=0.48, chair=handle` sits them on a chair (a flat person always faces the camera, so turn the chair side-on toward what they use, its back beside them) |
| What they do | `.expression(t, eyes, mouth, brows)` (a new pair of eyes comes in through a quick blink; `blink=False` to skip it), `.mark("sweat" or "blush", t0, t1)`, `.talk`, `.blink`, `.walk`, `.hop`, `.lean`, `.tilt_head`, `.arm(side, t0, t1, up, bend)`, `.wave`, `.hold(prop, side)` |
| Faces | eyes: dot, open, wide, happy, closed, half. mouth: smile, flat, frown, open, small, grin (wide, teeth along the top), teeth (clenched grid), o, wavy. brows: none, flat, angry, worried, up |
| Your own flat drawings | `shape(name, points, colour, layer, parent, ink, shade)`, `stroke(...)`, `tapered(...)` (a brush stroke), with `ellipse`, `rounded_box`, `arc` for the points |
| Shapes | `box`, `cylinder` (also cones and posts), `ball`, `capsule`, `roof`, `ground`, `text` (sign letters). Every shape's origin is the centre of its base, so a ball that spins turns around the point it stands on and sinks into the ground: give a moving, spinning ball `centred=True` |
| Words and pictures | `text(name, words, size, at, align="LEFT", font="/path/to/font.ttf")` for screen and sign words in a real font; `picture(name, "photo.jpg", (wide, tall), at, glow)` for a photo, a poster or what a screen shows (a lit screen: glow about 1, divided by the mood's brightening, so 0.35 at night). Screen colours should give light only: `mat(name, "#000000", rough=1.0, glow=..., glow_colour=...)`, or the room's lamps shine on them and wash them out |
| Nature | `grass(area, per_m2, holes)`, `tree`, `bush`, `clouds` |
| Real-world surfaces | `mat_scan(name, "poly haven name", size, tint)`: a scanned real surface (roof tiles, concrete, wood, plaster, bricks) |
| Real sky | `sky_photo("poly haven name", sun_from)`: a photo of a real sky that lights the scene; use it instead of `light_the_scene` |
| Real models | `model(name, "poly haven name", at, height, turn)`: a real tree, shrub, hydrant, bench... |
| Code-made materials | `mat(name, colour, rough, metal, coat, glow, soft, bump, mottle)`, `mat_bricks` (bricks, siding, shingles), `mat_cobbles` |
| Light | `light_the_scene(mood, sun_from, haze, film)`: moods sunny, day, morning, evening, dusk, night, rainy. `lamp(...)`, `switch_lamp(lamp, t, watts)` to turn one on or off during the Short |
| Rain and wet streets | `rain(area, top, per_m2)`, `puddle(name, at, size)`, `mat_water()`, `wet=` on `mat_scan`, `flat_light(own, catch, shadow_side)` so flat people sit in a dim scene and their outline is heavy on the side away from the light |
| Show and hide | `appear(thing, t)`, `vanish(thing, t)`: a lit bulb replacing a dark one, a sign popping in. Each of them keys second 0, so never use both on the same thing (the second call undoes the first): for a thing shown from one second to another (a screen page, a caption) use `show_between(thing, t0, t1)`; for out-then-back-in, move the thing away and back |
| Camera | `camera(name, at, look_at, lens, fstop, focus, near)`, `target_of(cam)` to pan, `shot(cam, start, end, dissolve=0.2)`. `near=0.05` lets a camera come within a few centimetres of a screen or a prop (move its target with it to fly in); `dissolve` blends from the shot before, in both ways of drawing |
| Movement | `move(thing, t0, t1, at, rot, scale, ease)`, `key(thing, t, ...)`, `key_value(owner, "property", t, value)` |
| Eases | smooth, linear, in, out, inout, overshoot, bounce, hold |
| Group and attach | `group(name, at)` makes a handle; `attach(child, parent)` |
| 3D toy people | `person(...)` (round 3D figures, an older style; flat people are the default) |

Things the kit does not have, and how to do them:

- Animals and other characters: draw them with `shape()` and `stroke()` (flat, inked) and move them with `move()`. Unlike `flat_person`, these do not turn to face the camera and the checks do not look at them, so keep every camera in front of them and check them in the test frames yourself.
- A kick or a step: a person's legs are `person.legs["left"]` and `person.legs["right"]`; key their rotation with `key()`, and start the ball moving on the frame the foot reaches it.
- Faces under a cap: `hat="cap"` covers the brows, so `brows=` shows nothing; use the eyes and mouth for the feeling, or a different hat.
- Close-ups of small things (a phone or laptop screen): the quick draw cuts away anything nearer than 30 cm to the camera, so keep the camera at least 0.32 m away and use a longer lens (40 to 50) to fill the frame.
- Arms: `.arm(side, t0, t1, up=150)` puts a hand straight up, but on a short figure the big head hides the arm; keep `up` at about 120 or less unless the figure is turned.

Read the kit files when you need the details; each function says what its numbers mean.
You can use any Blender Python (`bpy`) next to the kit when the kit has no helper for something.

## A realistic background: real-world assets

The people are flat cartoons; the world behind them should look real.
That contrast is the look.
Code-made walls and trees read as a toy world, so build the background from real-world assets:

- `sky_photo(...)` for the light: a real sun, real clouds, real reflections in the windows.
- `mat_scan(...)` for every big surface: roof, path, walls, wood.
  Paint a pale scan with `tint=` to get a coloured wall that still has real texture.
- `model(...)` for one or two plants near the camera, and a prop or two (a fire hydrant, a bench).
- Build walls of boards as real overlapping boards (thin tilted boxes), not a flat box with lines drawn on it: each board then catches the sun.
- Keep `grass()` for lawns.

The assets come from Poly Haven (polyhaven.com), a free library where everything is public domain (CC0): free to use in any video, no credit needed.
Each file is downloaded the first time a Short asks for it, checked against Poly Haven's checksum, and kept in this skill's `assets/` folder, so the next run needs no internet.
Tell the user before the first download how much it will be: a sky is about 20 MB, a surface 5 to 8 MB, a shrub or prop 2 to 6 MB, a tree 40 to 100 MB.
The example Short uses 13 assets, about 118 MB in all.
If a download fails, the Short still renders with a plain stand-in, and the output says "ASSET PROBLEM".

To pick assets, look at https://polyhaven.com (the asset's name is the last part of its page address), or read the lists at `https://api.polyhaven.com/assets?t=textures` (also `t=hdris` and `t=models`).
Good skies for this look: `kloofendal_48d_partly_cloudy_puresky` (midday), `sunflowers_puresky` (clear noon), `kloppenheim_06_puresky` (golden evening).

Write the stand-in on the same line, so a Short never breaks without internet:

```python
sky_photo("kloofendal_48d_partly_cloudy_puresky", sun_from=238) or light_the_scene("sunny", sun_from=238, film="vivid")
model("oak", "island_tree_02", at=(-6, 5.6, 0), height=8) or tree("oak", at=(-6, 5.6), height=7.5)
```

## Rain, dusk and lamps

A dim, wet scene is where the Blender render shows most, and it needs a few things the sunny look does not:

- `light_the_scene("rainy", ...)` gives an overcast sky (paler near the rooftops), weak cool daylight and mist.
  The warm light then comes from your own lamps: `lamp(...)` for street lamps and for the light inside a room.
- Make surfaces wet with `wet=0.5` to `0.9` on `mat_scan` (cobbles, pavement, roof): they turn darker and shinier and pick up the lamps.
- `puddle(...)` lays standing water on the ground; put one between the camera and the hero, and keep the camera 0.5 m or more above it, so the hero is mirrored in it.
- `rain(area=...)` fills the air with streaks; keep the area just bigger than what the cameras see.
- Call `flat_light(own=0.4, catch=0.5)` once, or the flat people glow like signs in the dark.
- Build a lit shop as a real room: a front wall made of pieces round the window opening, cream walls inside, things on shelves, a lamp in the room.
  A glowing flat panel in place of a window looks fake in both ways of drawing.
- To switch a light during the Short: `switch_lamp(room_lamp, 4.5, 170)` for the lamp, plus `appear(lit_bulb, 4.5)` and `vanish(dark_bulb, 4.5)` for the bulb you can see.
- Never lay one flat panel exactly on the face of another (a pane on its frame): the two flicker. Keep 5 mm between them.

A rainy street with mist renders at about 22 seconds a frame on the Apple M5 Mac.

## Quality levels

| Level | What it is | Use it for |
| --- | --- | --- |
| `draft` | Blender's fast engine | movement, timing, checking the story |
| `good` | real light paths, cleaned by the denoiser | test frames and the final |
| `best` | more samples, motion blur | a final when there is time to spare |

Measured on a Mac with an Apple M5 chip and 24 GB of memory (no separate graphics card), on the 10-second example at 1080x1920 with about 400,000 grass blades:

- test frames with real light, half size: about 3 seconds each;
- the whole Short as a half-size draft: about 2 minutes;
- the whole Short with real light, full size: about 50 minutes with a code-made background (10 seconds a frame), about 83 minutes with a realistic background of real-world assets (17 seconds a frame).

On a computer with no supported graphics card `good` falls back to the processor and is much slower; the first line of the output says "CPU only" when that happens.

## Rules that make it look right

- **People big.**
  A person should be at least a quarter of the frame's height in a wide shot, and fill it in a close-up.
  Small people in a big lawn is the most common mistake.
- **Sun from the side** (`sun_from` about 60 degrees off the camera's direction), so shapes and shadows show.
- **Bright and saturated**: `film="vivid"` and the "sunny" mood for this look.
  If everything looks blue and shadowless, the sky is winning over the sun.
- **Real blades of grass** near the camera, thinner far away, with a dark green ground under them.
- **Fill the world behind the story**: a house with windows, shutters and a porch, bushes, a tree, a fence, clouds, a neighbour's roof.
- **Faces tell the story.**
  Change the expression on every beat, blink every few seconds, and use `hop`, `lean` and the arms for big reactions.
- **Change the face on the key word**, through its blink, and add a mark (a sweat drop when the bad news lands).
  The brows carry most of the feeling.
- **Go to the close-up for the reaction**, with a longer lens (60 to 85) and a lower f-number so the background goes soft.
- **Almost no hard cuts.**
  Join places with a quick blend (`dissolve=0.2`), or fly the camera through a door, a window or a screen into the next place.
- **The camera never stops**: a fast eased push (`ease="out"`, about a quarter second) on each key word, a slow creep in between.
- **Light tells the mood**: warm while things go well; turn it cold with `switch_lamp` when the story turns.
- **At night, keep `flat_light(own=0.3)` or lower**: the night mood brightens everything, and a brighter face goes past white and loses its shading.
- **Vertical frame**: keep faces out of the top 10% and the bottom 25% (captions and buttons live there).
- **Your own people and stories.**
  Do not copy another channel's characters.

## What the checks tell you

`FAIL` lines stop the final render:

- the camera is inside or against something;
- a face in the picture is hidden behind something;
- two people overlap;
- a person stands inside a prop.

`warn` lines are for you to judge: a head at the edge of the picture, a back to the camera, nobody in the picture, nobody in focus.

## When a render fails

- **"GRAPHICS CARD ERROR, render stopped"**: run the same command once more.
  If it repeats, lower the grass (`per_m2`), remove haze, or use `draft`.
- Two known traps on Apple chips are already handled for you: the hardware ray tracer is switched off (it crashed at random with grass), and a lamp keyed to 0 watts is kept at 0.01 watts (the changing number of lamps crashed renders with haze).
  If you add lights with your own `bpy` code, never key their power to exactly 0.
- The very first real-light render on a computer can take two minutes to start while Blender prepares itself; later ones start in seconds.
- **A final stopped half way**: run it again with `--from <second>`; frames already rendered are kept.
- **Everything is too slow**: `--scale 50` for a preview; fewer grass blades; no haze.

## Two ways to draw the same Short

One `short.py` gives two videos.
Blender always builds and checks the scene (seconds, no window); the difference is who draws the frames.

| | Quick draw (`--fast`) | Blender render |
| --- | --- | --- |
| Who draws | a browser 3D engine (three.js) in a hidden browser | Blender, with real light paths |
| The 10-second example on an Apple M5 Mac | about a minute and a half, start to finish | about 83 minutes |
| Test frames | `--fast --stills 1.5,4` (about 20 seconds) | `--stills 1.5,4 --quality good` |
| The video | `--fast --final`, saved as `out/<name>-fast.mp4` | `--final --quality good` |

With real-world assets (the section above) the two look nearly the same at phone size.
What the Blender render still adds: softer and deeper shadows, a truly blurred background behind a close-up, thicker-looking grass, and window glass you can see through.
What the quick draw cannot do: haze in the air, light bouncing off the ground, motion blur.

How to choose, and what to tell the user:

- Start with the quick draw. Use it for every test frame and for the first full video.
- Offer the Blender render only when the user wants those last touches and can wait, and say the estimate first.
- Never promise that the two are identical; show both from the same moment if the user asks.

The quick draw needs, besides Blender: Node.js 22 or newer, and Chrome, Edge or Chromium (set `CHROME` to the program if it is somewhere unusual).
The first quick draw fetches three.js (free, about 20 MB) into this skill's `web/` folder; tell the user before it happens.
It opens no window and uses a throwaway browser profile, so the user's own browser is not touched.
If the output says the browser is drawing without the graphics card, it will be slow; say so.

## What this skill does not do yet

- No voice, music or captions.
  Add a finished sound file with `--audio voice.mp3`; make captions in your editor.
- Mouths open and close for speech; they do not form letters.
- Not yet tried on Windows or on a PC with an Nvidia or AMD card, for either way of drawing.
