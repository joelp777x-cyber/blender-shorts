// «El hombre que vendió la Torre Eiffel» · 58 s · cortes secos y cinco escenarios
// Guion: guiones/torre-eiffel-58s.md
// Hecho real: París, 1925. Victor Lustig vendió la Torre Eiffel como chatarra y
// volvió un mes después a venderla otra vez. Las caras y los gestos son inventados.
// (tercer dibujo: con make.mjs arreglado, que ya no borra los fotogramas)
// Cuatro escenarios en la misma escena, lejos unos de otros para que la cámara
// nunca vea dos a la vez: el despacho/suite (x≈0), el exterior de París 1925
// (x≈32), el tren de vapor (x≈-32) y la celda de Alcatraz (x≈64).
// Los subtítulos NO se dibujan aquí: mix.py los mide sobre la voz real y los
// quema en el render, así quedan clavados palabra por palabra.

import {makeLook} from '/cartoon/look.js';

const L = makeLook({
  bg: '#e7d6bb', fog: '#e8d5b6', fogDensity: 0.0045, exposure: 0.95,
  bloom: [0.26, 0.42, 0.95], blur: 6.0, focus: 3.0, fov: 50, lineWidth: 2.6, seed: 7,
});
const {THREE, scene, camera, tex, line, brush, paint, add, box, at, mix, smooth} = L;

// ── el despacho: suelo y pared ─────────────────────────────────────────────
const sueloTex = tex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#8a6849'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#7a5a3e', 110, 44, 0.16);
  for (let i = 0; i <= 6; i++) line(g, 0, i * h / 6, w, i * h / 6, 3, '#63452f');
  for (let i = 0; i < 20; i++) line(g, (i * 151) % w, 0, (i * 151) % w, h, 1.3, '#7a5a3e');
}, [3, 4]);
add(new THREE.PlaneGeometry(22, 22), paint({map: sueloTex}), [0, 0, -3], [-Math.PI / 2, 0, 0], false);

const pared = paint({color: '#efe2c8'});
box(17, 5.8, 0.2, pared, [0, 2.9, -6.7], 0.01);
box(17, 0.42, 0.3, paint({color: '#cdb894'}), [0, 0.21, -6.5], 0.01);
// papel pintado: franjas verticales suaves
for (let i = -7; i <= 7; i++) box(0.05, 4.4, 0.05, paint({color: '#e6d5b6'}), [i * 1.12, 2.55, -6.58], 0.01);
box(17, 0.16, 0.18, paint({color: '#d9c4a0'}), [0, 5.2, -6.54], 0.01);   // moldura

// ── la ventana y la torre ──────────────────────────────────────────────────
function torre(g, W, H, col, lw) {
  g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round';
  g.beginPath();
  g.moveTo(W * 0.30, H); g.quadraticCurveTo(W * 0.44, H * 0.45, W * 0.478, H * 0.13);
  g.moveTo(W * 0.70, H); g.quadraticCurveTo(W * 0.56, H * 0.45, W * 0.522, H * 0.13);
  g.stroke();
  for (let i = 0; i < 5; i++) {
    const y = H * (0.78 - i * 0.145), k = 1 - i * 0.17;
    line(g, W * (0.5 - 0.2 * k), y, W * (0.5 + 0.2 * k), y, lw * 0.8, col);
  }
  g.beginPath(); g.arc(W * 0.5, H * 0.93, W * 0.085, Math.PI, 0); g.stroke();
  line(g, W * 0.5, H * 0.13, W * 0.5, H * 0.02, lw * 0.9, col);
}
const ventanaTex = tex(560, 840, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, '#ffd9a2'); grd.addColorStop(0.55, '#fbc98a'); grd.addColorStop(1, '#f0b072');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#ffe3b6', 50, 95, 0.2);
  g.fillStyle = '#c98f63';
  for (let i = 0; i < 9; i++) g.fillRect(i * w / 9, h * 0.72 + (i % 3) * 12, w / 9 + 2, h);
  for (let i = 0; i <= 9; i++) line(g, i * w / 9, h * 0.72, i * w / 9, h, 3, '#a9744c');
  torre(g, w, h * 0.9, '#5c3c2a', 8);
}, [1, 1]);
const ventana = add(new THREE.PlaneGeometry(2.2, 3.1),
  new THREE.MeshBasicMaterial({map: ventanaTex, toneMapped: false}), [0, 2.4, -6.6], [0, 0, 0], false);
ventana.material.color.multiplyScalar(1.06);

