// «El soldado que siguió en la guerra 29 años» · 40 s · cortes secos
// Hecho real: Hiroo Onoda, isla de Lubang (Filipinas), 1945-1974. Japón se
// rindió en 1945, él no lo creyó, siguió escondido hasta que su antiguo
// comandante fue a darle la orden. Mató a unas 30 personas creyendo que había
// una guerra. Volvió a Japón en 1974, se mudó a Brasil y murió en 2014.
// Las caras y los gestos son inventados.
//
// Cuatro escenarios lejos unos de otros, para que la cámara nunca vea dos a la
// vez: la selva de Lubang (x≈0), Tokio 1974 (x≈42), la rendición en la costa
// (x≈-42) y la granja de Brasil (x≈84).
// Los subtítulos NO se dibujan aquí: mix.py los mide sobre la voz y los quema.

import {makeLook} from '/cartoon/look.js';

const L = makeLook({
  bg: '#9aa684', fog: '#8e9a78', fogDensity: 0.008, exposure: 0.98,
  bloom: [0.24, 0.45, 0.95], blur: 5.5, focus: 3.0, fov: 50, lineWidth: 2.6, seed: 11,
});
const {THREE, scene, camera, tex, line, brush, paint, add, box, rnd, at, mix, smooth} = L;

// ── la selva de Lubang (x≈0) ──────────────────────────────────────────────
const sueloSelvaTex = tex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#4a5230'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#55603a', 120, 52, 0.2);
  brush(g, w, h, '#3c4227', 90, 40, 0.18);
  for (let i = 0; i < 26; i++) line(g, 0, i * h / 26, w, i * h / 26, 1.4, '#404829');
}, [5, 5]);
add(new THREE.PlaneGeometry(26, 26), paint({map: sueloSelvaTex}), [0, 0, -4], [-Math.PI / 2, 0, 0], false);

const cieloSelva = tex(1024, 640, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, '#66745a'); grd.addColorStop(0.55, '#8b9870'); grd.addColorStop(1, '#aeb389');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#c2cba2', 50, 60, 0.1);
}, [2, 1]);
add(new THREE.PlaneGeometry(30, 16), new THREE.MeshBasicMaterial({map: cieloSelva, toneMapped: false}),
  [0, 8, -14], [0, 0, 0], false);

// árboles: el tronco redondo y la copa de varias bolitas aplastadas, para que
// nada de la selva sea una caja
const hoja = paint({color: '#2f4227', flatShading: true});
const hojaOscura = paint({color: '#22301d', flatShading: true});
const hojaClara = paint({color: '#405530', flatShading: true});
const tronco = paint({color: '#4a3527', flatShading: true});
const boli = (x, y, z, r, mat, chata = 0.78) => {
  const m = add(new THREE.IcosahedronGeometry(r, 1), mat, [x, y, z]);
  m.scale.y = chata;
  m.rotation.set(rnd() * 0.4, rnd() * 3.14, rnd() * 0.4);
  return m;
};
function arbol(x, z, alto, radio) {
  const t = add(new THREE.CylinderGeometry(radio * 0.08, radio * 0.15, alto, 9), tronco,
    [x, alto / 2, z], [0, 0, (rnd() - 0.5) * 0.12]);
  t.castShadow = true;
  for (const [dx, dy, dz, r, mat] of [[0, 0.04, 0, 1, hoja], [-0.5, -0.24, 0.24, 0.62, hojaOscura],
    [0.48, -0.18, -0.2, 0.7, hoja], [0.06, 0.38, 0.06, 0.56, hojaClara], [-0.14, -0.42, -0.3, 0.5, hojaOscura]]) {
    boli(x + dx * radio, alto + radio * 0.1 + dy * radio, z + dz * radio, radio * r, mat, 0.72);
  }
}
for (const [tx, tz, th, tw] of [[-7.5, -8, 4.6, 2.4], [-4.2, -10, 5.4, 2.8], [0.6, -9.4, 4.2, 2.3],
  [4.4, -8.6, 5.0, 2.6], [7.6, -10, 4.4, 2.2], [-9.4, -4.6, 3.6, 1.9], [9.2, -4.2, 3.8, 2.0]]) {
  arbol(tx, tz, th, tw);
}
// el fondo: una pared de copas lejanas, para que arriba no quede el cielo liso
for (let i = 0; i < 15; i++) {
  const x = -13 + i * 1.85 + (rnd() - 0.5) * 0.9;
  boli(x, 3.2 + rnd() * 2.2, -12.4 - rnd() * 1.4, 1.5 + rnd() * 0.9, i % 3 ? hojaOscura : hoja, 0.7);
}
// una segunda fila más baja y más lejana: tapa el hueco claro que queda a la
// altura de los ojos
for (let i = 0; i < 13; i++) {
  const x = -12.5 + i * 2.1 + (rnd() - 0.5) * 0.9;
  boli(x, 1.5 + rnd() * 1.7, -13.2 - rnd() * 0.5, 1.5 + rnd() * 0.8, i % 2 ? hojaOscura : hoja, 0.85);
}
// helechos y matojos: manojos de bolitas bajas, a varias profundidades para
// que la selva no parezca un escenario vacío
const matojo = [hoja, hojaOscura, hojaClara, hoja];
for (const [fx, fz, fs, mi] of [[-2.6, -2.2, 0.9, 0], [2.4, -1.8, 0.8, 1], [-5.4, -3.4, 1.1, 2],
  [5.8, -3.0, 0.9, 3], [1.0, -4.6, 1.0, 0], [-1.4, -6.0, 0.8, 1], [-3.8, -1.2, 1.2, 2],
  [3.6, -5.4, 1.1, 3], [-6.8, -6.4, 1.3, 0], [7.2, -6.8, 1.2, 1], [0.2, -7.4, 0.9, 2],
  [-4.6, -7.8, 1.0, 3]]) {
  boli(fx, fs * 0.42, fz, fs * 0.62, matojo[mi], 0.66);
  boli(fx + fs * 0.44, fs * 0.3, fz - fs * 0.3, fs * 0.42, matojo[mi], 0.6);
}
// una mata grande, fuera de foco, en la esquina: da profundidad al plano
boli(-2.7, 1.05, 1.5, 1.15, hojaOscura, 0.62);

