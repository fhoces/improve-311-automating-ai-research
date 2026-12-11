"""Times at which each growth rate of our model (paper values, main experiment) first reaches 10, 100 and 1000
per year (1,000%, 10,000%, 100,000% per year). Diagnostic for the reading of the stopping rule, compared with the
end points of the curves of Figure 6 (fig6_curves.py). Usage: python3 crossings.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhhk_model as d
from scipy.integrate import solve_ivp
m = d.Model(d.PAPER, d.MAIN)
def cross(series, level):
    def ev(t, x): return m.growth(t, x)[series] - level
    ev.terminal = True; ev.direction = 1
    s = solve_ivp(m.rhs, (0, 40), m.x0(), method='DOP853', rtol=1e-10, atol=1e-12, events=ev)
    return s.t_events[0][0] if s.t_events[0].size else None
print('level_per_year\tS_software\tH_hardware\tA_tfp\tY_output')
for lv in (2, 10, 100, 1000, 10 ** 3.2):
    print('%g' % lv, *['%.4f' % cross(k, lv) for k in 'SHAY'], sep='\t')
