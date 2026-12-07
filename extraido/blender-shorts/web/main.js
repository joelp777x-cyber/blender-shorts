// The quick draw: the Short's own shapes, people, movement and cameras (handed over by Blender as scene.glb
// and scene.json), drawn by three.js in a browser. Everything a browser 3D engine normally offers is on:
// a sun with a shadow map, sky light, 4x edge smoothing, a painted-on background blur.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
import {Reflector} from 'three/addons/objects/Reflector.js';

const info = await (await fetch('./scene/scene.json')).json();
const W = info.width, H = info.height;

const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();

// ---- sky: the same sky photo as the Blender version, as the backdrop and as soft light from all round ----
// (a browser engine cannot cast shadows from a photo, so the sun below is still a separate lamp)
const b2t = (x, y, z) => new THREE.Vector3(x, z, -y);          // Blender (z up) -> three (y up)
const rad = d => d * Math.PI / 180;
if (info.sun.photo) {
  const sky = await new HDRLoader().loadAsync('./scene/' + info.sun.photo);
  sky.mapping = THREE.EquirectangularReflectionMapping;
  scene.background = sky;
  scene.environment = sky;
  // Unturned, three.js puts the photo's sun at this angle round the upright axis; turn it to where the Short's sun is.
  const want = b2t(Math.sin(rad(info.sun.sun_from)), Math.cos(rad(info.sun.sun_from)), 0);
  const photoAngle = rad(info.sun.photo_turn), wantAngle = Math.atan2(want.z, want.x);
  const turn = (window.SKY_SIGN || 1) * (photoAngle - wantAngle);
  scene.backgroundRotation.y = turn;
  scene.environmentRotation.y = turn;
  scene.backgroundIntensity = 1.0;
  // A browser engine cannot cast shadows from a photo. Left at full strength the photo's own sun lights everything
  // evenly and no shadow shows, so the photo gives only the soft sky light and the lamp below gives the sun.
  scene.environmentIntensity = 0.32;
  renderer.toneMappingExposure = Math.pow(2, info.sun.photo_exposure || 0);
}

if (!info.sun.photo && info.sun.sky_colour) {      // a flat sky (rain, night): one colour behind everything
  scene.background = new THREE.Color(info.sun.sky_colour).multiplyScalar(info.sun.sky_strength ?? 1);
  renderer.toneMappingExposure = Math.pow(2, info.sun.exposure || 0);
}
if (info.sun.sky_top) {                             // an overcast sky: paler near the rooftops, darker overhead
  const dome = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 24), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    // mist between the camera and the sky lifts it: Blender's haze does this by itself, here it is a factor
    uniforms: {low: {value: new THREE.Color(info.sun.sky_low).multiplyScalar((info.sun.sky_strength ?? 1) * (1 + 120 * (info.sun.haze || 0)))},
               top: {value: new THREE.Color(info.sun.sky_top).multiplyScalar((info.sun.sky_strength ?? 1) * (1 + 120 * (info.sun.haze || 0)))}, span: {value: info.sun.sky_span ?? 0.55}},
    vertexShader: 'varying vec3 vDir; void main() { vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec3 vDir; uniform vec3 low; uniform vec3 top; uniform float span; void main() { gl_FragColor = vec4(mix(low, top, clamp(normalize(vDir).y / span, 0.0, 1.0)), 1.0); }'}));
  dome.name = 'sky dome';
  dome.renderOrder = -10;
  scene.add(dome);
}
const hazy = (info.sun.haze || 0) > 0;
if (hazy) {                                         // air you can see: a browser engine has distance fog for that
  const mist = new THREE.Color(info.sun.sky_colour || '#cfd8dc').multiplyScalar(info.sun.sky_strength ?? 1);
  scene.fog = new THREE.FogExp2(mist, info.sun.haze * 1.6);
}

// ---- light: the sun (with a shadow map) and light from the sky ----
const sunFrom = b2t(Math.sin(rad(info.sun.sun_from)) * Math.cos(rad(info.sun.height)),
                    Math.cos(rad(info.sun.sun_from)) * Math.cos(rad(info.sun.height)),
                    Math.sin(rad(info.sun.height)));