// lluvia y niebla de la isla
const lluvia = L.rain({count: 420, from: [-9, 0.3, -8], to: [9, 7, 1], length: 0.5, speed: 13,
  colour: '#dce8f2', opacity: 0.34});

// la choza de la que roba arroz
box(2.6, 1.9, 2.2, paint({color: '#6b5a3c'}), [-6.2, 0.95, -6.6], 0.05);
box(3.1, 0.22, 2.7, paint({color: '#4c4128'}), [-6.2, 2.0, -6.6], 0.05);
box(0.9, 1.3, 0.1, paint({color: '#2f2a1c'}), [-6.2, 0.65, -5.5], 0.02);

// ── la rendición, en la costa (x≈-42) ─────────────────────────────────────
const sueloArenaTex = tex(512, 512, (g, w, h) => {
  g.fillStyle = '#c9b891'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#d6c8a2', 90, 40, 0.18);
}, [4, 4]);
add(new THREE.PlaneGeometry(24, 24), paint({map: sueloArenaTex}), [-42, 0, -4], [-Math.PI / 2, 0, 0], false);

const cieloArena = tex(1024, 600, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, '#f0d49f'); grd.addColorStop(0.65, '#e8c68c'); grd.addColorStop(1, '#d9b47c');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#f6dfb2', 50, 80, 0.14);
}, [2, 1]);
add(new THREE.PlaneGeometry(28, 15), new THREE.MeshBasicMaterial({map: cieloArena, toneMapped: false}),
  [-42, 7.5, -13], [0, 0, 0], false);

// la tienda de campaña, la mesa y la bandera
box(4.4, 0.12, 3.0, paint({color: '#8a7a55'}), [-42, 0.06, -5.2], 0.02);
box(0.16, 2.4, 0.16, paint({color: '#5a4a33'}), [-44.0, 1.2, -6.2], 0.02);
box(0.16, 2.4, 0.16, paint({color: '#5a4a33'}), [-40.0, 1.2, -6.2], 0.02);
box(4.4, 0.14, 0.16, paint({color: '#5a4a33'}), [-42, 2.4, -6.2], 0.02);
const lona = paint({color: '#d8cfae'});
box(4.4, 0.1, 3.2, lona, [-42, 2.42, -5.0], 0.04);
for (const sx of [-43.9, -40.1]) box(0.12, 2.4, 0.12, paint({color: '#6a5a3f'}), [sx, 1.2, -3.6], 0.02);
box(2.2, 0.1, 1.2, paint({color: '#7a5a38'}), [-42, 0.86, -4.4], 0.02);
for (const sx of [-43.0, -41.0]) box(0.12, 0.8, 0.12, paint({color: '#7a5a38'}), [sx, 0.43, -4.4], 0.02);

