// El hombre que vendió la Torre Eiffel · short de 10 s con la skill blender-shorts
// Hecho real: Victor Lustig vendió la Torre Eiffel como chatarra en 1925, y volvió
// un mes después a venderla otra vez.
//
// Se dibuja sin Blender: three.js en un navegador oculto (ver run.py cartoon).

import {makeLook} from '/cartoon/look.js';

// El ambiente: tarde cálida en un despacho de hotel, con niebla suave y brillo.
const L = makeLook({
  bg: '#e7d6bb', fog: '#e8d5b6', fogDensity: 0.013, exposure: 0.95,
  bloom: [0.26, 0.42, 0.95], blur: 6.2, focus: 2.6, fov: 50, lineWidth: 2.6, seed: 11,
});
const {THREE, scene, camera, tex, line, brush, paint, add, box, mix, smooth} = L;

// ── el decorado: un despacho con ventana y la torre al fondo ──────────────
const sueloTex = tex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#8e6a4a';
  g.fillRect(0, 0, w, h);
  for (let i = 0; i <= 6; i++) line(g, 0, i * h / 6, w, i * h / 6, 3, '#6b4c33');
  for (let i = 0; i < 26; i++) line(g, (i * 97) % w, 0, (i * 97) % w, h, 1.4, '#7d5b3f');
}, [3, 4]);
add(new THREE.PlaneGeometry(16, 16), paint({map: sueloTex}), [0, 0, -3], [-Math.PI / 2, 0, 0], false);

const pared = paint({color: '#efe2c8'});
box(13, 5.4, 0.2, pared, [0, 2.7, -6.4]);
box(13, 0.34, 0.34, paint({color: '#cdb894'}), [0, 0.17, -6.2]);
// papel pintado: rayas verticales suaves
for (let i = -5; i <= 5; i++) {
  box(0.06, 4.2, 0.06, paint({color: '#e4d3b4'}), [i * 1.15, 2.4, -6.28]);
}

// la ventana, con la torre recortada contra el cielo
const ventanaTex = tex(512, 768, (g, w, h) => {
  g.fillStyle = '#ffdca8';
  g.fillRect(0, 0, w, h);
  g.fillStyle = '#f8cd90';
  g.fillRect(0, h * 0.58, w, h * 0.42);
  g.fillStyle = '#e8b978';
  for (let i = 0; i < 7; i++) g.fillRect(0, h * (0.6 + i * 0.05), w, h * 0.02);
  g.strokeStyle = '#3b2b22';
  g.lineWidth = 9;
  g.beginPath();
  g.moveTo(w * 0.40, h);
  g.quadraticCurveTo(w * 0.455, h * 0.42, w * 0.475, h * 0.17);
  g.moveTo(w * 0.60, h);
  g.quadraticCurveTo(w * 0.545, h * 0.42, w * 0.525, h * 0.17);
  g.stroke();
  for (let i = 0; i < 4; i++) {
    const y = h * (0.34 + i * 0.16);
    line(g, w * 0.435, y, w * 0.565, y, 5, '#3b2b22');
  }
  line(g, w * 0.5, h * 0.17, w * 0.5, h * 0.03, 5, '#3b2b22');
}, [1, 1]);
const ventana = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 2.7),
  new THREE.MeshBasicMaterial({map: ventanaTex, toneMapped: false}));
ventana.position.set(1.15, 2.15, -6.3);
scene.add(ventana);
ventana.material.color.multiplyScalar(1.05);
// el marco
box(0.1, 2.9, 0.12, paint({color: '#cbb28e'}), [0.16, 2.15, -6.26]);
box(0.1, 2.9, 0.12, paint({color: '#cbb28e'}), [2.14, 2.15, -6.26]);
box(2.1, 0.1, 0.12, paint({color: '#cbb28e'}), [1.15, 3.6, -6.26]);
box(2.1, 0.12, 0.18, paint({color: '#cbb28e'}), [1.15, 0.7, -6.26]);

