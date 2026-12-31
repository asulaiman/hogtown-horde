// node run.js [--quick] [name ...]   runs the evals in evals/, three at a time, and prints one table. Exit code 1 if anything failed.
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const args = process.argv.slice(2), dir = path.join(__dirname, 'evals'), quick = args.includes('--quick'), names = args.filter(a => a[0] !== '-');
const SLOW = ['difficulty', 'pack', 'charge', 'cups', 'streetcar-sound', 'street-foes', 'lap', 'live', 'enemies', 'controls', 'smooth'];
let list = fs.readdirSync(dir).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).filter(n => names.length ? names.includes(n) : n !== 'live' && !(quick && SLOW.includes(n)));
if (!list.length) { console.error('no such eval. Known: ' + fs.readdirSync(dir).map(f => f.slice(0, -3)).join(', ')); process.exit(2); }
if (list.includes('smooth')) list = list.filter(n => n !== 'smooth').concat('smooth'); // it times frames, so it runs last and alone
const all = !names.length && !quick, ran = {}; let bad = 0, live = 0; const t0 = Date.now();
const next = () => { while (live < 3 && list.length) { if (list[0] === 'smooth' && live) return; const n = list.shift(), t = Date.now(); let out = ''; live++; const c = spawn(process.execPath, [path.join(dir, n + '.js')], { env: process.env }); const kill = setTimeout(() => c.kill('SIGKILL'), 240000);
    c.stdout.on('data', d => out += d); c.stderr.on('data', d => out += d);
    c.on('close', () => { clearTimeout(kill); live--; const m = out.match(/^RESULT (.*)$/m), s = Math.round((Date.now() - t) / 1000);
      if (!m) { bad++; console.log(`FAIL  ${n} (${s}s): no result\n${out.slice(-600)}`); } else { const r = JSON.parse(m[1]); ran[n] = r.checks.map(c => c.name); const f = r.checks.filter(c => !c.ok); bad += f.length; console.log(`${f.length ? 'FAIL' : 'pass'}  ${n} (${s}s)`); for (const c of r.checks) console.log(`      ${c.ok ? 'ok ' : 'BAD'} ${c.name}${c.got ? '  [' + c.got + ']' : ''}`); for (const k in r.info) console.log(`      -- ${k}: ${typeof r.info[k] === 'string' ? r.info[k] : JSON.stringify(r.info[k])}`); }
      next(); }); }
  if (!live && !list.length) { // every report the player ever made must be tied to a check that really ran, or to a line in the by-eye or phone list
    if (all) { const md = fs.readFileSync(path.join(__dirname, 'EVALS.md'), 'utf8'), sec = t => (md.split('## ' + t)[1] || '').split('\n## ')[0], num = (t, k) => new RegExp('^' + k + '\\. ', 'm').test(sec(t)), reps = require('./reports.json'), gaps = []; let auto = 0;
      for (const r of reps) { const miss = (r.checks || []).filter(c => !(ran[r.eval] || []).some(x => x.includes(c))); if (r.checks && r.checks.length) auto++; if (miss.length) gaps.push(`"${r.said}": no check "${miss.join('", "')}" in ${r.eval}`); if (r.eye && !num('By eye', r.eye)) gaps.push(`"${r.said}": no by-eye item ${r.eye}`); if (r.phone && !num('On a real phone', r.phone)) gaps.push(`"${r.said}": no phone item ${r.phone}`); if (!(r.checks && r.checks.length) && !r.eye && !r.phone) gaps.push(`"${r.said}": not covered`); }
      bad += gaps.length; console.log(`${gaps.length ? 'FAIL' : 'pass'}  coverage: ${reps.length} reports, ${auto} with an automatic check, ${reps.length - auto} by eye only`); for (const x of gaps) console.log('      BAD ' + x); }
 console.log(`\n${bad ? bad + ' check(s) FAILED' : 'all checks passed'} in ${Math.round((Date.now() - t0) / 1000)}s`); process.exit(bad ? 1 : 0); } };
next();
