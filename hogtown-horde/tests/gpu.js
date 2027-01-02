// counts what the game asks of a phone's graphics memory: give `count` to addInitScript, then MB() in the page
const { open } = require('./lib');
const count = () => { // adds up every texture, screen buffer and vertex buffer that is live on the graphics card
  const P = WebGL2RenderingContext.prototype, tex = new Map(), bufs = new Map(), rbs = new Map(), at = {}, bb = {}; let unit = 0, rb = null, elem = null;
  { const d = Date.now.bind(Date), b = d(); Date.now = () => b + (d() - b) / 40; } // a slow test machine would lower the picture quality: act like a phone that keeps it
  const wrap = (k, f) => { const o = P[k]; P[k] = function (...a) { const r = o.apply(this, a); f(a); return r; }; }, cur = t => tex.get(at[unit + ':' + (t >= 0x8515 && t <= 0x851A ? 0x8513 : t)]), px = (i, f, t) => i === 0x881A || t === 0x140B ? 8 : i === 0x8814 || t === 0x1406 ? 16 : f === 0x1907 ? 3 : 4;
  wrap('activeTexture', a => { unit = a[0]; }); wrap('bindTexture', a => { at[unit + ':' + a[0]] = a[1]; if (a[1] && !tex.has(a[1])) tex.set(a[1], { lv: {} }); }); wrap('deleteTexture', a => tex.delete(a[0]));
  wrap('texImage2D', a => { const e = cur(a[0]), s = a[5], big = a.length > 8; if (e) e.lv[a[0] + ':' + a[1]] = (big ? a[3] * a[4] : (s.naturalWidth || s.width) * (s.naturalHeight || s.height)) * px(a[2], big ? a[6] : a[3], big ? a[7] : a[4]); }); wrap('generateMipmap', a => { const e = cur(a[0]); if (e) e.mip = true; });
  wrap('bindBuffer', a => { bb[a[0]] = a[1]; }); wrap('bufferData', a => bufs.set(bb[a[0]], typeof a[1] === 'number' ? a[1] : a[1].byteLength)); wrap('deleteBuffer', a => bufs.delete(a[0]));
  wrap('bindRenderbuffer', a => { rb = a[1]; }); wrap('renderbufferStorage', a => rbs.set(rb, a[2] * a[3] * 4)); wrap('renderbufferStorageMultisample', a => rbs.set(rb, a[1] * a[3] * a[4] * (a[2] === 0x881A ? 8 : 4))); wrap('deleteRenderbuffer', a => rbs.delete(a[0]));
  const sum = m => [...m.values()].reduce((x, y) => x + y, 0); window.MB = () => Math.round(([...tex.values()].reduce((x, e) => x + sum(new Map(Object.entries(e.lv))) * (e.mip ? 4 / 3 : 1), 0) + sum(bufs) + sum(rbs)) / 1048576); };
const phone = o => open(Object.assign({ q: 'nosound', hz: 60, size: [412, 840], dpr: 2.6, draw: 'off', seed: 3 }, o));
module.exports = { count, phone };
