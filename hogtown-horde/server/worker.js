// The shared leaderboard: a Cloudflare Worker with a D1 database. See README.md.
//   GET  /board        the top ten
//   POST /start        {} -> {ticket}: signed, says when the run began
//   POST /run          {ticket, player, name, score, dist, place, at} -> {rank, best, board}
//   POST /hide         {score, at, hidden}, with the ADMIN_KEY as a bearer token: takes a row off the board
// A browser game's score can always be faked by someone determined. What this does: refuses runs that are faster or richer than the game allows, tickets that are forged, reused or old, and floods.
const DAY = 86400e3, WINDOW = 600e3, TOP = 10, MAX = { start: 120, run: 60, board: 600 }; // per caller per window; generous because phones on one network share an address
const TOP_SPEED = 22.4, SLACK_S = 6, POINTS_PER_M = 9, POINTS_FREE = 500; // from the game: shared-board checks the speed still holds; a tireless test bot earns 5.5 points a metre
const enc = new TextEncoder(), hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const sha = async s => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));
const hmacKey = s => crypto.subtle.importKey('raw', enc.encode(s), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']);
const unhex = s => new Uint8Array((s.match(/../g) || []).map(x => parseInt(x, 16)));
class No extends Error { constructor(status, code) { super(code); this.status = status; } }

const clean = (v, n) => String(v == null ? '' : v).normalize('NFKC').replace(/[\p{C}\p{Zl}\p{Zp}]/gu, '').replace(/\p{M}{3,}/gu, '').replace(/\s+/g, ' ').trim().slice(0, n);
const RUDE = /fuck|shit|\bcunt|nigg|fagg|\bfag\b|\brape|\brapist|hitler|\bnazi|kike|\bspic\b|chink|\bpaki\b|tranny|retard|whore|bitch|porn/; // the plain cases only: /hide is for the rest
const rude = s => { const t = s.toLowerCase().replace(/[013457@$!|]/g, c => ({ 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's', '!': 'i', '|': 'i' })[c]); return RUDE.test(t) || RUDE.test(t.replace(/[^a-z]/g, '')); };

async function limit(env, req, kind, now) {
  const who = await sha([env.SECRET, Math.floor(now / DAY), Math.floor(now / WINDOW), kind, req.headers.get('CF-Connecting-IP') || ''].join('|'));
  const r = await env.DB.prepare('INSERT INTO hits (who, n, at) VALUES (?1, 1, ?2) ON CONFLICT (who) DO UPDATE SET n = n + 1 RETURNING n').bind(who, now).first();
  if (r.n > MAX[kind]) throw new No(429, 'busy'); }
const board = async env => (await env.DB.prepare('SELECT name, score, place, at FROM scores WHERE hidden = 0 ORDER BY score DESC, at LIMIT ?1').bind(TOP).all()).results;
async function body(req) { const t = await req.text(); if (t.length > 1000) throw new No(413, 'too_big'); let b; try { b = JSON.parse(t || '{}'); } catch (e) { throw new No(400, 'bad_json'); } if (!b || typeof b !== 'object') throw new No(400, 'bad_json'); return b; }
const whole = (v, max) => { if (!Number.isInteger(v) || v < 0 || v > max) throw new No(400, 'bad_number'); return v; };

async function start(env, now) { const id = crypto.randomUUID(), s = now + '.' + id; return { ticket: s + '.' + hex(await crypto.subtle.sign('HMAC', await hmacKey(env.SECRET), enc.encode(s))) }; }
async function run(env, b, now) {
  const [t0, id, sig, extra] = String(b.ticket).split('.'); if (!sig || extra !== undefined || !/^[0-9a-f]{64}$/.test(sig) || !await crypto.subtle.verify('HMAC', await hmacKey(env.SECRET), unhex(sig), enc.encode(t0 + '.' + id))) throw new No(403, 'bad_ticket');
  const secs = (now - +t0) / 1000; if (secs > DAY / 1000) throw new No(403, 'old_ticket');
  const score = whole(b.score, 1e8), dist = whole(b.dist, 1e7); if (!/^[0-9a-f-]{36}$/.test(b.player)) throw new No(400, 'bad_player');
  if (dist > TOP_SPEED * (secs + SLACK_S) || score > dist * POINTS_PER_M + POINTS_FREE || score < dist) throw new No(422, 'not_possible');
  if (!(await env.DB.prepare('INSERT INTO used (run, at) VALUES (?1, ?2) ON CONFLICT DO NOTHING').bind(id, now).run()).meta.changes) throw new No(409, 'already_counted');
  let name = clean(b.name, 16) || 'Runner'; if (rude(name)) name = 'Runner'; const place = clean(b.place, 28), at = Number.isInteger(b.at) && Math.abs(b.at - now) < DAY ? b.at : now, player = await sha('player|' + b.player);
  // the best run stays, under the name it was made with
  await env.DB.prepare('INSERT INTO scores (player, name, score, dist, place, at) VALUES (?1, ?2, ?3, ?4, ?5, ?6) ON CONFLICT (player) DO UPDATE SET name = excluded.name, score = excluded.score, dist = excluded.dist, place = excluded.place, at = excluded.at WHERE excluded.score > scores.score').bind(player, name, score, dist, place, at).run();
  const mine = await env.DB.prepare('SELECT score, at FROM scores WHERE player = ?1').bind(player).first();
  const above = await env.DB.prepare('SELECT COUNT(*) AS n FROM scores WHERE hidden = 0 AND (score > ?1 OR (score = ?1 AND at < ?2))').bind(mine.score, mine.at).first();
  return { rank: above.n + 1, best: mine.score, board: await board(env) }; }
async function hide(env, req, b) { // compared as hashes, so the time taken says nothing about the key
  if (!env.ADMIN_KEY || await sha(req.headers.get('Authorization') || '') !== await sha('Bearer ' + env.ADMIN_KEY)) throw new No(403, 'no');
  return { changed: (await env.DB.prepare('UPDATE scores SET hidden = ?1 WHERE score = ?2 AND at = ?3').bind(b.hidden === false ? 0 : 1, whole(b.score, 1e8), whole(b.at, 1e14)).run()).meta.changes }; }

export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin'), ok = !origin || env.ORIGINS.split(',').includes(origin), path = new URL(req.url).pathname, now = Date.now();
    const head = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', Vary: 'Origin' }; if (origin && ok) Object.assign(head, { 'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Methods': 'GET, POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400' });
    const say = (o, status = 200) => new Response(status === 204 ? null : JSON.stringify(o), { status, headers: head });
    try {
      if (!ok) throw new No(403, 'origin'); if (req.method === 'OPTIONS') return say(null, 204); if (!env.SECRET) throw new No(500, 'not_set_up');
      const at = req.method + ' ' + path;
      if (at === 'GET /board') { await limit(env, req, 'board', now); return say({ board: await board(env) }); }
      if (at === 'POST /start') { await limit(env, req, 'start', now); return say(await start(env, now)); }
      if (at === 'POST /run') { await limit(env, req, 'run', now); return say(await run(env, await body(req), now)); }
      if (at === 'POST /hide') { await limit(env, req, 'run', now); return say(await hide(env, req, await body(req))); }
      throw new No(404, 'not_found');
    } catch (e) { if (!(e instanceof No)) console.error(e); return say({ error: e instanceof No ? e.message : 'server' }, e instanceof No ? e.status : 500); } },
  async scheduled(ev, env) { const old = Date.now() - 2 * DAY; await env.DB.batch([env.DB.prepare('DELETE FROM used WHERE at < ?1').bind(old), env.DB.prepare('DELETE FROM hits WHERE at < ?1').bind(old)]); },
};