// la mesa, con su carpeta y su lámpara
const madera = paint({color: '#7b4a2c'});
box(2.4, 0.09, 1.1, madera, [0, 0.78, -0.5]);
for (const sx of [-1, 1]) box(0.1, 0.76, 0.1, madera, [sx * 1.05, 0.38, -0.95]);
box(2.2, 0.5, 0.06, paint({color: '#6b3f24'}), [0, 0.5, -0.02]);
const carpeta = box(0.42, 0.03, 0.3, paint({color: '#d9c79a'}), [0.62, 0.84, -0.42], 0.2);
box(0.3, 0.006, 0.22, paint({color: '#f6efd9'}), [0.62, 0.858, -0.42]);
// lámpara
box(0.16, 0.03, 0.16, paint({color: '#a98a52'}), [-0.85, 0.84, -0.7]);
box(0.05, 0.5, 0.05, paint({color: '#a98a52'}), [-0.85, 1.09, -0.7]);
box(0.44, 0.26, 0.44, new THREE.MeshBasicMaterial({color: '#ffe7b8', toneMapped: false}), [-0.85, 1.44, -0.7], 0.3);
const bombilla = new THREE.PointLight('#ffd79a', 0.9, 6, 2);
bombilla.position.set(-0.85, 1.4, -0.7);
scene.add(bombilla);

// las dos sillas
for (const sx of [-0.58, 0.58]) {
  box(0.5, 0.06, 0.5, paint({color: '#5d4030'}), [sx, 0.46, -1.5]);
  box(0.5, 0.62, 0.06, paint({color: '#5d4030'}), [sx, 0.78, -1.76]);
}

// ── la luz ───────────────────────────────────────────────────────────────
scene.add(new THREE.HemisphereLight('#fff3df', '#8a7a64', 0.95));
const sol = new THREE.DirectionalLight('#ffe2b6', 1.15);
sol.position.set(3.2, 5.2, 3.4);
sol.castShadow = true;
scene.add(sol);
const frio = new THREE.DirectionalLight('#b9cdf0', 0.35);
frio.position.set(-4, 3, 2);
scene.add(frio);

// ── la gente ─────────────────────────────────────────────────────────────
// el vendedor: traje azul, cara de saber algo
const vendedor = L.person({
  seed: 3, hair: '#2a1f19', top: '#3d5a80', topShade: '#2b4260',
  apron: null, buttons: true, zip: false, face: 'smirk', holding: 'none',
}, [0.58, 0, -1.15]);
// el comprador: traje granate, al principio incrédulo
const comprador = L.person({
  seed: 9, hair: '#4a3a2e', top: '#8a4b3a', topShade: '#6b352a',
  apron: null, buttons: true, zip: false, face: 'shock', holding: 'none',
}, [-0.58, 0, -1.15]);

// polvo flotando en el aire de la tarde
L.dust(70, [-2.4, 0.4, -5.2], [2.6, 3.2, 0.6], '#fff0cf', 0.012, 0.5);

