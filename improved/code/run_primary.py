"""The primary run (the specification fixed in the plan before any run with the paper's values).
Writes out/primary.txt. Usage: python3 run_primary.py <work folder>"""
import sys, os, platform, scipy, numpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhhk_model as d
W = sys.argv[1]
t = d.date_ivp(d.PAPER, d.MAIN, series='Y', level=100.0, method='DOP853', rtol=1e-10, atol=1e-12, T=40.0)
lo, hi, ref = 0.96 * 5.87, 1.04 * 5.87, 5.87
verdict = 'match' if (t is not None and lo <= t <= hi) else 'no match'
lines = [
    'Primary run, row 311 (our code from the paper, inputs as printed in the October 2026 version)',
    f'python {platform.python_version()}, numpy {numpy.__version__}, scipy {scipy.__version__}',
    'spec: alpha_L 0.6, rS 1, rH 5, rA 0.32, lambda 1, nS 1.10, nH 0.074, nA 0.04, nY 0.01, delta_K 0.07, K/Y 4, delta_C 0.20;',
    '      shock fS 1, fH fA fY 0.05; stop when output growth d ln Y/dt reaches 100 per year (10,000% per year);',
    '      solve_ivp DOP853, rtol 1e-10, atol 1e-12, horizon 40 years',
    f'explosion condition: {d.ec(d.PAPER, d.MAIN)!r}',
    f'singularity date (years after the shock): {t!r}',
    f'published (Figure 6, vector reading): {ref}; band {lo:.4f} to {hi:.4f}; difference {100*(t/ref-1):+.2f} percent',
    f'verdict: {verdict}',
]
open(os.path.join(W, 'out', 'primary.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
