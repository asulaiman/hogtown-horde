// Shared by every eval: serves the game folder, opens it in Chromium with a clock the test steps by hand, and records errors and requests.
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');
const GAME = process.env.GAME_DIR ? path.resolve(process.env.GAME_DIR) : path.resolve(__dirname, '..');
const THREE_DIR = process.env.THREE_DIR || path.join(__dirname, 'node_modules', 'three'); // the game loads three r128 from a CDN; tests use the npm copy so they run offline
if (!fs.existsSync(path.join(THREE_DIR, 'build/three.min.js'))) { console.error('Run "npm install" in hogtown-horde/tests first (or set THREE_DIR to a copy of three@0.128).'); process.exit(2); }
const TYPES = { html: 'text/html', json: 'application/json', jpg: 'image/jpeg', png: 'image/png', mp4: 'audio/mp4', js: 'application/javascript' };
const serve = () => new Promise(ok => { const s = http.createServer((q, r) => { const f = path.join(GAME, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(GAME) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[f.split('.').pop()] || 'application/octet-stream', 'Content-Length': fs.statSync(f).size }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1', () => ok(s)); });

/* open the game. options:
   q       query string ('classic&nosound' = light models, right for logic; 'nosound' = the real thing)
   hz      steps per second of the hand-driven clock; 0 = the browser's own clock
   draw    false = never draw (much faster); true = draw every frame; 'off' = drawing can be toggled with T.draw
   start   saved start, storage: other localStorage values, seed: fixed Math.random, size: [w, h], reduced: reduced motion, block: regex of requests to fail */
async function open(o = {}) {
  o = Object.assign({ q: 'classic&nosound', hz: 60, draw: false, size: [320, 180], start: 'union', storage: {} }, o);
  const server = await serve(), port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage({ viewport: { width: o.size[0], height: o.size[1] }, hasTouch: o.size[0] < 500, reducedMotion: o.reduced ? 'reduce' : 'no-preference', deviceScaleFactor: o.dpr || 1 });
  const errs = [], reqs = [];
  page.on('pageerror', e => errs.push((e.stack || e.message).slice(0, 400)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load|CORS|ERR_/.test(m.text())) errs.push('console: ' + m.text().slice(0, 300)); });
  page.on('request', r => { if (r.url().includes(':' + port)) reqs.push({ at: Date.now(), f: r.url().split(':' + port + '/')[1].split('?')[0] }); });
  const js = p => ({ path: path.join(THREE_DIR, p), contentType: 'application/javascript' });
  await page.route('**/three.min.js', r => r.fulfill(o.draw !== false ? js('build/three.min.js') : { body: fs.readFileSync(path.join(THREE_DIR, 'build/three.min.js'), 'utf8') + ';(()=>{const W=THREE.WebGLRenderer;THREE.WebGLRenderer=function(o){const r=new W(o);r.render=()=>{};return r;};})();', contentType: 'application/javascript' }));
  await page.route('**/examples/js/**', r => r.fulfill(js('examples/js/' + r.request().url().split('/examples/js/')[1])));
  if (o.block) await page.route(u => o.block.test(u.pathname), r => r.abort());
  await page.addInitScript(u => { window.__BOARD_URL = u; }, o.boardUrl || ''); // never the public leaderboard
  await page.addInitScript(o => {
    for (const k in o.storage) if (localStorage.getItem(k) === null) localStorage.setItem(k, o.storage[k]); if (o.start && localStorage.getItem('hogtown-start') === null) localStorage.setItem('hogtown-start', o.start);
    if (o.seed) { let s = o.seed; Math.random = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }
    const T = window.T = { draw: o.draw === true, calls: 0, tris: 0 }, real = performance.now.bind(performance); T.real = real;
    if (o.hz) { let t = 1000, q = []; performance.now = () => t; window.requestAnimationFrame = f => { q.push(f); return q.length; }; T.step = n => { for (let i = 0; i < (n || 1); i++) { t += 1000 / o.hz; const w = q; q = []; for (const f of w) f(t); } }; }
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'clear', 'blitFramebuffer']) { const f = WebGL2RenderingContext.prototype[k]; WebGL2RenderingContext.prototype[k] = function (...a) { if (k[0] === 'd') { T.calls++; T.tris += a[k.startsWith('drawElements') ? 1 : 2] / 3 * (k.endsWith('Instanced') ? a[a.length - 1] : 1); } if (T.draw) return f.apply(this, a); }; }
    const nap = ms => new Promise(r => setTimeout(r, ms)), $ = id => document.getElementById(id);
    T.text = id => $(id).textContent; T.nap = nap;
    T.settle = async () => { const t0 = real(); while (window.__hogtown.loading() && real() - t0 < 80000) { T.step(); await nap(4); } return Math.round(real() - t0); }; // sit through a loading screen
    T.play = async (start, name) => { const g = window.__hogtown; if (g.S.mode !== 'title') { g.S.mode = 'over'; $('rename').click(); } if (start) { const r = document.querySelector('input[value=' + start + ']'); r.checked = true; r.dispatchEvent(new Event('change')); }
      $('pname').value = name || $('pname').value || 'Test'; $('start').click(); await T.settle(); T.step(); if (g.S.mode !== 'play') throw new Error('did not start: ' + g.S.mode); };
    T.until = async (done, each, max) => { let n = 0; const g = window.__hogtown; while (!done()) { if (n++ > (max || 20000)) return false; if (g.loading()) await T.settle(); g.S.gap = 80; g.P.inv = 0; if (each) each(); T.step(); } return true; }; // run on, uncatchable
    T.key = c => { dispatchEvent(new KeyboardEvent('keydown', { code: c })); dispatchEvent(new KeyboardEvent('keyup', { code: c })); };
  }, { storage: o.storage, start: o.start, seed: o.seed, hz: o.hz, draw: o.draw });
  if (o.goto !== false) { await page.goto(`http://127.0.0.1:${port}/index.html?${o.q}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__hogtown, null, { polling: 50 }); }
  return { origin: `http://127.0.0.1:${port}`, page, errs, reqs, port, url: `http://127.0.0.1:${port}/index.html?${o.q}`, close: async () => { await browser.close(); server.close(); } };
}
/* one eval file = one process. check() lines are collected, then printed as one JSON line for run.js */
const checks = [], info = {};
const check = (name, ok, got) => checks.push({ name, ok: !!ok, got: got === undefined ? '' : typeof got === 'string' ? got : JSON.stringify(got) });
const finish = main => main().catch(e => check('ran to the end', false, e.message.slice(0, 300))).then(() => { console.log('RESULT ' + JSON.stringify({ checks, info })); process.exit(checks.every(c => c.ok) ? 0 : 1); });
module.exports = { open, check, info, finish, GAME, THREE_DIR };
