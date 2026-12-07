---
name: blender-shorts
description: Make a vertical cartoon Short - flat hand-drawn people acting inside a painted-looking 3D world, with a camera that always zooms and captions swapped word by word. One scene file, drawn two ways - without Blender (a hidden browser, seconds per Short) or with Blender's light (about an hour for 9 seconds). Use when the user asks for a Short, a cartoon Short, a 3D cartoon, a "Blender look" or a film look for a short video. The user only answers questions; you set up the tools, write the scene, check test frames, fix them, and make the video at the end.
---

# Blender Shorts

You write one scene file, `scene.js`, and the same cartoon can be drawn two ways:

- **Without Blender** (suggested first): a hidden browser draws it, under half a minute from start to finished video for a 9-second Short.
- **With Blender**: Blender lights every picture with real light paths, about an hour for a 9-second Short; the lines, blur, glow and captions stay the same.
  The user never opens Blender.

The look: smooth dark-brown lines on everything, flat painted colours, glow, haze and depth blur, flat people who act, a camera that always zooms.
It is the same drawing both ways; Blender adds real shadows and a moodier light, and indoors it comes out a little darker.
Say so honestly when the user asks which to pick.

Only if the user asks for real-world materials (scanned walls, real grass, a photographed sky) or a wide video, use the other kit described in [real-materials.md](real-materials.md).

## Start here: ask, then set up

The user only answers questions.
Never ask them to install, download, open or type anything; you do all of that.

1. **Ask these in one message**, in plain words, each with a suggestion they can accept by saying "you pick":
   - What happens in the Short? Who is in it, what do they want, what goes wrong, how does it end? (Or: "Want me to make one up?")
   - Where does it happen? (A sunny street, a rainy night, a room, a shop...)
   - Length: 5, 10 or 20 seconds? (Suggest 10 for the first one; at 5 seconds, three shots are enough.)
   - Without Blender (ready in seconds), with Blender (about an hour for 9 seconds), or both to compare? (Suggest without.)
2. **Then run the one-time setup yourself**:
   macOS and Linux `sh <this folder>/setup.sh`, Windows `powershell -ExecutionPolicy Bypass -File <this folder>\setup.ps1`.
   If they chose "without Blender", add `--no-blender` (Windows: `-NoBlender`), so Blender is not downloaded for nothing; run setup again without it if they want Blender later.
   It looks for each tool first (Blender, ffmpeg, Node.js, a browser) and uses the ones the computer already has.
   Only the missing ones are downloaded, from their official sources, into this skill's `tools/` folder, with no admin password.
   On a computer with none of them that is about 600 MB, once (about 200 MB without Blender), and takes 1.5 GB on the disk; tell the user in one line when it has to download Blender, so a long wait does not surprise them.
   The list it prints at the end says which tools were already there.
   It ends with `READY` and the Python to use: if `python3` does not work on this computer, run `run.py` with that Python instead of `python3` in every command below.
   If setup fails, read its last lines, fix the cause (usually the internet connection) and run it again; only tell the user if it fails twice.
3. **Read their answers back as a story in three or four lines** and get a yes before any code (step 1 of the order of work below).
   After that, ask only when there is a real choice to make: show test frames and ask "keep this, or change something?"

Setup covers Macs with Apple chips (Blender 5.3), Intel Macs (Blender 4.5, the last version for them), Windows and Linux on ordinary PCs.
The skill was built and tested on a Mac with an Apple M5 chip and Blender 5.3.

## Making the Short

### The order of work

1. **Story first**, three or four lines, agreed with the user (as above).
   Strange act or contradiction in the first second; the explanation held back; end on the payoff.