for (const x of [-1.15, 1.15]) box(0.12, 3.3, 0.14, paint({color: '#cbb28e'}), [x, 2.4, -6.5], 0.01);
box(2.42, 0.12, 0.14, paint({color: '#cbb28e'}), [0, 4.1, -6.5], 0.01);
box(2.42, 0.16, 0.22, paint({color: '#cbb28e'}), [0, 0.7, -6.5], 0.01);
// poste central y travesaños: medio centímetro más cerca que el marco, para que
// nunca haya dos caras peleándose por el mismo píxel (parpadeo de las persianas)
box(0.07, 3.1, 0.06, paint({color: '#d6bd98'}), [0, 2.4, -6.42], 0.01);
for (const y of [1.62, 3.18]) box(2.2, 0.07, 0.06, paint({color: '#d6bd98'}), [0, y, -6.42], 0.01);

// ── el escritorio ──────────────────────────────────────────────────────────
const madera = paint({color: '#7b4a2c'});
box(3.0, 0.1, 1.15, madera, [0, 0.78, 0.35], 0.01);
for (const sx of [-1.36, 1.36]) box(0.12, 0.78, 1.05, madera, [sx, 0.4, 0.35], 0.01);
box(2.7, 0.58, 0.07, paint({color: '#6b3f24'}), [0, 0.5, 0.93], 0.01);
box(0.5, 0.03, 0.06, paint({color: '#c9a86a'}), [0, 0.58, 0.97], 0.01);

// la carpeta del ministerio con su sello
box(0.64, 0.04, 0.46, paint({color: '#d9c79a'}), [0.78, 0.85, 0.45], 0.02);
box(0.46, 0.008, 0.33, paint({color: '#f7f0da'}), [0.78, 0.874, 0.45], 0.005);
box(0.1, 0.009, 0.1, paint({color: '#a83c34'}), [0.92, 0.88, 0.58], 0.01);

// el maletín y el fajo de billetes que Poisson deja sobre la mesa
box(0.54, 0.32, 0.15, paint({color: '#4a2f1d'}), [0.06, 0.99, 0.55], 0.012);
box(0.2, 0.05, 0.05, paint({color: '#3a2416'}), [0.06, 1.18, 0.55], 0.006);
box(0.06, 0.03, 0.02, paint({color: '#c9a86a'}), [0.06, 1.0, 0.64], 0.005);
box(0.18, 0.035, 0.11, paint({color: '#7fa06d'}), [0.5, 0.846, 0.42], 0.006);
box(0.05, 0.038, 0.112, paint({color: '#efe6cf'}), [0.5, 0.846, 0.42], 0.006);

// la maqueta de la torre sobre la mesa
const metal = paint({color: '#8d6a3f'});
box(0.26, 0.02, 0.26, metal, [-0.78, 0.84, 0.45], 0.005);
for (const [sx, sz] of [[-0.09, -0.09], [0.09, -0.09], [-0.09, 0.09], [0.09, 0.09]]) {
  box(0.022, 0.5, 0.022, metal, [-0.78 + sx, 1.09, 0.45 + sz], 0.004);
}
box(0.1, 0.03, 0.1, metal, [-0.78, 1.35, 0.45], 0.005);
box(0.04, 0.26, 0.04, metal, [-0.78, 1.49, 0.45], 0.004);

// la lámpara de escritorio ya no existe: tapaba la cara del personaje.
// En su lugar, una luz cálida pegada al techo y la lámpara de araña de la suite.
const bombilla = new THREE.PointLight('#ffd79a', 0.5, 9, 2);
bombilla.position.set(0.9, 4.3, -3.2);
scene.add(bombilla);
box(0.05, 0.8, 0.05, paint({color: '#8a7448'}), [0, 4.6, -4.6], 0.01);
box(0.56, 0.16, 0.56, paint({color: '#a98a52'}), [0, 4.05, -4.6], 0.01);
for (const [dx, dz] of [[-0.22, 0], [0.22, 0], [0, -0.22], [0, 0.22]]) {
  box(0.08, 0.18, 0.08, paint({color: '#f2e4c2'}), [dx, 3.88, -4.6 + dz], 0.008);
}
const arana = new THREE.PointLight('#ffe8c2', 0.45, 7, 2);
arana.position.set(0, 3.8, -4.6);
scene.add(arana);

