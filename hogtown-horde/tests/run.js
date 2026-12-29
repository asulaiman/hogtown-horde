// node run.js [--quick] [name ...]   runs the evals in evals/, three at a time, and prints one table. Exit code 1 if anything failed.
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const args = process.argv.slice(2), dir = path.join(__dirname, 'evals'), quick = args.includes('--quick'), names = args.filter(a => a[0] !== '-');
const SLOW = ['difficulty', 'street-foes', 'lap', 'live'];
let list = fs.readdirSync(dir).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).filter(n => names.length ? names.includes(n) : n !== 'live' && !(quick && SLOW.includes(n)));
if (!list.length) { console.error('no such eval. Known: ' + fs.readdirSync(dir).map(f => f.slice(0, -3)).join(', ')); process.exit(2); }
let bad = 0, live = 0; const t0 = Date.now();
const next = () => { while (live < 3 && list.length) { const n = list.shift(), t = Date.now(); let out = ''; live++; const c = spawn(process.execPath, [path.join(dir, n + '.js')], { env: process.env }); const kill = setTimeout(() => c.kill('SIGKILL'), 240000);
    c.stdout.on('data', d => out += d); c.stderr.on('data', d => out += d);
    c.on('close', () => { clearTimeout(kill); live--; const m = out.match(/^RESULT (.*)$/m), s = Math.round((Date.now() - t) / 1000);
      if (!m) { bad++; console.log(`FAIL  ${n} (${s}s): no result\n${out.slice(-600)}`); } else { const r = JSON.parse(m[1]), f = r.checks.filter(c => !c.ok); bad += f.length; console.log(`${f.length ? 'FAIL' : 'pass'}  ${n} (${s}s)`); for (const c of r.checks) console.log(`      ${c.ok ? 'ok ' : 'BAD'} ${c.name}${c.got ? '  [' + c.got + ']' : ''}`); for (const k in r.info) console.log(`      -- ${k}: ${typeof r.info[k] === 'string' ? r.info[k] : JSON.stringify(r.info[k])}`); }
      next(); }); }
  if (!live && !list.length) { console.log(`\n${bad ? bad + ' check(s) FAILED' : 'all checks passed'} in ${Math.round((Date.now() - t0) / 1000)}s`); process.exit(bad ? 1 : 0); } };
next();
