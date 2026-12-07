// «El hombre que vendió la Torre Eiffel» · 58 s · 23 planos
// Guion: guiones/torre-eiffel-58s.md
// Hecho real: París, 1925. Victor Lustig vendió la Torre Eiffel como chatarra y
// volvió un mes después a venderla otra vez. Las caras y los gestos son inventados.
//
// Un solo decorado (el despacho del hotel) y la cámara viajando por él.
// Sin Blender: three.js en un navegador oculto.

import {makeLook} from '/cartoon/look.js';

const L = makeLook({
  bg: '#e7d6bb', fog: '#e8d5b6', fogDensity: 0.010, exposure: 0.95,
  bloom: [0.26, 0.42, 0.95], blur: 6.0, focus: 3.0, fov: 50, lineWidth: 2.6, seed: 7,
});
const {THREE, scene, camera, tex, line, brush, paint, add, box, at, mix, smooth} = L;

// ── el suelo y la pared ────────────────────────────────────────────────────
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
box(0.07, 3.1, 0.08, paint({color: '#d6bd98'}), [0, 2.4, -6.47], 0.01);
for (const y of [1.62, 3.18]) box(2.2, 0.07, 0.08, paint({color: '#d6bd98'}), [0, y, -6.47], 0.01);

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

// la maqueta de la torre sobre la mesa
const metal = paint({color: '#8d6a3f'});
box(0.26, 0.02, 0.26, metal, [-0.78, 0.84, 0.45], 0.005);
for (const [sx, sz] of [[-0.09, -0.09], [0.09, -0.09], [-0.09, 0.09], [0.09, 0.09]]) {
  box(0.022, 0.5, 0.022, metal, [-0.78 + sx, 1.09, 0.45 + sz], 0.004);
}
box(0.1, 0.03, 0.1, metal, [-0.78, 1.35, 0.45], 0.005);
box(0.04, 0.26, 0.04, metal, [-0.78, 1.49, 0.45], 0.004);

// la lámpara del escritorio
box(0.18, 0.035, 0.18, paint({color: '#a98a52'}), [-1.12, 0.85, 0.05], 0.01);
box(0.05, 0.56, 0.05, paint({color: '#a98a52'}), [-1.12, 1.13, 0.05], 0.01);
const pantalla = add(new THREE.BoxGeometry(0.46, 0.28, 0.46),
  new THREE.MeshBasicMaterial({color: '#ffe7b8', toneMapped: false}),
  [-1.12, 1.51, 0.05], [0, 0, 0], false);
const bombilla = new THREE.PointLight('#ffd79a', 0.95, 8, 2);
bombilla.position.set(-1.12, 1.44, 0.05);
scene.add(bombilla);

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

// ── la luz ─────────────────────────────────────────────────────────────────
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