const sun = new THREE.DirectionalLight(info.sun.colour, info.sun.photo ? 4.2 : 4.6 * (info.sun.power ?? 5) / 5);
sun.position.copy(sunFrom.clone().multiplyScalar(60));
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, {left: -22, right: 22, top: 22, bottom: -22, near: 1, far: 160});
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.radius = 3;
scene.add(sun, sun.target);
if (!info.sun.photo) {
  if (info.sun.sky_colour) scene.add(new THREE.HemisphereLight(info.sun.sky_colour, '#3a444a', 3.8 * (info.sun.sky_strength ?? 1)));
  else scene.add(new THREE.HemisphereLight('#cfe0ff', '#7d8a70', 0.95));
}
// ---- lamps: every lamp of the Short, as a point light (the nearest few cast shadows) ----
const LAMP_SCALE = 0.05;                              // Blender watts -> this engine's light units, matched by eye
const keyedLamps = [];
(info.lamps || []).forEach((l, i) => {
  const light = new THREE.PointLight(l.colour, l.power * LAMP_SCALE, 0, 2);
  light.position.copy(b2t(l.at[0], l.at[1], l.at[2]));
  if (l.keys) keyedLamps.push([light, l.keys]);     // a lamp that is switched during the Short
  if (i < 6) { light.castShadow = true; light.shadow.mapSize.set(2048, 2048); light.shadow.bias = -0.004; light.shadow.normalBias = 0.05; light.shadow.radius = 4; }
  scene.add(light);
});