// dos sillas de respaldo alto para los visitantes
for (const sx of [-1.95, 1.95]) {
  box(0.56, 0.07, 0.52, paint({color: '#5d4030'}), [sx, 0.47, -2.6], 0.01);
  box(0.56, 0.8, 0.07, paint({color: '#5d4030'}), [sx, 0.9, -2.86], 0.01);
}

// la alfombra
const alfombraTex = tex(512, 512, (g, w, h) => {
  g.fillStyle = '#7c3b34'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#8f4a40', 70, 40, 0.2);
  for (let i = 1; i < 5; i++) {
    line(g, 0, i * h / 5, w, i * h / 5, 2, '#a05a4e');
    line(g, i * w / 5, 0, i * w / 5, h, 2, '#a05a4e');
  }
}, [1, 1]);
add(new THREE.PlaneGeometry(4.8, 3.4), paint({map: alfombraTex}), [0, 0.008, -1.1], [-Math.PI / 2, 0, 0], false);

// ── ESCENARIO 2 · el exterior de París, 1925 (a la derecha del despacho) ───
const parqueTex = tex(512, 512, (g, w, h) => {
  g.fillStyle = '#8f8663'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#9c9270', 80, 50, 0.18);
  for (let i = 0; i < 7; i++) line(g, 0, i * h / 7, w, i * h / 7, 2, '#7d7455');
}, [4, 4]);
add(new THREE.PlaneGeometry(44, 30), paint({map: parqueTex}), [32, 0.004, -10], [-Math.PI / 2, 0, 0], false);

const cieloTex = tex(1024, 640, (g, w, h) => {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, '#f7c98d'); grd.addColorStop(0.55, '#f3b377'); grd.addColorStop(1, '#e8a765');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#ffe0ae', 60, 80, 0.14);
  g.fillStyle = '#d99e6a';
  for (let i = 0; i < 26; i++) {
    const bx = (i * 173) % w, bh = h * (0.14 + ((i * 37) % 40) / 200);
    g.fillRect(bx, h - bh - h * 0.2, w / 22, bh);
  }
  for (let i = 0; i < 10; i++) line(g, (i * 241) % w, h * 0.82, (i * 241) % w + 40, h * 0.55, 2, '#c98f5d');
}, [2, 1]);
const cielo = add(new THREE.PlaneGeometry(44, 26),
  new THREE.MeshBasicMaterial({map: cieloTex, toneMapped: false}), [32, 11.4, -24], [0, 0, 0], false);

const torreTex = tex(720, 1150, (g, w, h) => {
  // sin fondo: la torre se dibuja sobre el cielo, no dentro de un marco
  torre(g, w, h * 0.94, '#6a4630', 10);
}, [1, 1]);
const torreBig = add(new THREE.PlaneGeometry(7.5, 12),
  new THREE.MeshBasicMaterial({map: torreTex, toneMapped: false, transparent: true}),
  [32, 6, -16], [0, 0, 0], false);

for (const [tx, tz] of [[26.5, -6], [38, -7], [29, -13], [36.5, -14]]) {
  box(0.5, 2.4, 0.5, paint({color: '#5d6b45'}), [tx, 1.2, tz], 0.02);
}
for (const [tx, tz] of [[27, -8.5], [37, -9]]) {
  box(0.09, 3.0, 0.09, paint({color: '#3f3a30'}), [tx, 1.5, tz], 0.008);
}

// ── ESCENARIO 3 · el tren de vapor (a la izquierda del despacho) ───────────
const verde = paint({color: '#42554a'});
box(2.1, 2.6, 2.0, verde, [-33.55, 1.3, -7.2], 0.012);
box(2.1, 2.6, 2.0, verde, [-30.45, 1.3, -7.2], 0.012);
box(1.0, 0.9, 2.0, verde, [-32, 0.475, -7.2], 0.012);
box(1.0, 0.75, 2.0, verde, [-32, 2.325, -7.2], 0.012);
box(5.4, 0.16, 2.3, paint({color: '#31413a'}), [-32, 2.72, -7.2], 0.012);
box(5.2, 0.5, 1.6, paint({color: '#33383c'}), [-32, 0.25, -7.2], 0.012);
const luzTren = add(new THREE.PlaneGeometry(0.95, 0.85),
  new THREE.MeshBasicMaterial({color: '#ffd9a0', toneMapped: false}), [-32, 1.4, -8.5], [0, 0, 0], false);