2. **Shot list**: a new framing every 1.3 to 2 seconds (four to six for a 10-second Short), each with what happens, who acts and the key word.
3. **Write `scene.js`** in its own folder, from the pattern below; copy `cartoon/examples/milk-shop.js` for a full, working Short.
4. **Test frames**: `python3 run.py cartoon my-short/scene.js --stills 0.5,2.1,3.9` (one picture per moment, in `my-short/out/`, in under a second; each round clears the last round's stills).
   `run.py` is the file in this skill's folder; the scene path is read from the folder you run the command in, so an absolute path is safest.
   Take one in the middle of every shot and one inside each cross-fade; look at them full size, faces up close.
   Fix the worst thing, then again; this is where the quality comes from.
5. **The video**: `python3 run.py cartoon my-short/scene.js --video` writes `my-short/out/scene.mp4`.
   Cut frames from it at 6 to 10 a second and check the motion: the zooms, the walks, the faces, the fades.
   Stills cannot show you movement.
6. **With Blender**, only if the user wants it, and only once the version without Blender is right: the same commands with `--blender`.
   - First show the user pictures from the finished version without Blender and ask "keep this, or change something before the long Blender run?"
   - Then one or two test frames: `python3 run.py cartoon my-short/scene.js --blender --stills 2.1` (15 to 35 seconds each, `my-short/out/scene-blender.png`).
     Put them next to the same moments without Blender and fix anything burnt out or too dark.
   - Tell the user the wait before you start, and to keep the computer awake: 7 to 8 minutes for each second of video on an Apple M5 Mac; an older computer can take several times longer.
     Do not work it out from the test frames, which are slower than the long run.
   - Then the video: `python3 run.py cartoon my-short/scene.js --blender --video`, run in the background (`my-short/out/scene-blender.mp4`, and `scene-side-by-side.mp4` with Blender on the left).
     It prints the time left.
     If it stops, run the same command again and it goes on where it was.
   - To change something afterwards, edit `scene.js` and run the same command: only the pictures that changed are lit again.
     Captions, blur and glow are free to change; moving one shot costs that shot; changing the set or a light costs everything.
   - The light is kept in `my-short/out/light/` (250 to 350 MB for each second of video); when the user is happy with the Short, offer to delete it and `light-test/`.
   - Two things Blender treats differently, both visible in the test frames:
     **walls block the sun.** In a closed room the wall behind the camera puts everything in the dark: leave it out, keep it low, or light the room with lamps inside it.
     **Two boxes that overlap at exactly the same depth** get black patches (the crossing bars of a window): make one a few millimetres thinner.

### The pattern for `scene.js`

```js
import {makeLook} from '/cartoon/look.js';          // always this path

// the mood: background and haze colour, how hazy, brightness, glow; 'focus' is a starting value (shots set their own)
const L = makeLook({bg: '#e9dcc4', fog: '#eadbc0', fogDensity: 0.012, exposure: 0.92, bloom: [0.28, 0.45, 0.95]});
const {THREE, scene, camera, tex, line, brush, paint, add, box, mix, smooth} = L;

// the set: boxes and three.js shapes, painted flat; lines on every edge are drawn for you (brown, smooth)
const wall = paint({color: '#efe2c8'});
const floorTex = tex(1024, 1024, (g, w, h) => {                       // a painted texture: a canvas you draw on
  g.fillStyle = '#9fbca5'; g.fillRect(0, 0, w, h);
  for (let i = 0; i <= 8; i++) { line(g, i * w / 8, 0, i * w / 8, h, 4); line(g, 0, i * h / 8, w, i * h / 8, 4); }
}, [4, 6]);
add(new THREE.PlaneGeometry(10, 16), paint({map: floorTex}), [0, 0, -2], [-Math.PI / 2, 0, 0], false);
box(8, 3, 0.2, wall, [0, 1.5, -6.6]);                                  // box(width, height, depth, material, [x, y, z])
scene.add(new THREE.HemisphereLight('#fff3df', '#8a7a64', 1.0));        // soft light all round
const sun = new THREE.DirectionalLight('#ffe7c2', 1.2); sun.position.set(2.5, 5, 4); sun.castShadow = true; scene.add(sun);

// the people: their looks once; poses per shot with L.act
const ann = L.person({seed: 4, hair: '#2b211c', top: '#ec7a2e', topShade: '#c55a1c', hat: false, apron: null,
                      buttons: false, zip: true, face: 'smirk', holding: 'none'}, [0, 0, 0]);

L.play({
  seconds: 4,
  captions: [[0.1, 0.9, 'Ever noticed'], [0.9, 2.0, 'this?'], [2.1, 4.0, 'Nobody does.']],
  shots: [
    {from: 0, to: 2, zoom: {punches: [[0, 0.22], [0.9, 0.15]]}, focusOn: () => ann.position.toArray(),
     camera(t, k) {                                                     // k runs 0 to 1 through the shot
       camera.position.set(...mix([0.1, 1.2, 2.6], [0.1, 1.2, 2.4], smooth(k))); camera.lookAt(0, 1.05, 0);
       L.face(ann);                                                     // turn her to this camera (once per shot)
       L.act(ann, {lean: 3 + 5 * k, tilt: 6 * k, blink: t > 1.0 && t < 1.07});
     }},
    {from: 2, to: 4, zoom: {start: 1.5, punches: [[1.9, -0.45, 0.6]]}, focusOn: () => ann.position.toArray(),
     camera(t, k) {                                                     // a pull-back reveal
       camera.position.set(1.4, 1.3, 2.2); camera.lookAt(0, 1.0, 0);
       L.face(ann);
       L.act(ann, {face: 'happy', wave: 30 + 14 * Math.sin(t * 17)});
     }},
  ],
  world(t) {},                                                          // things that always move: signs, dust, water
});
```

### What you can use

- `makeLook({...})`: `bg`, `fog`, `fogDensity`, `exposure`, `bloom: [strength, radius, threshold]`, `blur` (depth blur strength, 6 to 7), `focus` (a starting value), `fov` (50), `lineWidth` (2.6), `seed`.
  It also returns `rnd()` (a repeatable random number), `shade(colour, k)` (a slightly varied shade), `INK` (the line colour), `setFocus(metres)`, `redraw(person, canvas => {...})` (paint a person yourself) and the layers `PEOPLE` and `AIR` (anything on `AIR` gets no outlines).
- The set: `add(geometry, material, [x, y, z], [rotX, rotY, rotZ], castShadow)`, `box(w, h, d, material, [x, y, z], roundness, [rot])`, any three.js geometry and light.
  `paint({color, map, roughness, metalness, emissive, emissiveIntensity})` is flat paint that still takes the light.
  `tex(w, h, (g, w, h) => {...}, [repeatX, repeatY])` paints a texture on a canvas; inside it, `line(g, x1, y1, x2, y2, width, colour)` draws a smooth brush-pen line (brown unless you give a colour) and `brush(g, w, h, colour, count, size, alpha)` adds soft painted variation.
  For glowing things (windows, lamps) use `new THREE.MeshBasicMaterial({map or color, toneMapped: false})` and turn the colour up a little (`m.color.multiplyScalar(1.2)`): bright parts glow by themselves.
  A screen with a white or light background is the exception: keep its colour at 0.85 to 1, or it burns out to plain white.
  `L.rain({count, from: [x, y, z], to: [x, y, z], length, speed, colour, opacity})` fills a box with falling streaks that move by themselves; keep the box around what the camera sees.
  Wet ground: `L.wet(material, height, {puddles, size, shine, ripple})` makes a level surface mirror the scene, as if it had rained; call it once for each ground material, with the height of its top.
  `L.dust(count, [x, y, z], [x, y, z], colour, size, opacity)` adds floating specks between two corners (their size is in metres, so keep them away from a close camera); move them in `world(t)`.
- People: `L.person(looks, [x, groundY, z], height = 1.74, glow = 0.24)`.
  Looks (all optional): `seed`, `hair`, `top` and `topShade` (the clothes and their shadow side), `apron` and `apronShade` (or `null`), `flour`, `buttons`, `zip`, `tie` (a colour), `collar` (a colour), `hat` (`true` gives a baker's hat), `face`, `holding` (`'none'`, `'phone'` with `screen` for its colour, `'basket'` or `'pin'`).
  Faces: `'smirk'` (calm, knows something), `'happy'` (eyes shut, big grin), `'tired'`, `'shock'` (white ring eyes, round mouth), `'down'` (eyes on something below, like a phone), `'angry'`.
  The person's canvas is 1400 x 2100 drawing units for a 1.74 m figure (about 0.87 mm a unit), the figure standing in its middle; the top of the head is only about 1.27 m up, so size chairs, tables and doors to that; the drawing code is in `cartoon/person.js` if you need a prop of your own (import `drawPerson` from `/cartoon/person.js` and paint over it with `redraw`).
  Glow: about 0.25 in daylight, 0.4 at night, so the white face reads without burning out.
- Poses, per frame, with `L.act(person, {...})`: `face`, `blink: true` (two or three frames, to swap a face), `lean` (degrees, the whole figure tips over its feet), `tilt` (degrees, the head on the neck), `bob` (drawing units, negative is up), `walk` (a phase in radians: use `t * 9.5` and `bob: -Math.abs(Math.sin(t * 9.5)) * 16`), `wave` (degrees from straight up: `30 + 14 * Math.sin(t * 17)`; only when the right hand is free, `holding: 'none'`), `reach: [x, y, z]` and `reachL: [x, y, z]` (the right or left hand goes to that place in the world, up to about half a metre from the shoulder: give it the edge of the lid, the door handle or the cup, and move that thing with the hand), `armL` (drawing units the free left hand moves sideways; negative is outward, about -90 holds it clear of the body).
  A value left `undefined` keeps the person's own look.
- `const me = L.hands()` gives you two hands for a shot through someone's eyes: call `me.hold([x, y, z], [x, y, z])` in that shot's `camera()`, after placing the camera; they are hidden in every other shot.
- `L.face(person)` turns a person to the camera; call it in each shot's `camera()`, so nobody spins during a fly-past.
- `L.play({seconds, fps, fade, shots, captions, world})`: shots are `{from, to, camera(t, k), zoom: {start, creep, punches: [[time, amount, over]]}, focusOn(t)}`; every shot creeps in by 0.18 unless `creep` says otherwise, and each punch adds a quick push-in (a negative amount pulls back).
  `focusOn(t)` returns the `[x, y, z]` to keep sharp at time `t`, so focus can move to something passing by.
  The last `fade` seconds (0.2) of each shot cross-fade into the next; `fade: 0` on a shot makes a hard cut.
  Captions are `[from, to, 'one to three words']`, white with a dark outline, 70% of the way down.
- Helpers: `mix(a, b, k)` between two `[x, y, z]`, `smooth(k)` and `ease(k)` for gentle starts and stops, `at(t, a, b)` for 0 to 1 between two times.

### Rules that make it look right

- **People act in every shot**: lean in, tip the head, walk, wave, and a new face on the key word (through a blink).
  A person who stands still looks like a sticker.
- **One clear action per shot, slow enough to read**: a hand, a lean or a head turn takes 0.3 to 0.5 seconds (`smooth(at(t, 0.5, 0.9))`), then holds.
  Never jump a pose from one value to another in a single frame, and never repeat an action to fill a shot: "he keeps checking his phone" is one slow lift and a long look, not four quick ones.
  Only a face changes at once, hidden by a blink.
- **The camera always zooms**: open each shot with a punch-in in its first quarter second (or a pull-back reveal), keep creeping, and punch in again on the key word.
- **A new framing every 1.3 to 2 seconds**, joined by the 0.2 s cross-fades; turn the camera round, go close on a face, then wide on the place.
- **Aim at faces**: at the default height a face sits about 1.07 m above the ground; a lean of 10 degrees moves the head about 19 cm sideways, so aim where the head ends up.
- **Keep the subject near the middle of the frame**: every zoom pushes toward the centre, so a face near the edge gets cut off by the end of the shot.
- **Busy sets**: fill shelves and walls with props, signs, price tags and one joke prop with words on it; empty sets look cheap.
- **One colour key and one accent**: warm daylight with one cool light, or blue night with one warm lamp.
- **Something always moves** in `world(t)`: a sign sways, dust drifts, an arrow bounces.
- The lines, blur, glow and captions are drawn for you; do not add outlines of your own.
  The exception is paper-thin things (posters, notes, tape), whose outline comes out dashed: use a flat plane and paint its border on.
- **Two shots in a row must look different** (closer, another side, another place): a cross-fade between two similar framings shows everything double; use a hard cut there.
- Camera 1 to 3 metres from the people for faces; further back (5 to 8 m) for something big passing, like a bus.
  A camera inside a box or an open shape (a shelf, a wall, an umbrella) sees it from inside, so check stills.
- **A point-of-view shot** (through someone's eyes) puts the camera inside their cut-out: move that person out of the way for the shot, and put them back in the next one (each shot sets the positions it needs).
- **Lights near people burn faces to white**: keep point lights (a headlight, a lamp) away from faces or below about 2; the face's own glow already lights it.
- **Fast movers** (a passing bus, a ball) have no motion blur: slow them down, or cut away before they fill the frame.

### Limits

- Six faces and a blink; people are always drawn from the front (no side or back views); props in hand are a phone, a basket and a rolling pin (others: paint them with `redraw`, or place a 3D object beside the hand).
- No motion blur.
- No voice or music: add the finished sound in an editor; time the captions to the voice by hand.
- Tested on a Mac with an Apple M5 and Chrome; not yet on Windows or Linux.