// ── los cincuenta y ocho segundos ──────────────────────────────────────────
L.play({
  seconds: 58,
  fps: 30,
  fade: 0.2,
  captions: [
    [0.10, 1.05, 'París, 1925.'],
    [1.15, 2.15, 'Un hombre vendió'],
    [2.20, 3.10, 'la Torre Eiffel.'],
    [3.20, 4.10, 'Y no era'],
    [4.15, 5.00, 'suya.'],
    [5.10, 6.00, 'Ni un tornillo.'],
    [6.10, 7.00, 'Mantenerla costaba'],
    [7.05, 8.00, 'una fortuna.'],
    [8.10, 9.00, 'Y corría un rumor:'],
    [9.05, 10.00, 'la iban a'],
    [10.05, 11.00, 'demoler.'],
    [11.10, 12.20, 'Victor Lustig'],
    [12.25, 13.20, 'olió negocio.'],
    [13.30, 14.30, 'Se hizo pasar'],
    [14.35, 15.40, 'por director.'],
    [15.50, 16.50, 'Mandó cartas'],
    [16.55, 17.60, 'con membretes'],
    [17.65, 18.60, 'falsos.'],
    [18.70, 19.70, 'A seis'],
    [19.75, 20.70, 'chatarreros.'],
    [20.80, 21.80, 'Los citó'],
    [21.85, 22.80, 'en un hotel'],
    [22.85, 23.70, 'de lujo.'],
    [23.80, 24.80, 'El gobierno'],
    [24.85, 25.80, 'subasta'],
    [25.85, 26.80, 'la torre.'],
    [26.90, 27.90, 'Ganó André'],
    [27.95, 28.90, 'Poisson.'],
    [29.00, 30.00, 'Pagó en'],
    [30.05, 31.00, 'efectivo.'],
    [31.10, 32.10, 'Y un soborno'],
    [32.15, 33.10, 'para callarlo.'],
    [33.20, 34.20, 'Poisson empezó'],
    [34.25, 35.20, 'a sospechar.'],
    [35.30, 36.30, 'Lustig le dijo'],
    [36.35, 37.40, 'que él también'],
    [37.45, 38.40, 'había sobornado.'],
    [38.50, 39.40, 'Y huyó.'],
    [39.50, 40.50, 'Poisson no lo'],
    [40.55, 41.50, 'denunció.'],
    [41.60, 42.60, 'Le daba'],
    [42.65, 43.60, 'vergüenza.'],
    [43.70, 44.70, 'Un mes después'],
    [44.75, 45.60, 'volvió.'],
    [45.70, 46.80, 'Y vendió la torre'],
    [46.85, 47.70, 'otra vez.'],
    [47.80, 48.80, 'Este sí'],
    [48.85, 49.70, 'denunció.'],
    [49.80, 50.80, 'Pero Lustig ya'],
    [50.85, 51.70, 'estaba en'],
    [51.75, 52.70, 'América.'],
    [52.80, 53.80, 'En 1935'],
    [53.85, 54.80, 'lo atraparon.'],
    [54.90, 56.30, 'Nunca pagó'],
    [56.35, 58.00, 'por la torre.'],
  ],
  shots: [
    // 1 · 0-3 · el despacho entero, con la torre en la ventana
    {from: 0, to: 3, zoom: {start: 1.0, punches: [[0.05, 0.22], [2.3, 0.1]]}, focusOn: () => [0, 1.9, -4.5],
     camera(t, k) {
       camera.position.set(...mix([0.25, 1.85, 4.6], [0.2, 1.8, 4.2], smooth(k)));
       camera.lookAt(0.05, 1.65, -3.0);
       L.face(vendedor); L.face(comprador);
       act(vendedor, {face: 'smirk', lean: 2 + 5 * smooth(at(t, 0.4, 1.4)), tilt: -2});
       act(comprador, {face: 'shock', lean: -2, tilt: 3});
     }},
    // 2 · 3-5.5 · primer plano del vendedor
    {from: 3, to: 5.5, zoom: {start: 1.3, punches: [[3.1, 0.2], [4.7, 0.14]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.8, 1.24, 0.55], [0.76, 1.22, 0.36], smooth(k)));
       camera.lookAt(0.58, 1.08, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 4 + 5 * smooth(at(t, 3.3, 3.9)), lean: 6, armL: -30,
                      blink: t > 4.6 && t < 4.67});
       act(comprador, {face: 'shock'});
     }},
    // 3 · 5.5-8 · la ventana y la torre
    {from: 5.5, to: 8, zoom: {start: 1.0, punches: [[5.6, -0.16, 0.6], [7.2, 0.18]]}, focusOn: () => [0, 2.7, -6.6],
     camera(t, k) {
       camera.position.set(...mix([0.0, 2.55, 0.9], [-0.05, 2.57, 0.55], smooth(k)));
       camera.lookAt(0, 2.72, -6.6);
       L.face(vendedor); L.face(comprador);
       act(vendedor, {lean: 3, tilt: 2});
       act(comprador, {face: 'down', tilt: -6});
     }},
    // 4 · 8-10.5 · el rumor: el comprador niega con la mano
    {from: 8, to: 10.5, zoom: {start: 1.0, punches: [[8.1, 0.24], [9.8, 0.12]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-0.8, 1.28, 0.55], [-0.76, 1.26, 0.34], smooth(k)));
       camera.lookAt(-0.58, 1.08, -1.05);
       L.face(comprador);
       act(comprador, {face: 'shock', tilt: 6 - 11 * smooth(at(t, 8.6, 9.4)), lean: -4,
                       armL: -48 - 22 * smooth(at(t, 9.3, 10.1))});
       act(vendedor, {face: 'smirk'});
     }},
    // 5 · 10.5-13 · la idea: Lustig levanta la vista
    {from: 10.5, to: 13, zoom: {start: 1.45, punches: [[10.6, 0.22], [12.2, 0.16]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.82, 1.26, 0.3], [0.8, 1.25, 0.16], smooth(k)));
       camera.lookAt(0.58, 1.09, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: -7 + 13 * smooth(at(t, 10.8, 11.6)), lean: 2,
                      blink: t > 11.9 && t < 11.97});
     }},
    // 6 · 13-15.5 · se hace pasar por director: se ajusta la corbata
    {from: 13, to: 15.5, zoom: {start: 1.2, punches: [[13.1, 0.22], [14.7, 0.14]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.62, 1.3, 0.9], [0.6, 1.28, 0.7], smooth(k)));
       camera.lookAt(0.58, 1.12, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 3, tilt: 5,
                      reachL: [0.58 - 0.12, 1.02, -0.95]});
     }},
    // 7 · 15.5-18 · las cartas: la mano va a la carpeta
    {from: 15.5, to: 18, zoom: {start: 1.0, punches: [[15.6, 0.26], [17.2, 0.14]]}, focusOn: () => [0.78, 0.95, 0.45],
     camera(t, k) {
       camera.position.set(...mix([0.55, 1.45, 1.6], [0.5, 1.2, 0.75], smooth(k)));
       camera.lookAt(0.72, 0.95, 0.45);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 10 * smooth(at(t, 15.7, 16.4)), tilt: 12,
                      reach: [0.78, 0.9, 0.45]});
     }},
    // 8 · 18-20.5 · llegan los chatarreros: abre el plano
    {from: 18, to: 20.5, zoom: {start: 1.0, punches: [[18.1, -0.18, 0.6], [19.6, 0.16]]}, focusOn: () => [0, 1.3, -1.8],
     camera(t, k) {
       camera.position.set(...mix([1.0, 1.9, 3.2], [0.8, 1.85, 2.7], smooth(k)));
       camera.lookAt(0.15, 1.3, -1.9);
       L.face(vendedor); L.face(comprador); L.face(socio);
       act(vendedor, {face: 'smirk', lean: 4, armL: -38, wave: 42 + 10 * Math.sin(t * 5)});
       act(comprador, {face: 'down', lean: -3});
       act(socio, {face: 'tired', lean: 2, tilt: 4});
     }},
    // 9 · 20.5-23 · la maqueta: esto es lo que se subasta
    {from: 20.5, to: 23, zoom: {start: 1.0, punches: [[20.6, 0.28], [22.2, 0.14]]}, focusOn: () => [-0.78, 1.15, 0.45],
     camera(t, k) {
       camera.position.set(...mix([-0.45, 1.5, 1.5], [-0.58, 1.15, 0.8], smooth(k)));
       camera.lookAt(-0.72, 1.12, 0.45);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 10, tilt: 8, reach: [-0.78, 1.3, 0.45]});
       act(comprador, {face: 'down'});
     }},
    // 10 · 23-25.5 · Poisson levanta la mano
    {from: 23, to: 25.5, zoom: {start: 1.1, punches: [[23.1, 0.22], [24.6, 0.16]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-0.95, 1.35, 1.25], [-0.85, 1.3, 0.85], smooth(k)));
       camera.lookAt(-0.58, 1.12, -1.05);
       L.face(comprador);
       act(comprador, {face: t > 24.3 ? 'happy' : 'shock',
                       wave: t > 24.0 ? 36 + 8 * Math.sin(t * 9) : undefined,
                       lean: -2 + 4 * smooth(at(t, 24.0, 24.7)), tilt: 4});
       act(vendedor, {face: 'smirk'});
     }},
    // 11 · 25.5-28 · el pago: el maletín en la mesa
    {from: 25.5, to: 28, zoom: {start: 1.0, punches: [[25.6, 0.3], [27.2, 0.12]]}, focusOn: () => [0.78, 0.95, 0.45],
     camera(t, k) {
       camera.position.set(...mix([0.4, 1.38, 1.35], [0.5, 1.12, 0.72], smooth(k)));
       camera.lookAt(0.78, 0.95, 0.45);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 8, tilt: 12, reach: [0.78, 0.9, 0.45]});
       act(comprador, {face: 'happy', lean: 3});
     }},
    // 12 · 28-30.5 · el soborno: aparece el segundo sobre
    {from: 28, to: 30.5, zoom: {start: 1.35, punches: [[28.1, 0.2], [29.7, 0.14]]}, focusOn: () => [0.78, 0.95, 0.45],
     camera(t, k) {
       camera.position.set(...mix([0.62, 1.3, 0.95], [0.6, 1.28, 0.75], smooth(k)));
       camera.lookAt(0.78, 0.98, 0.45);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 9, tilt: 10, reach: [0.9, 0.92, 0.55]});
     }},
    // 13 · 30.5-33 · la sospecha
    {from: 30.5, to: 33, zoom: {start: 1.55, punches: [[30.6, 0.2], [32.2, 0.12]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-1.0, 1.45, 0.28], [-0.98, 1.42, 0.14], smooth(k)));
       camera.lookAt(-0.58, 1.11, -1.05);
       L.face(comprador);
       act(comprador, {face: 'tired', tilt: -9 + 7 * smooth(at(t, 30.9, 31.8)), lean: -3,
                       blink: t > 32.2 && t < 32.27});
     }},
    // 14 · 33-35.5 · el encogimiento de hombros
    {from: 33, to: 35.5, zoom: {start: 1.25, punches: [[33.1, 0.22], [34.6, 0.14]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.86, 1.28, 0.62], [0.82, 1.27, 0.44], smooth(k)));
       camera.lookAt(0.58, 1.09, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 9, lean: 1,
                      armL: -38 - 32 * smooth(at(t, 33.5, 34.3))});
     }},
    // 15 · 35.5-38 · huye: el despacho se queda solo
    {from: 35.5, to: 38, zoom: {start: 1.0, punches: [[35.6, -0.16, 0.5], [37.2, 0.14]]}, focusOn: () => [-0.5, 1.2, -1.3],
     camera(t, k) {
       camera.position.set(...mix([0.55, 1.75, 3.0], [0.45, 1.7, 2.7], smooth(k)));
       camera.lookAt(-0.35, 1.35, -1.8);
       L.face(comprador);
       act(comprador, {face: 'tired', lean: -4, tilt: -4});
       act(vendedor, {face: 'smirk', lean: 0, tilt: 0, armL: 0});
     }},
    // 16 · 38-40.5 · la vergüenza: baja la cabeza
    {from: 38, to: 40.5, zoom: {start: 1.2, punches: [[38.1, 0.24], [39.7, 0.14]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-1.0, 1.34, 0.85], [-0.9, 1.3, 0.6], smooth(k)));
       camera.lookAt(-0.58, 1.1, -1.05);
       L.face(comprador);
       act(comprador, {face: 'down', tilt: -13 * smooth(at(t, 38.5, 39.6)), lean: -5});
     }},
    // 17 · 40.5-43 · la lluvia: vuelve bajo el agua
    {from: 40.5, to: 43, zoom: {start: 1.0, punches: [[40.6, 0.2], [42.2, 0.14]]}, focusOn: () => [0, 2.0, -5.0],
     camera(t, k) {
       camera.position.set(...mix([0.15, 1.95, 2.9], [0.1, 1.9, 2.5], smooth(k)));
       camera.lookAt(0.08, 1.8, -4.6);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', lean: 2, tilt: 3});
       act(comprador, {face: 'tired'});
     }},
    // 18 · 43-45.5 · la segunda venta: el mismo gesto, más rápido
    {from: 43, to: 45.5, zoom: {start: 1.35, punches: [[43.1, 0.3], [44.7, 0.18]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.8, 1.24, 0.45], [0.76, 1.23, 0.24], smooth(k)));
       camera.lookAt(0.58, 1.09, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 2, lean: 5,
                      armL: -46 - 24 * Math.sin(t * 7),
                      blink: t > 44.3 && t < 44.37});
     }},
    // 19 · 45.5-48 · esta vez sí lo denuncia
    {from: 45.5, to: 48, zoom: {start: 1.15, punches: [[45.6, 0.24], [47.1, 0.14]]}, focusOn: () => [-0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([-1.05, 1.42, 0.75], [-0.95, 1.38, 0.42], smooth(k)));
       camera.lookAt(-0.58, 1.1, -1.05);
       L.face(comprador);
       act(comprador, {face: 'angry', tilt: 3 - 7 * smooth(at(t, 46.0, 46.8)), lean: -3,
                       armL: -58 - 26 * smooth(at(t, 46.6, 47.4))});
     }},
    // 20 · 48-50.5 · el despacho vacío, la torre intacta
    {from: 48, to: 50.5, zoom: {start: 1.0, punches: [[48.1, -0.2, 0.55], [49.5, 0.12]]}, focusOn: () => [0, 2.5, -5.5],
     camera(t, k) {
       camera.position.set(...mix([0.08, 2.2, 2.9], [0.04, 2.16, 2.5], smooth(k)));
       camera.lookAt(0.04, 2.25, -4.2);
       L.face(vendedor); L.face(comprador);
       act(vendedor, {face: 'smirk', lean: 1, armL: 0});
       act(comprador, {face: 'tired', lean: -1});
     }},
    // 21 · 50.5-53 · lo atrapan: primer plano, luz de lámpara
    {from: 50.5, to: 53, zoom: {start: 1.4, punches: [[50.6, 0.26], [52.1, 0.16]]}, focusOn: () => [0.58, 1.1, -1.05],
     camera(t, k) {
       camera.position.set(...mix([0.9, 1.27, 0.14], [0.87, 1.26, 0.02], smooth(k)));
       camera.lookAt(0.58, 1.08, -1.05);
       L.face(vendedor);
       act(vendedor, {face: 'shock', tilt: -2, lean: 0, blink: t > 50.9 && t < 50.97});
     }},
    // 22 · 53-55.5 · el salón a oscuras: la lámpara se apaga
    {from: 53, to: 55.5, zoom: {start: 1.0, punches: [[53.1, 0.18], [54.6, 0.1]]}, focusOn: () => [-1.12, 1.3, 0.05],
     camera(t, k) {
       camera.position.set(...mix([-0.2, 1.6, 1.7], [-0.5, 1.5, 1.15], smooth(k)));
       camera.lookAt(-0.9, 1.25, 0.05);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 3, lean: 1});
     }},
    // 23 · 55.5-58 · la torre de noche, y el bucle
    {from: 55.5, to: 58, zoom: {start: 1.0, punches: [[55.6, 0.16]], creep: 0.26}, focusOn: () => [0, 2.7, -6.6],
     camera(t, k) {
       camera.position.set(...mix([0.0, 2.5, 0.85], [0.0, 2.5, 0.78], smooth(k)));
       camera.lookAt(0, 2.74, -6.6);
       L.face(vendedor);
       act(vendedor, {face: 'smirk', tilt: 2, lean: 1});
     }},
  ],
  world(t) {
    // la lámpara respira y se apaga entre 53 y 55
    const apagada = t > 52.8 && t < 56 ? Math.min(1, (t - 52.8) / 1.6) : 0;
    bombilla.intensity = (0.95 - 0.78 * apagada) * (0.96 + 0.04 * Math.sin(t * 1.7));
    // la lluvia solo durante la vuelta
    if (lluvia) lluvia.visible = t > 40.2 && t < 46;
    // de noche, baja el sol y la torre se enciende
    const noche = t > 52.5 ? 1 : 0;
    sol.intensity = 1.2 - 0.85 * noche;
    ventana.material.color.setRGB(1.06 - 0.06 * noche, 1.06 - 0.22 * noche, 1.06 - 0.52 * noche);
    // el polvo sube, para que nada esté quieto
    polvo.position.y = 0.04 * Math.sin(t * 0.6);
  },
});