// la luz va DETRÁS de Lustig: si está delante, la ventana tapa al personaje
for (const [fx, fy, fw, fh] of [[-32, 0.94, 1.06, 0.07], [-32, 1.93, 1.06, 0.07], [-32.51, 1.43, 0.07, 1.06], [-31.49, 1.43, 0.07, 1.06]]) {
  box(fw, fh, 0.08, paint({color: '#2c3833'}), [fx, fy, -6.16], 0.006);
}
for (const rz of [-5.7, -6.5]) box(26, 0.07, 0.1, paint({color: '#5b5148'}), [-32, 0.035, rz], 0.005);
for (let i = 0; i < 9; i++) box(0.14, 0.05, 1.2, paint({color: '#6b6157'}), [-42.5 + i * 2.6, 0.02, -6.1], 0.004);
const poste1 = add(new THREE.BoxGeometry(0.09, 2.3, 0.09), paint({color: '#4a4238'}), [-35, 1.15, -5.2], [0, 0, 0], false);
const poste2 = add(new THREE.BoxGeometry(0.09, 2.3, 0.09), paint({color: '#4a4238'}), [-31, 1.15, -5.2], [0, 0, 0], false);
const humo = [];
for (let i = 0; i < 4; i++) {
  humo.push(add(new THREE.SphereGeometry(0.55, 10, 8),
    new THREE.MeshBasicMaterial({color: '#b9b4ac', transparent: true, opacity: 0.5, toneMapped: false}),
    [-33.8, 3.4 + i * 0.7, -7.2], [0, 0, 0], false));
}

// ── ESCENARIO 4 · la celda de Alcatraz, 1935 (más allá del exterior) ───────
const muroTex = tex(512, 512, (g, w, h) => {
  g.fillStyle = '#6e7276'; g.fillRect(0, 0, w, h);
  brush(g, w, h, '#7a7e82', 90, 40, 0.2);
  for (let i = 0; i < 14; i++) line(g, (i * 97) % w, 0, (i * 97) % w, h, 1.5, '#62666a');
}, [3, 3]);
add(new THREE.PlaneGeometry(18, 30), paint({map: muroTex}), [64, 0.004, -6], [-Math.PI / 2, 0, 0], false);
box(18, 4.6, 0.4, paint({color: '#7c8084'}), [64, 2.3, -13], 0.012);
box(1.9, 0.34, 0.85, paint({color: '#8a8e92'}), [63.0, 0.45, -10.8], 0.01);
box(1.9, 0.1, 0.7, paint({color: '#5f6367'}), [63.0, 0.68, -10.8], 0.01);
for (let i = 0; i < 6; i++) box(0.1, 3.6, 0.1, paint({color: '#3a3e43'}), [61.28 + i * 1.35, 1.8, -3.1], 0.006);
box(7.0, 0.14, 0.14, paint({color: '#3a3e43'}), [63.95, 3.62, -3.1], 0.006);
const frioCelda = new THREE.PointLight('#cfe0ff', 0.55, 12, 2);
frioCelda.position.set(64, 3.9, -8);
scene.add(frioCelda);

// ── la luz del despacho ────────────────────────────────────────────────────
scene.add(new THREE.HemisphereLight('#fff3df', '#8a7a64', 0.95));
const sol = new THREE.DirectionalLight('#ffe2b6', 1.2);
sol.position.set(2.6, 5.4, 4.2);
sol.castShadow = true;
sol.shadow.mapSize.set(1024, 1024);
sol.shadow.camera.left = -4; sol.shadow.camera.right = 4;
sol.shadow.camera.top = 6; sol.shadow.camera.bottom = -6;
sol.shadow.bias = -0.0015; sol.shadow.radius = 4;
scene.add(sol);
const frio = new THREE.DirectionalLight('#b9cdf0', 0.32);
frio.position.set(-4, 3, 2);
scene.add(frio);

