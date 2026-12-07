// The quick draw: every frame of a Short drawn by three.js in a headless browser, then joined into a video.
//   node render.mjs <scene folder> <out folder>                  the whole Short
//   node render.mjs <scene folder> <out folder> --stills 1.5,4   only these moments, in seconds ("auto": the middle of every shot)
// The scene folder (scene.glb, scene.json) is written by run.py --fast; you normally never call this file yourself.
import {spawn, spawnSync} from 'node:child_process';
import {createServer} from 'node:http';
import {readFile, mkdir, writeFile, rm, mkdtemp} from 'node:fs/promises';
import {existsSync, readFileSync} from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [sceneArg, outArg, ...rest] = process.argv.slice(2);
if (!sceneArg || !outArg) { console.error('usage: node render.mjs <scene folder> <out folder> [--stills 1.5,4]'); process.exit(2); }
const sceneDir = path.resolve(sceneArg), outDir = path.resolve(outArg);
const stillsArg = rest.includes('--stills') ? rest[rest.indexOf('--stills') + 1] || 'auto' : null;
const info = JSON.parse(readFileSync(path.join(sceneDir, 'scene.json'), 'utf8'));

function findBrowser() {
  if (process.env.CHROME && existsSync(process.env.CHROME)) return process.env.CHROME;
  const places = {
    darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
             '/Applications/Chromium.app/Contents/MacOS/Chromium', '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'],
    win32: ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
            'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', 'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'],
    linux: ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium', '/usr/bin/microsoft-edge'],
  }[process.platform] || [];
  return places.find(existsSync) || null;
}
const chrome = findBrowser();
if (!chrome) {
  console.error('=== NO BROWSER FOUND: the quick draw needs Chrome, Edge or Chromium (all free). Install one, or set the CHROME environment variable to its program. ===');
  process.exit(3);
}
if (typeof WebSocket === 'undefined') { console.error('=== Node 22 or newer is needed for the quick draw (this is ' + process.version + ') ==='); process.exit(3); }

const types = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary'};
const server = createServer(async (req, res) => {
  try {
    const asked = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    const base = asked.startsWith('/scene/') ? sceneDir : here;
    const file = path.join(base, asked.startsWith('/scene/') ? asked.slice(7) : asked);
    if (!file.startsWith(base)) throw new Error('outside');
    const body = await readFile(file);
    res.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'});
    res.end(body);
  } catch { res.writeHead(404); res.end(); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

// A profile folder of its own, so the browser the user has open is never touched.
const profile = await mkdtemp(path.join(os.tmpdir(), 'blender-shorts-browser-'));
const flags = ['--headless=new', `--user-data-dir=${profile}`, '--remote-debugging-port=0', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-webgl',
  '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', `--window-size=${info.width},${info.height}`, 'about:blank'];
if (process.platform === 'darwin') flags.splice(3, 0, '--use-angle=metal');
const browser = spawn(chrome, flags, {stdio: 'ignore'});
process.on('exit', () => browser.kill());
const stop = async code => {
  browser.kill(); server.close();
  await new Promise(r => setTimeout(r, 300));
  await rm(profile, {recursive: true, force: true}).catch(() => {});
  process.exit(code);
};

let target;
for (let i = 0; i < 100 && !target; i++) {
  await new Promise(r => setTimeout(r, 200));
  try {
    const debugPort = readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0].trim();
    target = (await (await fetch(`http://127.0.0.1:${debugPort}/json/list`)).json()).find(t => t.type === 'page');
  } catch {}
}
if (!target) { console.error('=== the headless browser did not start: ' + chrome + ' ==='); await stop(1); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r));
let nextId = 1; const waiting = new Map();
ws.addEventListener('message', e => {
  const m = JSON.parse(e.data);
  if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); }
  else if (m.method === 'Runtime.exceptionThrown') console.error('PAGE ERROR', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') console.error('PAGE', m.params.args.map(a => a.value ?? a.description).join(' '));
});
const send = (method, params = {}) => new Promise(resolve => { const id = nextId++; waiting.set(id, resolve); ws.send(JSON.stringify({id, method, params})); });
const evaluate = async expression => {
  const r = await send('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
  if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text);
  return r.result.result.value;
};

await send('Runtime.enable');
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', {width: info.width, height: info.height, deviceScaleFactor: 1, mobile: false});
await send('Page.navigate', {url: `http://127.0.0.1:${port}/index.html`});
const began = Date.now();
for (;;) {
  await new Promise(r => setTimeout(r, 300));
  if (await evaluate('window.READY === true').catch(() => false)) break;
  if (Date.now() - began > 180000) { console.error('=== the page did not get ready in 3 minutes (see PAGE ERROR lines above) ==='); await stop(1); }
}
const graphics = await evaluate("(()=>{const g=document.querySelector('canvas').getContext('webgl2');const e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'unknown'})()");
console.log(`=== ${info.name}: quick draw, ${info.width}x${info.height} | scene ready in ${((Date.now() - began) / 1000).toFixed(1)} s | graphics: ${graphics} ===`);
if (/swiftshader|llvmpipe|software/i.test(graphics)) console.log('=== NOTE: the browser is drawing without the graphics card, so this will be slow ===');

const frameOf = t => Math.max(1, Math.min(info.frames, Math.round(t * info.fps) + 1));
let moments = null;
if (stillsArg) {
  moments = stillsArg === 'auto' ? info.shots.map(s => ((s.start_frame + s.end_frame) / 2 - 1) / info.fps)
                                 : stillsArg.split(',').map(Number).filter(n => !Number.isNaN(n));
}
const out = path.join(outDir, moments ? 'fast-stills' : 'fast-frames');
await rm(out, {recursive: true, force: true});
await mkdir(out, {recursive: true});
const jobs = moments ? moments.map(t => [frameOf(t), `t${t.toFixed(2).padStart(6, '0')}.png`])
                     : Array.from({length: info.frames}, (_, i) => [i + 1, String(i + 1).padStart(4, '0') + '.png']);
const started = Date.now();
for (const [f, name] of jobs) {
  // Read the picture straight from the drawing surface. (A screenshot of the page can lag a frame or two behind.)
  const png = await evaluate(`renderFrame(${f}).then(() => document.getElementById('frame').toDataURL('image/png'))`);
  await writeFile(path.join(out, name), Buffer.from(png.split(',')[1], 'base64'));
  if (moments) console.log(`  still ${name}  ${path.join(out, name)}`);
}
const took = (Date.now() - started) / 1000;
if (moments) {
  console.log(`=== QUICK STILLS done: ${jobs.length} frames in ${took.toFixed(1)} s ===`);
} else {
  console.log(`=== QUICK frames done: ${jobs.length} frames in ${took.toFixed(1)} s (${(took / jobs.length).toFixed(2)} s a frame) ===`);
  const video = path.join(outDir, `${info.name}-fast.mp4`);
  const done = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(info.fps), '-i', path.join(out, '%04d.png'),
    '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', video], {encoding: 'utf8'});
  if (done.error) console.log(`=== ffmpeg not found: the frames are in ${out}; install ffmpeg to join them into a video ===`);
  else console.log(done.status === 0 ? `=== VIDEO ${video} ===` : `ffmpeg failed: ${done.stderr}`);
}
await stop(0);