// ---- materials ----
function brickMaterial(colour, mortar, brick) {
  const m = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.7});
  m.onBeforeCompile = shader => {
    shader.uniforms.uBrick = {value: new THREE.Color(colour)};
    shader.uniforms.uMortar = {value: new THREE.Color(mortar)};
    shader.uniforms.uSize = {value: new THREE.Vector2(brick[0], brick[1])};
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vKitPos;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvKitPos = (modelMatrix * vec4(position, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vKitPos;\nuniform vec3 uBrick; uniform vec3 uMortar; uniform vec2 uSize;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        {
          float across = vKitPos.x - vKitPos.z;
          float row = floor(vKitPos.y / uSize.y);
          float u = fract((across + mod(row, 2.0) * uSize.x * 0.5) / uSize.x);
          float v = fract(vKitPos.y / uSize.y);
          float gapU = 0.012 / uSize.x, gapV = 0.012 / uSize.y;
          float isBrick = step(gapU, u) * step(gapV, v);
          float shade = mix(0.72, 1.0, step(0.5, fract(sin(row * 12.9898 + floor((across + mod(row, 2.0) * uSize.x * 0.5) / uSize.x) * 78.233) * 43758.5453)));
          diffuseColor.rgb = mix(uMortar, uBrick * shade, isBrick);
        }`);
  };
  return m;
}

const made = new Map();
function restyle(mesh) {
  const old = mesh.material;
  const data = old.userData || {};
  if (made.has(old.uuid)) { mesh.material = made.get(old.uuid); }
  else {
    let m = old;
    const col = c => Array.isArray(c) ? new THREE.Color().setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace) : new THREE.Color(c);
    if (data.kit_kind === 'flat') {
      const shaded = !!data.kit_shaded && !!mesh.geometry.attributes.color;   // its own soft shading, in a colour layer
      if ((data.kit_own ?? 0.8) >= 0.75) m = new THREE.MeshBasicMaterial({color: col(data.kit_colour), side: THREE.DoubleSide, vertexColors: shaded});
      else {
        m = new THREE.MeshStandardMaterial({color: col(data.kit_colour).multiplyScalar(data.kit_catch ?? 0.35), roughness: 1, metalness: 0,
          emissive: col(data.kit_colour), emissiveIntensity: data.kit_own, side: THREE.DoubleSide, vertexColors: shaded});   // dim scenes: lamps show on the people
        if (shaded) m.onBeforeCompile = shader => {    // the shading darkens the glow as well as the lit part
          shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance *= vColor.rgb;');
        };
      }
    } else if (data.kit_kind === 'bricks') {
      m = brickMaterial(data.kit_colour, data.kit_mortar, data.kit_brick);
    } else if (data.kit_kind === 'plain') {
      m = new THREE.MeshStandardMaterial({color: col(data.kit_colour), roughness: old.roughness ?? 0.6, metalness: old.metalness ?? 0,
        emissive: old.emissive ?? new THREE.Color(0), emissiveIntensity: old.emissiveIntensity ?? 1});
      if (old.emissive && (old.emissive.r + old.emissive.g + old.emissive.b) > 0) {
        m.emissive = old.emissive.clone(); m.emissiveIntensity = Math.max(0.55, data.kit_glow ?? 0.55);
      }
    } else if (data.kit_kind === 'water') {    // standing water: dark and mirror-smooth
      m = new THREE.MeshStandardMaterial({color: col(data.kit_colour), roughness: 0.02, metalness: 0, transparent: true, opacity: 0.82, envMapIntensity: 1.5});
    } else if (data.kit_kind === 'rain') {
      m = new THREE.MeshBasicMaterial({color: col(data.kit_colour), transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false, fog: false});
    }
    if (data.kit_kind === 'scan') {            // a scanned surface: lay it at its real size (the flat-map is in metres)
      for (const key of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) {
        const tex = m[key];
        if (tex) { tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(1 / data.kit_tile, 1 / data.kit_tile); tex.anisotropy = 8; }
      }
      if ((data.kit_rough_scale ?? 1) !== 1) m.roughness = (m.roughnessMap ? 1 : 0.6) * data.kit_rough_scale;   // wet surfaces
    }
    if (data.kit_kind === 'picture') {         // a picture: a lit screen shows its own colours, a print takes the room's light
      const map = old.map || old.emissiveMap;
      if (map) map.anisotropy = 8;
      const glow = data.kit_glow ?? 0;
      m = glow > 0 ? new THREE.MeshBasicMaterial({map, color: new THREE.Color(glow, glow, glow)}) : new THREE.MeshStandardMaterial({map, roughness: 0.4});
    }
    if (data.kit_kind === 'glass') {           // window glass: a dark, mirror-smooth pane that reflects the sky photo
      m = new THREE.MeshStandardMaterial({color: '#0d141c', roughness: 0.04, metalness: 0.0, envMapIntensity: 1.6});
    }
    if (!data.kit_kind && (m.alphaMap || m.transparent || m.alphaTest > 0)) {   // leaves: cut-out, seen from both sides
      m.transparent = false; m.alphaTest = 0.5; m.side = THREE.DoubleSide;
    }
    m.userData = data;
    made.set(old.uuid, m);
    mesh.material = m;
  }
  const flat = data.kit_kind === 'flat';
  const cloud = mesh.name.startsWith('cloud');
  const thin = data.kit_kind === 'rain' || data.kit_kind === 'water';
  mesh.castShadow = !cloud && !thin;
  const mirrorSmooth = (mesh.material.roughness ?? 1) <= 0.05;   // a coarse lamp shadow shows as blocks in a mirror-smooth pane
  mesh.receiveShadow = !flat && !cloud && data.kit_kind !== 'rain' && !mirrorSmooth;
}

// ---- the scene from the shared file ----
const gltf = await new GLTFLoader().loadAsync('./scene/scene.glb');
scene.add(gltf.scene);
gltf.scene.traverse(o => { if (o.isMesh) restyle(o); });
// Standing water gets what a browser engine has for mirrors: the scene drawn a second time, upside down,
// from under the water (a planar reflection). It only works for flat, level surfaces.
const MIRROR = Reflector.ReflectorShader;
const mirrorShader = {name: 'KitWater', uniforms: MIRROR.uniforms, vertexShader: MIRROR.vertexShader,
  fragmentShader: MIRROR.fragmentShader.replace(/void main\(\) \{[\s\S]*$/, `void main() {
      vec4 base = texture2DProj( tDiffuse, vUv );
      gl_FragColor = vec4( base.rgb * color, 1.0 );
    }`)};
const waters = [];
gltf.scene.traverse(o => { if (o.isMesh && o.material.userData.kit_kind === 'water') waters.push(o); });
for (const pool of waters) {
  const flatUp = pool.geometry.clone().rotateX(Math.PI / 2);        // the mirror add-on wants its surface to face +z
  const mirror = new Reflector(flatUp, {textureWidth: W, textureHeight: H, clipBias: 0.003, multisample: 4, color: 0xb8c0c4, shader: mirrorShader});
  mirror.rotation.x = -Math.PI / 2;
  mirror.name = pool.name + ' mirror';
  pool.add(mirror);
  pool.material = new THREE.MeshBasicMaterial({visible: false});
}
const mixer = new THREE.AnimationMixer(gltf.scene);
gltf.animations.forEach(clip => mixer.clipAction(clip).play());
// The file's clock starts at the first frame's own time (frame 1 = 1/30 s), not at zero.
const clipStart = Math.min(...gltf.animations.flatMap(clip => clip.tracks.map(t => t.times[0])));
const clipEnd = Math.max(...gltf.animations.map(clip => clip.duration));  // the last frame sits exactly on the end, where a looping clip wraps to its start
console.warn('animation starts at', clipStart, 's');
const cameras = {};
gltf.scene.traverse(o => { if (o.isCamera) cameras[o.parent && !o.name ? o.parent.name : o.name] = o; });
gltf.scene.traverse(o => { if (o.isCamera && o.parent) cameras[o.parent.name] = o; });

// ---- grass: the same lawns, real blades, built here ----
function mulberry(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
for (const lawn of info.lawns) {
  const rnd = mulberry(lawn.seed * 7919);
  const [x0, y0, x1, y1] = lawn.area;
  const want = Math.floor((x1 - x0) * (y1 - y0) * lawn.per_m2);
  const bladeWidth = lawn.blade ?? 0.011, patchy = lawn.patchy ?? 0, dryShare = lawn.dry ?? 0.08;
  const pos = new Float32Array(want * 15), colr = new Float32Array(want * 15), idx = new Uint32Array(want * 9);
  const light = new THREE.Color(lawn.colour), dark = new THREE.Color(lawn.shade);
  let n = 0;
  for (let i = 0; i < want; i++) {
    const px = x0 + rnd() * (x1 - x0), py = y0 + rnd() * (y1 - y0);
    if (lawn.holes.some(h => px > h[0] && px < h[2] && py > h[1] && py < h[3])) continue;
    const wave = (Math.sin(px * 1.3 + 0.7 * lawn.seed) * Math.cos(py * 0.9 + 1.9) + Math.sin(px * 0.37 + py * 0.53 + lawn.seed) + 0.6 * Math.sin(px * 3.1 - py * 2.3)) / 2.6;
    const lush = 1 + patchy * 0.45 * wave;
    const yaw = rnd() * Math.PI * 2, tall = lawn.height * (0.5 + 0.9 * rnd()) * lush, wide = bladeWidth * (0.7 + 0.6 * rnd());
    const lean = tall * (0.15 + 0.6 * rnd()), way = rnd() * Math.PI * 2;
    const dx = Math.cos(yaw) * wide / 2, dy = Math.sin(yaw) * wide / 2, lx = Math.cos(way) * lean, ly = Math.sin(way) * lean;
    const tint = (0.7 + 0.55 * rnd()) * (1 + patchy * 0.3 * wave), isDry = rnd() < dryShare;
    let tr = light.r * tint, tg = light.g * tint, tb = light.b * tint;
    if (isDry) { tr *= 1.55; tg *= 1.15; tb *= 0.55; }
    const mr = dark.r * 0.45 + tr * 0.55, mg = dark.g * 0.45 + tg * 0.55, mb = dark.b * 0.45 + tb * 0.55;
    const pts = [[px - dx, py - dy, 0, dark.r, dark.g, dark.b], [px + dx, py + dy, 0, dark.r, dark.g, dark.b],
                 [px - dx * 0.7 + lx * 0.35, py - dy * 0.7 + ly * 0.35, tall * 0.55, mr, mg, mb], [px + dx * 0.7 + lx * 0.35, py + dy * 0.7 + ly * 0.35, tall * 0.55, mr, mg, mb],
                 [px + lx, py + ly, tall, tr, tg, tb]];
    for (let k = 0; k < 5; k++) { const o = (n * 5 + k) * 3, p = pts[k]; pos[o] = p[0]; pos[o + 1] = p[2]; pos[o + 2] = -p[1]; colr[o] = p[3]; colr[o + 1] = p[4]; colr[o + 2] = p[5]; }
    const base = n * 5; idx.set([base, base + 1, base + 3, base, base + 3, base + 2, base + 2, base + 3, base + 4], n * 9); n++;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos.subarray(0, n * 15), 3));
  geo.setAttribute('color', new THREE.BufferAttribute(colr.subarray(0, n * 15), 3));
  geo.setIndex(new THREE.BufferAttribute(idx.subarray(0, n * 9), 1));
  geo.computeVertexNormals();
  const blades = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.55, side: THREE.DoubleSide}));
  blades.receiveShadow = true;
  scene.add(blades);
}

// ---- cameras, blur and drawing a frame ----
const targets = {};
gltf.scene.traverse(o => { targets[o.name] = o; });
const clean = s => s.replace(/[^A-Za-z0-9_]/g, '_');     // the loader tidies names this way
const find = name => targets[name] || targets[clean(name)] || targets[name.replace(/ /g, '_')];

// The sun's shadow map covers 44 m: centre it on what the cameras look at.
{
  mixer.setTime(clipStart);
  scene.updateMatrixWorld(true);
  const centre = new THREE.Vector3(), spot = new THREE.Vector3();
  const looked = info.shots.map(s => s.focus && find(s.focus)).filter(Boolean);
  for (const o of looked) centre.add(o.getWorldPosition(spot));
  if (looked.length) centre.divideScalar(looked.length);
  centre.y = 0;
  sun.target.position.copy(centre);
  sun.position.copy(centre).add(sunFrom.clone().multiplyScalar(60));
}

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {samples: 4, type: THREE.HalfFloatType}));
const renderPass = new RenderPass(scene, new THREE.PerspectiveCamera());
const bokeh = new BokehPass(scene, renderPass.camera, {focus: 5, aperture: 0.0002, maxblur: 0.006});
composer.addPass(renderPass);
composer.addPass(bokeh);
if (hazy) composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.12, 0.4, 1.2));   // glow round lamps and lit windows
composer.addPass(new OutputPass());

// The finished picture: a plain canvas, so two shots can be mixed during a cross-fade.
const frameCanvas = document.createElement('canvas');
frameCanvas.id = 'frame'; frameCanvas.width = W; frameCanvas.height = H; frameCanvas.style.display = 'none';
document.body.appendChild(frameCanvas);
const frameDraw = frameCanvas.getContext('2d');

function draw(shot) {
  const cam = cameras[shot.camera] || cameras[clean(shot.camera)] || cameras[shot.camera.replace(/ /g, '_')];
  if (!cam) throw new Error('no camera ' + shot.camera + ' in ' + Object.keys(cameras).join(','));
  cam.aspect = W / H;
  // The same lens as the Blender camera: Blender's 36 mm sensor spans the longer side of the frame, and three.js
  // wants the vertical angle, so a widescreen frame (W > H) gets the shorter side's share of the sensor.
  const halfSensorTall = W > H ? 18 * H / W : 18;
  cam.fov = 2 * Math.atan(halfSensorTall / shot.lens) * 180 / Math.PI;
  // A tight depth range, or the flat drawing layers flicker into each other; a close-up camera (near=) sees nearer.
  cam.near = shot.near || 0.3; cam.far = shot.near ? 60 : 600;
  cam.updateProjectionMatrix();
  renderPass.camera = cam;
  bokeh.camera = cam;
  const focus = shot.focus && find(shot.focus);
  const camPos = new THREE.Vector3(); cam.getWorldPosition(camPos);
  const focusPos = new THREE.Vector3(); (focus || gltf.scene).getWorldPosition(focusPos);
  bokeh.uniforms.focus.value = camPos.distanceTo(focusPos);
  // A painted blur gets halos when pushed, so it stays small; longer lens and lower f-number = a bit more.
  bokeh.uniforms.aperture.value = 0.00006 * (shot.lens / 35) * (4 / shot.fstop);
  bokeh.uniforms.nearClip.value = cam.near;
  bokeh.uniforms.farClip.value = cam.far;
  composer.render();
}

window.renderFrame = async frame => {
  mixer.setTime(Math.min(clipStart + (frame - 1) / info.fps, clipEnd - 1e-4));
  const now = (frame - 1) / info.fps;
  for (const [light, keys] of keyedLamps) {
    let watts = keys[0][1];
    for (let k = 0; k < keys.length; k++) {
      if (now >= keys[k][0]) watts = keys[k][1];
      else { const a = keys[k - 1] || keys[k]; const span = keys[k][0] - a[0]; watts = span > 0 ? a[1] + (keys[k][1] - a[1]) * (now - a[0]) / span : keys[k][1]; break; }
    }
    light.intensity = watts * LAMP_SCALE;
  }
  scene.updateMatrixWorld(true);
  const fade = (info.dissolves || []).find(d => frame >= d.first && frame <= d.last);
  if (fade) {                       // a cross-fade: the shot before, then the shot after on top at its strength
    draw(info.shots[fade.before]);
    frameDraw.globalAlpha = 1;
    frameDraw.drawImage(renderer.domElement, 0, 0, W, H);
    draw(info.shots[fade.after]);
    frameDraw.globalAlpha = (frame - fade.first + 0.5) / (fade.last - fade.first + 1);
    frameDraw.drawImage(renderer.domElement, 0, 0, W, H);
    frameDraw.globalAlpha = 1;
  } else {
    const shot = info.shots.find(s => frame >= s.start_frame && frame <= s.end_frame) || info.shots[info.shots.length - 1];
    draw(shot);
    frameDraw.globalAlpha = 1;
    frameDraw.drawImage(renderer.domElement, 0, 0, W, H);
  }
  return true;
};
window.READY = true;