// ── la gente ───────────────────────────────────────────────────────────────
const vendedor = L.person({
  seed: 3, hat: false, hair: '#2a1f19', top: '#3d5a80', topShade: '#2b4260',
  apron: null, buttons: true, zip: false, tie: '#8c2f39', collar: '#f2ede0',
  face: 'smirk', holding: 'none',
}, [0.58, 0, -1.05], 1.74, 0.26);
const comprador = L.person({
  seed: 9, hat: false, hair: '#4a3a2e', top: '#8a4b3a', topShade: '#6b352a',
  apron: null, buttons: true, zip: false, tie: '#2f3b4a', collar: '#efe6d6',
  face: 'shock', holding: 'none',
}, [-0.58, 0, -1.05], 1.72, 0.24);
const socio = L.person({
  seed: 14, hat: false, hair: '#3a2c22', top: '#4a4a52', topShade: '#33333a',
  apron: null, buttons: true, face: 'down', holding: 'none',
}, [1.95, 0, -2.62], 1.7, 0.22);
// Lustig en la ventana del tren
const fuga = L.person({
  seed: 3, hat: true, hair: '#2a1f19', top: '#3d5a80', topShade: '#2b4260',
  apron: null, buttons: true, zip: false, tie: '#8c2f39', collar: '#f2ede0',
  face: 'smirk', holding: 'none',
}, [-32, 0, -7.5], 1.74, 0.26);
// y en la celda
const preso = L.person({
  seed: 3, hat: false, hair: '#2a1f19', top: '#6a6f77', topShade: '#4e535a',
  apron: null, buttons: true, collar: '#8a8e92',
  face: 'tired', holding: 'none',
}, [63.6, 0, -8.5], 1.72, 0.24);
// y una silueta al pie de la torre, para la escala
const silueta = L.person({
  seed: 21, hat: true, hair: '#3a2a1e', top: '#4a3a2c', topShade: '#352a20',
  apron: null, buttons: false, face: 'down', holding: 'none',
}, [30.6, 0, -12.5], 1.7, 0.22);

// Polvo en el aire de la tarde.
const polvo = L.dust(60, [-2.6, 0.6, -5.2], [2.6, 3.2, 0.4], '#fff0cf', 0.011, 0.45);

// La lluvia, que solo se ve cuando vuelve.
const lluvia = L.rain({count: 380, from: [-3.0, 0.2, -5.0], to: [3.0, 5.0, -1.4], length: 0.4, speed: 9, colour: '#d6e4f7', opacity: 0.45});

// ── rendimiento: no redibujar a una persona si su pose no cambió ───────────
const ultima = new WeakMap();
function act(p, pose) {
  const llave = JSON.stringify(pose, (k, v) => (typeof v === 'number' ? Math.round(v * 10) / 10 : v));
  if (ultima.get(p) === llave) return;
  ultima.set(p, llave);
  L.act(p, pose);
}

