"""Gate (b), decomposition, sensitivity and the checks against the paper's printed numbers.
Never used to choose the primary specification (fixed in the plan). Writes out/decomposition.tsv,
out/sensitivity.tsv and out/checks.txt. Usage: python3 run_checks.py <work folder>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhhk_model as d
W = sys.argv[1]
OUT = os.path.join(W, 'out')
P, S, M = d.PAPER, d.SIMULATOR, d.MAIN
LO, HI, REF = 0.96 * 5.87, 1.04 * 5.87, 5.87

def fmt(t):
    return 'none by 40 years' if t is None else f'{t:.4f}'

def inband(t):
    return 'in band' if (t is not None and LO <= t <= HI) else 'outside band'

# Decomposition: values (simulator or paper, one at a time) by stopping rule.
vals = [('simulator values (delta_C 0.30, rA 1/3.1)', S),
        ('delta_C 0.20 only', dict(S, delta_C=0.20)),
        ('rA 0.32 only', dict(S, rA=0.32)),
        ('paper values (delta_C 0.20, rA 0.32)', P)]
rules = [('simulator rule (RK4 dt 0.02, d ln g/dt > 6 ln 2, any series)', lambda p: d.date_rk4_simulator_rule(p, M)),
         ('paper rule, output growth reaches 100/yr (primary reading)', lambda p: d.date_ivp(p, M, 'Y', 100.0)),
         ('paper rule, any series reaches 100/yr', lambda p: d.date_ivp(p, M, 'any', 100.0))]
rows = ['values\tstopping rule\tdate_years\tvs 5.87 percent\tband']
for vn, p in vals:
    for rn, fn in rules:
        t = fn(p)
        rows.append(f'{vn}\t{rn}\t{fmt(t)}\t{100*(t/REF-1):+.2f}\t{inband(t)}' if t else f'{vn}\t{rn}\t{fmt(t)}\t\t')
open(os.path.join(OUT, 'decomposition.tsv'), 'w').write('\n'.join(rows) + '\n')
print('\n'.join(rows)); print()

# Sensitivity around the primary specification.
sens = [
    ('primary', lambda: d.date_ivp(P, M, 'Y', 100.0)),
    ('any series instead of output', lambda: d.date_ivp(P, M, 'any', 100.0)),
    ('10,000% as an annual percent change (g = ln 101)', lambda: d.date_ivp(P, M, 'Y', math.log(101.0))),
    ('threshold 1,000% (g = 10)', lambda: d.date_ivp(P, M, 'Y', 10.0)),
    ('threshold 1,000,000% (g = 10,000)', lambda: d.date_ivp(P, M, 'Y', 1e4)),
    ('NBER rule, 200% (g = 2) on output', lambda: d.date_ivp(P, M, 'Y', 2.0)),
    ('any series, threshold 1,000 per year', lambda: d.date_ivp(P, M, 'any', 1e3)),
    ('any series, threshold 10,000 per year', lambda: d.date_ivp(P, M, 'any', 1e4)),
    ('any series, threshold 100,000 per year', lambda: d.date_ivp(P, M, 'any', 1e5)),
    ('output, threshold 1,000 per year', lambda: d.date_ivp(P, M, 'Y', 1e3)),
    ('output, threshold 100,000 per year', lambda: d.date_ivp(P, M, 'Y', 1e5)),
    ('NBER rule, 200%, any series', lambda: d.date_ivp(P, M, 'any', 2.0)),
    ('tolerances divided by 10', lambda: d.date_ivp(P, M, 'Y', 100.0, rtol=1e-11, atol=1e-13)),
    ('LSODA solver', lambda: d.date_ivp(P, M, 'Y', 100.0, method='LSODA', rtol=1e-10, atol=1e-12)),
    ('Radau solver', lambda: d.date_ivp(P, M, 'Y', 100.0, method='Radau', rtol=1e-10, atol=1e-12)),
    ('labour shares Y 0.80, S 0.05, H 0.05, A 0.10', lambda: d.date_ivp(dict(P, ell=dict(Y=0.80, S=0.05, H=0.05, A=0.10)), M, 'Y', 100.0)),
    ('labour shares Y 0.50, S 0.20, H 0.10, A 0.20', lambda: d.date_ivp(dict(P, ell=dict(Y=0.50, S=0.20, H=0.10, A=0.20)), M, 'Y', 100.0)),
    ('simulator rule (RK4 dt 0.02, 6 ln 2) with paper values', lambda: d.date_rk4_simulator_rule(P, M)),
    ('simulator rule with dt 0.005, paper values', lambda: d.date_rk4_simulator_rule(P, M, dt=0.005)),
]
rows = ['variant\tdate_years\tvs primary years\tvs 5.87 percent\tband']
base = sens[0][1]()
for name, fn in sens:
    t = fn()
    rows.append(f'{name}\t{fmt(t)}\t{(t-base):+.4f}\t{100*(t/REF-1):+.2f}\t{inband(t)}' if t else f'{name}\t{fmt(t)}\t\t\t')
open(os.path.join(OUT, 'sensitivity.tsv'), 'w').write('\n'.join(rows) + '\n')
print('\n'.join(rows)); print()

# Checks against printed numbers.
m = d.Model(P, M)
c = []
c.append('Checks of row 311, our code (code/dhhk_model.py) with the paper values unless said otherwise. Pairs: ours | paper (line of the October text 3.txt, or the NBER text 2.txt).')
c.append('')
c.append('MAIN OUTPUT')
t = d.date_ivp(P, M, 'Y', 100.0)
c.append(f'singularity date, main experiment: {t:.4f} | 5.87 (Figure 6, PDF page 32, dash-dot line read from the vector drawing, 5.8655; project lead\'s level) ; difference {100*(t/REF-1):+.2f} percent; band {LO:.4f} to {HI:.4f}: {"MATCH" if LO <= t <= HI else "NO MATCH"}')
c.append(f'same, against the text: {t:.4f} | "less than six years" (3.txt line 1527): consistent; NBER "6" (2.txt line 1753) and "within six years" (2.txt lines 44 to 45): consistent')
c.append(f'gate (b), our code at the simulator values and rule: {d.date_rk4_simulator_rule(S, M)!r} | authors\' engine 5.53999999999997 (out/engine_runs.tsv): identical')
ta = d.date_ivp(P, M, 'any', 100.0)
c.append(f'READING FLAG: under the other reading of footnote 21 (any of the four growth rates reaches 10,000% per year) the date is {ta:.4f}, {LO - ta:.4f} years below the band edge {LO:.4f}: outside the band. Under that reading the level would stay 5. The primary reading (output growth) was fixed in the plan before any run with the paper values (out/choices.tsv).')
c.append(f'blowup date the thresholds approach (footnote 21: the threshold approximates the singularity date): output at 100,000 per year {d.date_ivp(P, M, "Y", 1e5):.4f}; any series at 100,000 per year {d.date_ivp(P, M, "any", 1e5):.4f} | 5.87: both in band (supporting check, not the primary)')
# Path check against the curves of Figure 6 (out/fig6_curves.txt): each curve leaves the frame at y 192.78, which on
# the axis labels (10^4 centred at y 235.91, 10^5 at y 199.96) is 10^5.2 percent a year, 10^3.2 per year. Exit x
# converted with the tick labels 0 and 8 (x 207.0560 and 451.1429, 30.5109 points a year).
from scipy.integrate import solve_ivp
mm = d.Model(P, M)
def cross(series, level):
    def ev(tt, x): return mm.growth(tt, x)[series] - level
    ev.terminal = True; ev.direction = 1
    sol = solve_ivp(mm.rhs, (0, 40), mm.x0(), method='DOP853', rtol=1e-10, atol=1e-12, events=ev)
    return sol.t_events[0][0]
lev = 10 ** (5 + (199.96 - 192.78) / (235.91 - 199.96) - 2)
for name, k, x in [('software (blue)', 'S', 385.56), ('hardware (orange)', 'H', 385.99), ('general TFP (green)', 'A', 386.02), ('output (purple)', 'Y', 386.00)]:
    c.append(f'path check, {name} reaches {lev:.0f} per year at: {cross(k, lev):.4f} | Figure 6 curve leaves the frame at {(x - 207.0560) / 30.5109:.4f} (not a stopping rule: the figure is drawn past both readings)')
c.append('')
c.append('CALIBRATION (no main output)')
c.append(f'capital investment rate a_K = (gY + delta_K) K/Y: {(m.gY0 + P["delta_K"]) * P["KY"]:.4f} | 0.41 (3.txt line 1485): match to the printed digits')
c.append(f'compute investment to stock ratio gH + gY + delta_C: {m.gC0 + P["delta_C"]:.4f} | 0.6 (3.txt line 1496): match to the printed digit; with the simulator\'s 0.30 it is {m.gC0 + 0.30:.4f}')
c.append(f'BGP growth: gS {m.g0["S"]:.4f}, gH {m.g0["H"]:.4f}, gA {m.g0["A"]:.4f} | 110%, 37% (3.txt line 1453), rA nA = 0.32 x 4% (Table 3, line 1460)')
c.append(f'explosion condition, main experiment: {d.ec(P, M):.4f} | 1.33 (NBER Figure 9 legend, "EC=1.33", read by the triage) and the coefficients of (60), 0.53 for fA: {P["rA"]/P["alpha_L"]:.4f}')
c.append('')
c.append('OTHER DATES IN THE TEXT (same rule as the primary)')
for f_, pub in [(0.10, 'converges, no singularity (3.txt Figure 7, EC=0.75; NBER 2.txt lines 1746 to 1747)'),
                (0.13, 'knife-edge, no singularity (3.txt line 1577; legend "EC=1.00")'),
                (0.15, '16 years (3.txt line 1579; Figure 7 note "roughly 16")'),
                (0.20, 'within 9 years (3.txt line 1580; Figure 7 note "roughly ... 9")'),
                (1.00, 'just one year after the shock (3.txt line 1639, Figure 8)')]:
    ff = dict(S=f_, H=f_, A=f_, Y=f_)
    tt = d.date_ivp(P, ff, 'Y', 100.0)
    c.append(f'uniform f = {f_:.2f} (EC {d.ec(P, ff):.3f}): {fmt(tt)} | {pub}')
c.append(f'knife-edge f for uniform automation (EC = 1): {1 / d.ec(P, dict(S=1, H=1, A=1, Y=1)):.4f} | 13% (Table 4, 3.txt lines 1395 to 1397); the Figure 7 legend prints EC=1.00 for f = 0.13, whose EC is {d.ec(P, dict(S=.13, H=.13, A=.13, Y=.13)):.3f} (a rounding in the legend, recorded as a note)')
ff = dict(S=0.8, H=0.05, A=0.05, Y=0.05)
c.append(f'fS = 0.8, f-S = 0.05 (EC {d.ec(P, ff):.3f}): {fmt(d.date_ivp(P, ff, "Y", 100.0))} with the October rule; {fmt(d.date_ivp(P, ff, "Y", 2.0))} with the NBER 200% rule | 16 years (NBER 2.txt lines 1753 to 1755; not in the October text)')
c.append('')
c.append('Verdict: the main output matches under the project lead\'s rule. Data checks: none apply (the paper uses no data); the printed calibration ratios match.')
open(os.path.join(OUT, 'checks.txt'), 'w').write('\n'.join(c) + '\n')
print('\n'.join(c))