// ── los diez segundos ────────────────────────────────────────────────────
L.play({
  seconds: 10,
  fps: 30,
  fade: 0.18,
  captions: [
    [0.10, 0.95, 'Paris, 1925.'],
    [1.00, 1.90, 'A man sold'],
    [1.95, 2.90, 'the Eiffel Tower.'],
    [3.00, 3.95, 'It was not his.'],
    [4.05, 4.95, 'The papers said'],
    [5.00, 5.95, 'it was falling apart,'],
    [6.05, 6.95, 'so he sold it'],
    [7.00, 7.95, 'for scrap metal.'],
    [8.10, 9.05, 'And he got paid.'],
    [9.15, 10.0, 'Twice.'],
  ],
  shots: [
    // 1 · los dos en la mesa: el vendedor se inclina y palmea la carpeta
    {from: 0, to: 2, zoom: {punches: [[0, 0.22], [1.4, 0.12]]}, focusOn: () => vendedor.position.toArray(),
     camera(t, k) {
       camera.position.set(...mix([0.9, 1.42, 2.9], [0.8, 1.38, 2.55], smooth(k)));
       camera.lookAt(0.1, 1.05, -1.1);
       L.face(vendedor); L.face(comprador);
       L.act(vendedor, {lean: 2 + 9 * smooth(at(t, 0.4, 1.1)), tilt: -3, armL: -20});
       L.act(comprador, {lean: -4, tilt: 4});
     }},
    // 2 · primer plano del vendedor, con la ceja levantada
    {from: 2, to: 4, zoom: {start: 1.35, punches: [[2.1, 0.2]]}, focusOn: () => vendedor.position.toArray(),
     camera(t, k) {
       camera.position.set(...mix([0.75, 1.28, 1.5], [0.72, 1.26, 1.32], smooth(k)));
       camera.lookAt(0.58, 1.12, -1.15);
       L.face(vendedor);
       L.act(vendedor, {face: 'smirk', tilt: 5 + 3 * smooth(at(t, 2.2, 2.7)), lean: 6, armL: -34,
                        blink: t > 3.2 && t < 3.27});
     }},
    // 3 · se abre el plano: la ventana con la torre detrás de ellos
    {from: 4, to: 6, zoom: {start: 1.0, punches: [[4.05, -0.18, 0.5]]}, focusOn: () => [1.1, 1.9, -4],
     camera(t, k) {
       camera.position.set(...mix([0.2, 1.62, 3.9], [0.15, 1.66, 4.15], smooth(k)));
       camera.lookAt(0.75, 1.62, -2.6);
       L.face(vendedor); L.face(comprador);
       L.act(comprador, {tilt: -8 - 6 * smooth(at(t, 4.3, 4.9)), lean: -6, face: 'down'});
       L.act(vendedor, {lean: 3, tilt: 2, armL: -16});
     }},
    // 4 · primer plano del comprador: del susto a la sonrisa
    {from: 6, to: 8, zoom: {punches: [[6.05, 0.24], [7.0, 0.14]]}, focusOn: () => comprador.position.toArray(),
     camera(t, k) {
       camera.position.set(...mix([-0.8, 1.3, 1.35], [-0.76, 1.28, 1.2], smooth(k)));
       camera.lookAt(-0.58, 1.1, -1.15);
       L.face(comprador);
       L.act(comprador, {
         face: t > 6.95 ? 'happy' : 'shock',
         tilt: 6 - 2 * smooth(at(t, 6.9, 7.4)),
         lean: -3 + 1 * smooth(at(t, 6.9, 7.4)),
         blink: t > 6.9 && t < 6.97,
       });
     }},
    // 5 · plano final: se dan la mano, y el remate cae en «Twice.»
    {from: 8, to: 10, zoom: {start: 1.0, punches: [[8.15, -0.22, 0.55], [9.2, 0.18]]}, focusOn: () => [0, 1.1, -1.1],
     camera(t, k) {
       camera.position.set(...mix([0.4, 1.45, 3.4], [0.35, 1.48, 3.15], smooth(k)));
       camera.lookAt(0.05, 1.02, -1.2);
       L.face(vendedor); L.face(comprador);
       L.act(vendedor, {face: 'smirk', lean: 4, wave: 34 + 10 * Math.sin(t * 14)});
       L.act(comprador, {face: 'happy', lean: 3, tilt: 3});
     }},
  ],
  world(t) {
    // la lámpara respira, para que nada esté del todo quieto
    bombilla.intensity = 0.86 + 0.06 * Math.sin(t * 1.7);
  },
});

// at(t, a, b): 0 a 1 entre dos tiempos, sin saltos
function at(t, a, b) {
  if (b <= a) return t >= b ? 1 : 0;
  const k = (t - a) / (b - a);
  return k < 0 ? 0 : k > 1 ? 1 : k;
}