// ── los cincuenta y ocho segundos, con cortes secos ────────────────────────
// fade: 0 = ningún fundido cruzado; el corte coincide con cada frase.
L.play({
  seconds: 58,
  fps: 30,
  fade: 0,
  shots: [
    // 1 · 0-3.2 · EXTERIOR: París 1925, la torre entera al amanecer
    {from: 0, to: 3.2, zoom: {start: 1.0, punches: [[0.05, 0.18], [2.2, 0.1]]}, focusOn: () => [32, 7, -15],
     camera(t, k) {
       camera.position.set(...mix([34.6, 2.6, 10.5], [34.2, 2.9, 9.6], smooth(k)));
       camera.lookAt(32, 7.5, -14);
       L.face(silueta);
       act(silueta, {face: 'down', lean: 1, tilt: 2});
     }},
    // 2 · 3.2-6 · EXTERIOR: contrapicado de la torre
    {from: 3.2, to: 6, zoom: {start: 1.25, punches: [[3.3, 0.2], [5.0, 0.12]]}, focusOn: () => [31.5, 9, -15.5],
     camera(t, k) {
       camera.position.set(...mix([29.0, 1.5, 7.5], [28.7, 1.65, 6.8], smooth(k)));
       camera.lookAt(31.2, 9.0, -15);
     }},
    // 3 · 6-9.6 · DESPACHO: el rumor, Poisson niega con la mano
    {from: 6, to: 9.6, zoom: {start: 1.0, punches: [[6.1, 0.22], [8.2, 0.12]]}, focusOn: () => [0, 1.9, -4.5],
     camera(t, k) {
       camera.position.set(...mix([0.25, 1.85, 4.6], [0.2, 1.8, 4.2], smooth(k)));
       camera.lookAt(0.05, 1.65, -3.0);
       L.face(vendedor); L.face(comprador);
       act(vendedor, {face: 'smirk', lean: 2 + 5 * smooth(at(t, 6.4, 7.4)), tilt: -2});
       act(comprador, {face: 'shock', lean: -2, tilt: 3,
                       armL: -40 - 26 * smooth(at(t, 8.0, 9.2))});
     }},
    // 4 · 9.6-11.5 · DESPACHO: Lustig olió el negocio
    {from: 9.6, to: 11.5, zoom: {start: 1.35, punches: [[9.7, 0.2], [10.9, 0.14]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.8, 1.24, 0.55], [0.76, 1.22, 0.36], smooth(k)));
       camera.lookAt(0.58, 1.08, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: -6 + 12 * smooth(at(t, 9.9, 10.7)), lean: 3,
                      blink: t > 10.9 && t < 10.97});
     }},
    // 5 · 11.5-14.2 · DESPACHO: se ajusta la corbata, finge ser director
    {from: 11.5, to: 14.2, zoom: {start: 1.2, punches: [[11.6, 0.22], [13.2, 0.14]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.62, 1.3, 0.9], [0.6, 1.28, 0.7], smooth(k)));
       camera.lookAt(0.58, 1.12, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 3, tilt: 5,
                      reachL: [0.46, 1.02, -0.95]});
     }},
    // 6 · 14.2-17.4 · DESPACHO: Poisson deja el maletín y el fajo sobre la mesa
    // (reemplaza el plano de la hoja en blanco)
    {from: 14.2, to: 17.4, zoom: {start: 1.0, punches: [[14.3, 0.24], [16.4, 0.12]]}, focusOn: () => [-0.4, 1.0, 0.4],
     camera(t, k) {
       camera.position.set(...mix([-1.35, 1.5, 2.0], [-1.15, 1.35, 1.4], smooth(k)));
       camera.lookAt(-0.5, 1.05, 0.4);
       L.face(comprador); L.face(vendedor);
       act(comprador, {face: 'happy', lean: 10 * smooth(at(t, 14.5, 15.3)), tilt: 3,
                       reach: [0.45, 0.9, 0.5], armL: 0});
       act(vendedor, {face: 'smirk', lean: 6, reach: [0.06, 1.05, 0.55]});
     }},
    // 7 · 17.4-20 · DESPACHO: llegan los chatarreros
    {from: 17.4, to: 20, zoom: {start: 1.0, punches: [[17.5, -0.18, 0.6], [18.8, 0.16]]}, focusOn: () => [0, 1.3, -1.8],
     camera(t, k) {
       camera.position.set(...mix([1.0, 1.9, 3.2], [0.8, 1.85, 2.7], smooth(k)));
       camera.lookAt(0.15, 1.3, -1.9);
       L.face(vendedor); L.face(comprador); L.face(socio);
       act(vendedor, {face: 'smirk', lean: 4, armL: -38, wave: 42 + 10 * Math.sin(t * 5)});
       act(comprador, {face: 'down', lean: -3});
       act(socio, {face: 'tired', lean: 2, tilt: 4});
     }},
    // 8 · 20-22.7 · DESPACHO: la maqueta, esto es lo que se subasta
    {from: 20, to: 22.7, zoom: {start: 1.0, punches: [[20.1, 0.28], [21.8, 0.14]]}, focusOn: () => [-0.78, 1.15, 0.45],
     camera(t, k) {
       camera.position.set(...mix([-0.45, 1.5, 1.5], [-0.58, 1.15, 0.8], smooth(k)));
       camera.lookAt(-0.72, 1.12, 0.45);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 10, tilt: 8, reach: [-0.78, 1.3, 0.45]});
       act(comprador, {face: 'down'});
     }},
    // 9 · 22.7-24.2 · DESPACHO: Poisson levanta la mano
    {from: 22.7, to: 24.2, zoom: {start: 1.1, punches: [[22.8, 0.22], [23.7, 0.16]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-0.95, 1.35, 1.25], [-0.85, 1.3, 0.85], smooth(k)));
       camera.lookAt(-0.58, 1.12, -1.05);
       L.face(comprador);
       act(comprador, {face: t > 23.5 ? 'happy' : 'shock',
                       wave: t > 23.2 ? 36 + 8 * Math.sin(t * 9) : undefined,
                       lean: -2 + 4 * smooth(at(t, 23.2, 23.9)), tilt: 4});
       act(vendedor, {face: 'smirk'});
     }},
    // 10 · 24.2-27.7 · SUITE: el trato, el maletín y el fajo cambian de dueño
    {from: 24.2, to: 27.7, zoom: {start: 1.0, punches: [[24.3, 0.26], [26.4, 0.12]]}, focusOn: () => [0.25, 0.95, 0.5],
     camera(t, k) {
       camera.position.set(...mix([0.35, 1.55, 2.1], [0.18, 1.25, 1.35], smooth(k)));
       camera.lookAt(0.2, 1.0, 0.5);
       L.face(vendedor); L.face(comprador);
       act(comprador, {face: 'happy', lean: 10, tilt: 4,
                       reach: [0.45, 0.9, 0.5],
                       armL: t > 26.3 ? -30 : 0});
       act(vendedor, {face: 'smirk', lean: 6, tilt: 6,
                      reach: t > 25.4 ? [0.06, 1.05, 0.55] : undefined});
     }},
    // 11 · 27.7-29.8 · SUITE: Poisson empieza a sospechar
    {from: 27.7, to: 29.8, zoom: {start: 1.5, punches: [[27.8, 0.2], [29.1, 0.12]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-1.0, 1.45, 0.28], [-0.98, 1.42, 0.14], smooth(k)));
       camera.lookAt(-0.58, 1.11, -1.05);
       L.face(comprador);
       act(comprador, {face: 'tired', tilt: -9 + 7 * smooth(at(t, 28.2, 29.0)), lean: -3,
                       blink: t > 29.0 && t < 29.07});
     }},
    // 12 · 29.8-32.7 · SUITE: Lustig se encoge de hombros
    {from: 29.8, to: 32.7, zoom: {start: 1.25, punches: [[29.9, 0.22], [31.6, 0.14]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.86, 1.28, 0.62], [0.82, 1.27, 0.44], smooth(k)));
       camera.lookAt(0.58, 1.09, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 9, lean: 1,
                      armL: -38 - 32 * smooth(at(t, 30.3, 31.1))});
     }},
    // 13 · 32.7-33.9 · TREN: y huyó (de frente, para que se le vea en la ventanilla)
    {from: 32.7, to: 33.9, zoom: {start: 1.15, punches: [[32.8, 0.2]]}, focusOn: () => [-32, 1.4, -7.0],
     camera(t, k) {
       camera.position.set(...mix([-32.8, 1.95, -0.9], [-32.5, 1.88, -1.6], smooth(k)));
       camera.lookAt(-32, 1.3, -7.2);
       L.face(fuga);
       act(fuga, {face: 'smirk', tilt: 3, lean: 2});
     }},
    // 14 · 33.9-36.2 · SUITE: Poisson, la vergüenza
    {from: 33.9, to: 36.2, zoom: {start: 1.2, punches: [[34.0, 0.24], [35.4, 0.14]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-1.0, 1.34, 0.85], [-0.9, 1.3, 0.6], smooth(k)));
       camera.lookAt(-0.58, 1.1, -1.05);
       L.face(comprador);
       act(comprador, {face: 'down', tilt: -13 * smooth(at(t, 34.4, 35.5)), lean: -5});
     }},
    // 15 · 36.2-38.3 · SUITE: el salón vacío, un mes después
    {from: 36.2, to: 38.3, zoom: {start: 1.0, punches: [[36.3, -0.16, 0.5], [37.4, 0.14]]}, focusOn: () => [-0.5, 1.2, -1.3],
     camera(t, k) {
       camera.position.set(...mix([0.55, 1.75, 3.0], [0.45, 1.7, 2.7], smooth(k)));
       camera.lookAt(-0.35, 1.35, -1.8);
       L.face(comprador);
       act(comprador, {face: 'tired', lean: -4, tilt: -4});
       act(vendedor, {face: 'smirk', lean: 0, tilt: 0, armL: 0});
     }},
    // 16 · 38.3-40.7 · SUITE: vuelve y vende la torre otra vez
    {from: 38.3, to: 40.7, zoom: {start: 1.35, punches: [[38.4, 0.3], [40.0, 0.18]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.8, 1.24, 0.45], [0.76, 1.23, 0.24], smooth(k)));
       camera.lookAt(0.58, 1.09, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 2, lean: 5,
                      armL: -46 - 24 * Math.sin(t * 7),
                      blink: t > 39.6 && t < 39.67});
     }},
    // 17 · 40.7-44 · SUITE: esta vez sí lo denuncia
    {from: 40.7, to: 44, zoom: {start: 1.15, punches: [[40.8, 0.24], [42.6, 0.14]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-1.05, 1.42, 0.75], [-0.95, 1.38, 0.42], smooth(k)));
       camera.lookAt(-0.58, 1.1, -1.05);
       L.face(comprador);
       act(comprador, {face: 'angry', tilt: 3 - 7 * smooth(at(t, 41.4, 42.2)), lean: -3,
                       armL: -58 - 26 * smooth(at(t, 42.0, 42.8))});
     }},
    // 18 · 44-47.3 · DESPACHO: el fajo en la mesa y la torre intacta en la ventana
    {from: 44, to: 47.3, zoom: {start: 1.0, punches: [[44.1, -0.16, 0.55], [46.2, 0.12]]}, focusOn: () => [0.2, 1.4, -1.0],
     camera(t, k) {
       camera.position.set(...mix([0.5, 2.05, 3.5], [0.3, 2.0, 3.0], smooth(k)));
       camera.lookAt(0.2, 1.5, -1.2);
       L.face(vendedor); L.face(comprador);
       act(vendedor, {face: 'smirk', lean: 1, armL: 0});
       act(comprador, {face: 'down', lean: -2});
     }},
    // 19 · 47.3-50 · CELDA: Alcatraz, 1935, los barrotes delante
    {from: 47.3, to: 50, zoom: {start: 1.0, punches: [[47.4, 0.2], [48.8, 0.12]]}, focusOn: () => [63.6, 1.1, -8.5],
     camera(t, k) {
       camera.position.set(...mix([62.4, 1.65, -0.4], [62.9, 1.55, -1.4], smooth(k)));
       camera.lookAt(63.6, 1.15, -8);
       L.face(preso);
       act(preso, {face: 'tired', lean: -3, tilt: 2,
                   blink: t > 48.6 && t < 48.67});
     }},
    // 20 · 50-51.5 · CELDA: murió aquí
    {from: 50, to: 51.5, zoom: {start: 1.35, punches: [[50.1, 0.18]]}, focusOn: () => [63.6, 1.15, -8.5],
     camera(t, k) {
       camera.position.set(...mix([63.1, 1.42, -1.2], [63.25, 1.38, -1.8], smooth(k)));
       camera.lookAt(63.6, 1.15, -8);
       L.face(preso);
       act(preso, {face: 'tired', tilt: -8, lean: -2});
     }},
    // 21 · 51.5-53.7 · DESPACHO de noche: la torre sigue en pie
    {from: 51.5, to: 53.7, zoom: {start: 1.0, punches: [[51.6, 0.16]], creep: 0.2}, focusOn: () => [0, 2.7, -6.6],
     camera(t, k) {
       camera.position.set(...mix([0.0, 2.5, 0.85], [0.0, 2.5, 0.8], smooth(k)));
       camera.lookAt(0, 2.74, -6.6);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 2, lean: 1});
     }},
    // 22 · 53.7-58 · EXTERIOR al anochecer: retrocede y cierra el bucle
    {from: 53.7, to: 58, zoom: {start: 1.0, punches: [[53.8, 0.12]], creep: 0.22}, focusOn: () => [32, 7, -15],
     camera(t, k) {
       camera.position.set(...mix([34.3, 2.85, 9.9], [35.5, 3.15, 11.8], smooth(k)));
       camera.lookAt(32, 7.4, -14);
     }},
  ],
  world(t) {
    // la luz del techo respira apenas
    bombilla.intensity = 0.5 + 0.05 * Math.sin(t * 1.7);
    // la lluvia solo durante el regreso
    if (lluvia) lluvia.visible = t > 37.9 && t < 47.3;
    // el humo del tren sube y se deshace
    for (let i = 0; i < humo.length; i++) {
      const p = (t * 0.55 + i / humo.length) % 1;
      humo[i].position.set(-33.8 + p * 1.6, 3.3 + p * 2.6, -7.2);
      humo[i].scale.setScalar(0.7 + p * 1.1);
      humo[i].material.opacity = 0.5 * (1 - p);
    }
    // los postes pasan: el tren va andando
    const paso = (t * 2.2) % 5.2;
    poste1.position.x = -37 + paso;
    poste2.position.x = -37 + ((paso + 2.6) % 5.2);
    // el polvo de la tarde, para que nada esté quieto
    polvo.position.y = 0.04 * Math.sin(t * 0.6);
    // de noche: baja el sol, la torre de la ventana se enciende
    const noche = t > 51.3 ? 1 : 0;
    sol.intensity = 1.2 - 0.72 * noche;
    frio.intensity = 0.32 + 0.1 * noche;
    ventana.material.color.setRGB(1.06 - 0.06 * noche, 1.06 - 0.22 * noche, 1.06 - 0.52 * noche);
    cielo.material.color.setRGB(1 - 0.48 * noche, 1 - 0.52 * noche, 1 - 0.6 * noche);
    // la torre se queda encendida: al anochecer sube de brillo en vez de apagarse
    torreBig.material.color.setRGB(1 + 1.0 * noche, 1 + 0.55 * noche, 1 + 0.15 * noche);
  },
});
