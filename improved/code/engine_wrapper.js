// Wrapper around the authors' simulation engine (DHHK Automation Shock Simulator, index.html).
// It reads index.html, takes the text between the markers "SIMULATION ENGINE (ported from Python)"
// and "CANVAS PLOT RENDERING" unchanged, evaluates it in a node vm context (no DOM), and calls the
// authors' own functions. The authors' file is never written.
// Usage: node engine_wrapper.js <path to index.html> <out tsv>
const fs = require('fs'), vm = require('vm'), crypto = require('crypto');
const [,, html, out] = process.argv;
const src = fs.readFileSync(html, 'utf8');
const sha = crypto.createHash('sha256').update(fs.readFileSync(html)).digest('hex');
const a = src.indexOf('SIMULATION ENGINE (ported from Python)');
const b = src.indexOf('CANVAS PLOT RENDERING');
if (a < 0 || b < 0) throw new Error('markers not found');
const startLine = src.slice(0, a).split('\n').length, endLine = src.slice(0, b).split('\n').length;
const engine = src.slice(src.lastIndexOf('\n', a) + 1, src.lastIndexOf('\n', b));
const ctx = {}; vm.createContext(ctx);
vm.runInContext(engine + '\n;this.makeParams=makeParams;this.calibrateBGP=calibrateBGP;this.simulateShock=simulateShock;', ctx);

// Cases. "custom" goes through the authors' own makeParams argument (used by their Edit Returns box).
// deltaH, when given, is set on p after makeParams and before calibrateBGP (calibrateBGP computes s_H from it).
const cases = [
  {name: 'as_published', custom: null, deltaH: null},
  {name: 'deltaC_0.20_only', custom: null, deltaH: 0.20},
  {name: 'rA_0.32_only', custom: {rS: 1, rH: 5, rA: 0.32}, deltaH: null},
  {name: 'deltaC_0.20_and_rA_0.32', custom: {rS: 1, rH: 5, rA: 0.32}, deltaH: 0.20},
];
const lines = ['# index.html sha256 ' + sha + '; engine text lines ' + startLine + ' to ' + endLine + ', evaluated unchanged; node ' + process.version,
               'case\tdelta_H\tbeta_A\tsingularity_years\tlast_t\tn_points'];
for (const c of cases) {
  const p = ctx.makeParams(1.10, 0.074, 0.04, 0.01, c.custom);
  if (c.deltaH !== null) p.delta_H = c.deltaH;
  ctx.calibrateBGP(p);
  const r = ctx.simulateShock(p, 1, 0.05, 0.05, 0.05, false);
  lines.push([c.name, p.delta_H, p.beta_A, String(r.singularity), r.t[r.t.length - 1], r.t.length].join('\t'));
}
fs.writeFileSync(out, lines.join('\n') + '\n');
console.log(lines.join('\n'));