// la bandera de Japón en un mástil
const banderaTex = tex(480, 320, (g, w, h) => {
  g.fillStyle = '#efe9d8'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#f6f1e4', 40, 50, 0.12);
  g.fillStyle = '#b03a30'; g.beginPath(); g.arc(w / 2, h / 2, h * 0.28, 0, 7); g.fill();
}, [1, 1]);
box(0.1, 4.4, 0.1, paint({color: '#6a5a3f'}), [-46.4, 2.2, -7.4], 0.02);
add(new THREE.PlaneGeometry(1.7, 1.1), new THREE.MeshBasicMaterial({map: banderaTex, toneMapped: false}),
  [-45.5, 3.7, -7.4], [0, 0, 0], false);

// ── Tokio, 1974 (x≈42) ────────────────────────────────────────────────────
const sueloCalleTex = tex(512, 512, (g, w, h) => {
  g.fillStyle = '#4b4d52'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#565960', 80, 34, 0.16);
  for (let i = 0; i < 8; i++) line(g, i * w / 8, 0, i * w / 8, h, 2, '#3d3f44');
}, [4, 4]);
add(new THREE.PlaneGeometry(26, 26), paint({map: sueloCalleTex}), [42, 0, -4], [-Math.PI / 2, 0, 0], false);

const cieloTokio = tex(1024, 600, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, '#2c3350'); grd.addColorStop(0.7, '#4c4763'); grd.addColorStop(1, '#6d5a63');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
}, [2, 1]);
add(new THREE.PlaneGeometry(30, 16), new THREE.MeshBasicMaterial({map: cieloTokio, toneMapped: false}),
  [42, 8, -15], [0, 0, 0], false);

// edificios con ventanas encendidas
const ventanasTex = tex(256, 512, (g, w, h) => {
  g.fillStyle = '#3a3f52'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < 9; y++) for (let x = 0; x < 4; x++) {
    g.fillStyle = ((x + y * 3) % 5 === 0) ? '#5c6478' : '#f2cf8a';
    g.fillRect(x * w / 4 + w / 24, y * h / 9 + h / 40, w / 7, h / 22);
  }
}, [1, 2]);
for (const [bx, bz, bw, bh] of [[36.5, -9, 3.6, 9], [40.5, -10, 4.2, 12], [45.0, -9.5, 3.4, 8],
  [48.6, -11, 3.8, 10.5]]) {
  add(new THREE.PlaneGeometry(bw, bh), new THREE.MeshBasicMaterial({map: ventanasTex, toneMapped: false}),
    [bx, bh / 2, bz], [0, 0, 0], false);
}

// los neones
const neon = (w, h, col, x, y, z) => box(w, h, 0.06,
  new THREE.MeshBasicMaterial({color: col, toneMapped: false}), [x, y, z], 0.02, undefined);
neon(2.0, 0.34, '#ff5c8a', 40.4, 5.6, -7.4);
neon(1.4, 0.34, '#5cd2ff', 44.8, 4.2, -7.6);
neon(1.8, 0.34, '#ffd45c', 36.9, 6.4, -7.3);

// el tren bala pasando al fondo
const tren = new THREE.Group();
const blanco = new THREE.MeshStandardMaterial({color: '#e9edf2', roughness: 0.6});
for (let i = 0; i < 3; i++) {
  const c = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.5, 1.3), blanco);
  c.position.set(i * 3.6, 1.0, 0); c.castShadow = true; c.receiveShadow = true; tren.add(c);
}
tren.position.set(38, 0, -12.4); scene.add(tren);

// ── la granja de Brasil (x≈84) ─────────────────────────────────────────────
const sueloPastoTex = tex(512, 512, (g, w, h) => {
  g.fillStyle = '#8e9a52'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#9ba75d', 90, 40, 0.2);
}, [5, 5]);
add(new THREE.PlaneGeometry(26, 26), paint({map: sueloPastoTex}), [84, 0, -4], [-Math.PI / 2, 0, 0], false);

const cieloBrasil = tex(1024, 600, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, '#f0ae80'); grd.addColorStop(0.55, '#e79c76'); grd.addColorStop(1, '#d4876a');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#ffcf9c', 40, 40, 0.07);
}, [2, 1]);
add(new THREE.PlaneGeometry(28, 15), new THREE.MeshBasicMaterial({map: cieloBrasil, toneMapped: false}),
  [84, 7.5, -13], [0, 0, 0], false);

