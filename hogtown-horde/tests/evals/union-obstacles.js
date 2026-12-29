// "There are no baggage buggies in union, remove that. There are no scaffolds. Replace with caution wet signs, homeless people and their belongings - suitcases, shopping carts"
const { open, check, info, finish } = require('../lib');
finish(async () => {
  const g = await open({ q: 'nosound', start: 'inside', seed: 7, hz: 40 }), r = await g.page.evaluate(async () => { await T.play('inside'); const g = __hogtown, S = g.S, kinds = {}, bad = [], blocked = []; let laps = 0, people = 0, close = 0, leapt = 0; const t0 = T.real();
    while (laps < 6 && T.real() - t0 < 55000) { S.gap = 80; g.P.inv = 1e9; if (!g.IN.on || g.IN.prog > g.IN.total - 25) { laps++; S.mode = 'over'; document.getElementById('again').click(); S.dist = 1500; S.nextRow += 1500; } if (!(S.dist % 7 | 0)) g.P.lane = Math.random() * 3 | 0; T.step();
      for (const e of g.ents()) { if (e.leap && e.leap.o && e.leap.o.person) leapt++; if (e.person && !e.__c) { e.__c = 1; people++; const row = g.ents().filter(o => o !== e && o.hint && !o.vs && Math.abs(o.z - e.z) < 4).map(o => o.lane); if (new Set(row.concat(e.lane)).size > 2) blocked.push([e.prop, row]); }
        if (e.__s) continue; e.__s = 1; const k = e.prop || e.look || e.type; kinds[k] = (kinds[k] || 0) + 1; if (['scaffold', 'tram', 'cyclist', 'coyote', 'pit'].includes(e.type) || ['cart', 'bags', 'bench'].includes(e.look)) bad.push(k); } }
    return { laps, kinds, bad, people, blocked, leapt, station: g.models().includes('station') }; });
  info.seen = r.kinds; check('the modelled props loaded', r.station); check('no baggage carts, scaffolds, streetcars, bikes, coyotes or road pits indoors', !r.bad.length, r.bad);
  for (const k of ['wet', 'Cases', 'CartLoad']) check(k + ' turns up', r.kinds[k] > 0, r.kinds[k]); check('people sheltering turn up', r.people > 0, r.people); check('there is always a lane round a person', !r.blocked.length, r.blocked); check('zombies never leap over a person', !r.leapt);
  // how people are treated: cannot be jumped, shot, or farmed for a close-call bonus
  const h = await g.page.evaluate(async () => { const g = __hogtown, S = g.S, o = {}; await T.play('inside'); const clear = () => { for (const e of g.ents()) e.z = 50; S.nextRow = 1e9; T.step(3); }; clear(); S.dist = 600; g.P.lane = 1; T.step(40);
    const e = g.add('car', 1, -14, { look: 'prop', prop: 'CampA', kind: 'person', person: true, hw: 0.86, len: 1.1, y1: 3, judged: true, hint: 'x' }); S.pucks = 3; S.cool = 0; const k = S.kills, sc = S.bonus; g.shoot(); T.step(60); o.shot = [S.kills - k, !!e.dead, S.bonus - sc]; return o; });
  check('a puck does nothing to a person', h.shot[0] === 0 && !h.shot[1] && h.shot[2] === 0, h.shot); check('no errors', !g.errs.length, g.errs[0]); await g.close();
});