// la casa del ganadero y la valla
box(5.0, 2.6, 3.6, paint({color: '#c8b090'}), [87, 1.3, -8.4], 0.04);
box(5.6, 0.3, 4.1, paint({color: '#8a5a44'}), [87, 2.75, -8.4], 0.05);
box(1.1, 1.7, 0.12, paint({color: '#6a4a34'}), [86.2, 0.85, -6.6], 0.02);
for (let i = 0; i < 6; i++) box(0.1, 1.1, 0.1, paint({color: '#7a6448'}), [80.6 + i * 1.5, 0.55, -2.4], 0.02);
for (let i = 0; i < 5; i++) box(1.5, 0.1, 0.1, paint({color: '#7a6448'}), [81.35 + i * 1.5, 0.85, -2.4], 0.02);
// el linde del fondo: una franja de matas lejanas, para que el pasto no corte
// contra el cielo en línea recta
for (let i = 0; i < 10; i++) {
  boli(80.2 + i * 1.15, 0.85 + rnd() * 0.5, -13.0 - rnd() * 0.6, 1.1 + rnd() * 0.5,
    i % 2 ? hojaOscura : hoja, 0.8);
}

// ── la luz de cada escenario ───────────────────────────────────────────────
scene.add(new THREE.HemisphereLight('#fff3df', '#6f6a54', 0.95));
const sol = new THREE.DirectionalLight('#ffe2b6', 1.15);
sol.position.set(3.4, 6.4, 5.0);
sol.castShadow = true;
sol.shadow.mapSize.set(1024, 1024);
sol.shadow.camera.left = -9; sol.shadow.camera.right = 9;
sol.shadow.camera.top = 9; sol.shadow.camera.bottom = -9;
sol.shadow.bias = -0.0015; sol.shadow.radius = 4;
scene.add(sol);
const frioSelva = new THREE.PointLight('#9fc7a0', 0.28, 22, 2);
frioSelva.position.set(0, 5.5, -4);
scene.add(frioSelva);

// ── la gente ──────────────────────────────────────────────────────────────
const onoda = L.person({
  seed: 5, hat: false, hair: '#241a14', top: '#6f6a48', topShade: '#55513a',
  apron: null, buttons: true, zip: false, collar: '#8a8462',
  face: 'down', holding: 'none',
}, [0.4, 0, -3.2], 1.7, 0.26);
const onoda1974 = L.person({
  seed: 5, hat: false, hair: '#5c5148', top: '#6f6a48', topShade: '#55513a',
  apron: null, buttons: true, zip: false, collar: '#8a8462',
  face: 'tired', holding: 'none',
}, [42.6, 0, -3.0], 1.68, 0.26);
const comandante = L.person({
  seed: 12, hat: false, hair: '#241a14', top: '#4a5340', topShade: '#38402f',
  apron: null, buttons: true, tie: '#3a3a34', collar: '#e8e0c8',
  face: 'down', holding: 'none',
}, [-43.2, 0, -3.8], 1.74, 0.26);
const explorador = L.person({
  seed: 18, hat: false, hair: '#3a2c22', top: '#b06a3a', topShade: '#8a4f2a',
  apron: null, buttons: false, zip: true, collar: '#e2d8bc',
  face: 'happy', holding: 'none',
}, [2.6, 0, -3.6], 1.74, 0.26);
const aldeano = L.person({
  seed: 24, hat: false, hair: '#2a1f19', top: '#5f6a52', topShade: '#48513d',
  apron: null, buttons: true, face: 'shock', holding: 'none',
}, [-5.4, 0, -5.0], 1.66, 0.22);
const joven1974 = L.person({
  seed: 31, hat: false, hair: '#2a1f19', top: '#4a5f8a', topShade: '#35486a',
  apron: null, buttons: false, zip: true, face: 'happy', holding: 'none',
}, [44.6, 0, -4.4], 1.72, 0.22);
const onodaViejo = L.person({
  seed: 5, hat: false, hair: '#b9b2a8', top: '#7a7460', topShade: '#5f5a4a',
  apron: null, buttons: true, face: 'tired', holding: 'none',
}, [85.4, 0, -1.5], 1.7, 0.24);
const silueta = L.person({
  seed: 40, hat: false, hair: '#20180f', top: '#31302a', topShade: '#232320',
  apron: null, buttons: false, face: 'down', holding: 'none',
}, [7.4, 0, -8.4], 1.7, 0.2);

// el panfleto que cae y el arroz que roba
const panfleto = add(new THREE.PlaneGeometry(0.5, 0.34),
  new THREE.MeshBasicMaterial({color: '#f2ead4', toneMapped: false}), [0.9, 5.0, -2.6], [0.2, 0.4, 0.3], false);
const saco = add(new THREE.BoxGeometry(0.4, 0.3, 0.28), paint({color: '#b7a67e'}), [-5.9, 0.15, -5.2], [0, 0, 0], true);

// el polvo y la lluvia se mueven siempre: nada está quieto (estilo Rick's)
const polvo = L.dust(50, [-4, 0.4, -6], [4, 3.0, 0.4], '#c9d4b0', 0.012, 0.4);

// ── rendimiento: no redibujar a una persona si su pose no cambió ────────────
const ultima = new WeakMap();
function act(p, pose) {
  const llave = JSON.stringify(pose, (k, v) => (typeof v === 'number' ? Math.round(v * 10) / 10 : v));
  if (ultima.get(p) === llave) return;
  ultima.set(p, llave);
  L.act(p, pose);
}

// ── los cuarenta segundos, con cortes secos ───────────────────────────────
L.play({
  seconds: 40,
  fps: 30,
  fade: 0,
  shots: [
    // 1 · 0-2.6 · SELVA: plano general, lluvia, Onoda solo
    {from: 0, to: 2.6, zoom: {start: 1.0, punches: [[0.05, 0.2], [1.8, 0.1]]}, focusOn: () => [0.4, 1.2, -3.2],
     camera(t, k) {
       camera.position.set(...mix([1.65, 1.62, 1.3], [1.5, 1.64, 1.05], smooth(k)));
       camera.lookAt(0.35, 1.3, -3.05);
       L.face(onoda); L.face(silueta);
       act(onoda, {face: 'down', lean: 2, tilt: 2});
       act(silueta, {face: 'down'});
     }},
    // 2 · 2.6-5.2 · SELVA: su cara, la lluvia
    {from: 2.6, to: 5.2, zoom: {start: 1.35, punches: [[2.7, 0.2], [4.2, 0.12]]}, focusOn: () => [0.4, 1.12, -3.2],
     camera(t, k) {
       camera.position.set(...mix([0.95, 1.30, -0.4], [0.86, 1.26, -0.7], smooth(k)));
       camera.lookAt(0.4, 1.15, -3.2);
       L.face(onoda);
       act(onoda, {face: 'down', tilt: 3, lean: 1, blink: t > 4.1 && t < 4.18});
     }},
    // 3 · 5.2-8.0 · SELVA: cae el panfleto y él lo mira
    {from: 5.2, to: 8.0, zoom: {start: 1.1, punches: [[5.3, 0.22], [6.9, 0.14]]}, focusOn: () => [0.8, 1.4, -2.6],
     camera(t, k) {
       camera.position.set(...mix([1.9, 1.5, 1.6], [1.6, 1.7, 1.1], smooth(k)));
       camera.lookAt(0.8, 1.5, -2.8);
       L.face(onoda);
       act(onoda, {face: 'shock', tilt: -8 * smooth(at(t, 6.0, 6.9)), lean: 1});
     }},
    // 4 · 8.0-10.6 · SELVA: lee el panfleto en la mano
    {from: 8.0, to: 10.6, zoom: {start: 1.5, punches: [[8.1, 0.24], [9.6, 0.12]]}, focusOn: () => [0.5, 1.1, -3.0],
     camera(t, k) {
       camera.position.set(...mix([0.95, 1.2, -0.6], [0.85, 1.15, -0.9], smooth(k)));
       camera.lookAt(0.45, 1.05, -3.0);
       L.face(onoda);
       act(onoda, {face: 'down', tilt: 12, lean: 4, reachL: [0.3, 1.05, -2.9]});
     }},
    // 5 · 10.6-13.4 · SELVA: no lo cree, arruga el papel
    {from: 10.6, to: 13.4, zoom: {start: 1.3, punches: [[10.7, 0.22], [12.2, 0.14]]}, focusOn: () => [0.4, 1.15, -3.2],
     camera(t, k) {
       camera.position.set(...mix([1.05, 1.3, 0.3], [0.92, 1.28, 0.1], smooth(k)));
       camera.lookAt(0.4, 1.15, -3.2);
       L.face(onoda);
       act(onoda, {face: 'angry', tilt: -4, lean: 3, armL: -30 - 22 * smooth(at(t, 11.4, 12.4)),
                     blink: t > 12.9 && t < 12.97});
     }},
    // 6 · 13.4-16.4 · SELVA: pasan los años, sigue ahí
    {from: 13.4, to: 16.4, zoom: {start: 1.0, punches: [[13.5, -0.16, 0.6], [15.0, 0.12]]}, focusOn: () => [0.4, 1.4, -3.2],
     camera(t, k) {
       camera.position.set(...mix([2.6, 1.95, 2.9], [2.2, 1.98, 2.5], smooth(k)));
       camera.lookAt(0.3, 1.52, -3.35);
       L.face(onoda);
       act(onoda, {face: 'tired', lean: 3, tilt: 4});
     }},
    // 7 · 16.4-19.4 · SELVA: roba arroz de la choza
    {from: 16.4, to: 19.4, zoom: {start: 1.1, punches: [[16.5, 0.22], [18.0, 0.12]]}, focusOn: () => [-5.6, 1.0, -5.6],
     camera(t, k) {
       camera.position.set(...mix([-3.4, 1.5, -2.0], [-3.9, 1.45, -2.6], smooth(k)));
       camera.lookAt(-5.8, 1.0, -5.6);
       L.face(onoda); L.face(aldeano);
       act(onoda, {face: 'down', lean: 8, reach: [-5.7, 0.9, -5.3]});
       act(aldeano, {face: 'shock', lean: -3, tilt: 3});
     }},
    // 8 · 19.4-22.2 · SELVA: de noche, con el fusil
    {from: 19.4, to: 22.2, zoom: {start: 1.15, punches: [[19.5, 0.2], [21.0, 0.12]]}, focusOn: () => [0.4, 1.1, -3.2],
     camera(t, k) {
       camera.position.set(...mix([1.3, 1.35, 1.1], [1.1, 1.3, 0.8], smooth(k)));
       camera.lookAt(0.4, 1.1, -3.2);
       L.face(onoda);
       act(onoda, {face: 'angry', tilt: -3, lean: 2, armL: -52, reachL: [0.15, 1.2, -2.9]});
     }},
    // 9 · 22.2-25.2 · SELVA: llega el explorador
    {from: 22.2, to: 25.2, zoom: {start: 1.0, punches: [[22.3, 0.2], [24.0, 0.12]]}, focusOn: () => [1.4, 1.3, -3.4],
     camera(t, k) {
       camera.position.set(...mix([3.4, 1.8, 2.6], [3.0, 1.85, 2.0], smooth(k)));
       camera.lookAt(1.2, 1.4, -3.4);
       L.face(explorador); L.face(onoda);
       act(explorador, {face: 'happy', lean: 2, wave: 40 + 12 * Math.sin(t * 6),
                        armL: -20 - 10 * smooth(at(t, 23.0, 24.0))});
       act(onoda, {face: 'angry', lean: -2, tilt: 2});
     }},
    // 10 · 25.2-28.0 · SELVA: "sin orden de mi jefe, no"
    {from: 25.2, to: 28.0, zoom: {start: 1.25, punches: [[25.3, 0.22], [26.9, 0.14]]}, focusOn: () => [0.6, 1.15, -3.2],
     camera(t, k) {
       camera.position.set(...mix([1.5, 1.3, 0.6], [1.35, 1.28, 0.4], smooth(k)));
       camera.lookAt(0.55, 1.15, -3.2);
       L.face(onoda); L.face(explorador);
       act(onoda, {face: 'angry', tilt: -5, lean: 3, armL: -42 * smooth(at(t, 26.0, 27.0))});
       act(explorador, {face: 'down', lean: -2, tilt: 4});
     }},
    // 11 · 28.0-30.6 · COSTA: llega su comandante
    {from: 28.0, to: 30.6, zoom: {start: 1.0, punches: [[28.1, 0.22], [29.4, 0.12]]}, focusOn: () => [-42.6, 1.3, -4.2],
     camera(t, k) {
       camera.position.set(...mix([-40.4, 1.8, 1.6], [-40.9, 1.85, 1.0], smooth(k)));
       camera.lookAt(-42.6, 1.4, -4.4);
       L.face(comandante); L.face(onoda);
       act(comandante, {face: 'down', lean: 2, tilt: 2});
       act(onoda, {face: 'shock', lean: -2, tilt: 4});
     }},
    // 12 · 30.6-33.4 · COSTA: la orden y la reverencia
    {from: 30.6, to: 33.4, zoom: {start: 1.2, punches: [[30.7, 0.22], [32.2, 0.14]]}, focusOn: () => [-42.9, 1.2, -4.0],
     camera(t, k) {
       camera.position.set(...mix([-41.6, 1.35, -1.2], [-41.9, 1.3, -1.8], smooth(k)));
       camera.lookAt(-42.9, 1.2, -4.0);
       L.face(comandante); L.face(onoda);
       act(comandante, {face: 'down', lean: 1, tilt: 1, armL: -30});
       act(onoda, {face: 'down', tilt: 10 + 10 * smooth(at(t, 31.8, 32.8)),
                     lean: 6 + 8 * smooth(at(t, 31.8, 32.8))});
     }},
    // 13 · 33.4-36.0 · TOKIO: 1974, neones y tren
    {from: 33.4, to: 36.0, zoom: {start: 1.0, punches: [[33.5, 0.18], [35.0, 0.1]]}, focusOn: () => [42.6, 1.4, -3.4],
     camera(t, k) {
       camera.position.set(...mix([40.4, 1.9, 3.4], [40.9, 1.95, 2.8], smooth(k)));
       camera.lookAt(42.4, 1.6, -4.0);
       L.face(onoda1974); L.face(joven1974);
       act(onoda1974, {face: 'shock', tilt: 6, lean: -1});
       act(joven1974, {face: 'happy', lean: 2, tilt: 2});
     }},
    // 14 · 36.0-38.0 · BRASIL: la granja y el atardecer
    {from: 36.0, to: 38.0, zoom: {start: 1.0, punches: [[36.1, 0.18], [37.2, 0.1]]}, focusOn: () => [85.4, 1.2, -1.5],
     camera(t, k) {
       camera.position.set(...mix([82.9, 1.92, 3.2], [83.3, 1.95, 2.8], smooth(k)));
       camera.lookAt(85.4, 1.45, -1.5);
       L.face(onodaViejo);
       act(onodaViejo, {face: 'tired', lean: 2, tilt: 3});
     }},
    // 15 · 38.0-40.0 · SELVA otra vez: cierra el bucle
    {from: 38.0, to: 40.0, zoom: {start: 1.0, punches: [[38.1, 0.14]], creep: 0.18}, focusOn: () => [0.4, 1.4, -3.2],
     camera(t, k) {
       camera.position.set(...mix([2.1, 1.85, 2.7], [2.7, 1.9, 3.3], smooth(k)));
       camera.lookAt(0.25, 1.5, -3.35);
       L.face(onoda);
       act(onoda, {face: 'down', lean: 2, tilt: 2});
     }},
  ],
  world(t) {
    // la lluvia de la isla
    if (lluvia) lluvia.visible = t < 16.4 || t > 38.0;
    // el panfleto cae solo al principio
    const caida = at(t, 5.2, 7.4);
    panfleto.visible = t > 5.2 && t < 11.0;
    panfleto.position.set(0.9 + caida * 0.3, 5.0 - caida * 4.4, -2.6 - caida * 0.4);
    panfleto.rotation.set(0.2 + caida * 2.4, 0.4 + caida * 3.1, 0.3 + caida * 1.6);
    // el saco de arroz se queda donde lo deja
    saco.visible = t > 17.4 && t < 19.4;
    // el tren pasa al fondo de Tokio
    tren.position.x = 38 - ((t - 33.4) * 2.2 % 14);
    // la luz cambia con el escenario
    if (t < 16.4 || t > 38.0) { sol.intensity = 0.85; frioSelva.intensity = 0.3; }
    else if (t < 28.0) { sol.intensity = 1.1; frioSelva.intensity = 0.18; }
    else if (t < 33.4) { sol.intensity = 1.25; frioSelva.intensity = 0.12; }
    else if (t < 36.0) { sol.intensity = 0.55; frioSelva.intensity = 0.35; }
    else { sol.intensity = 1.2; frioSelva.intensity = 0.1; }
    // y nada está quieto: el polvo flota
    polvo.position.y = 0.05 * Math.sin(t * 0.7);
  },
});
