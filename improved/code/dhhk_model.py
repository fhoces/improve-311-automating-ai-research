"""Our code for the simulation of section 5.3 of Davidson, Halperin, Houlden and Korinek (October 2026),
"When Does Automating AI Research Produce Explosive Growth?", written from the paper.

Model (October version, equations (49) to (56), text lines 1244 to 1266 of the saved text; assumptions lines
1462 to 1503; footnote 20, lines 1511 and 1552 to 1576):
  Y = A * Lhat_Y^(1-alpha) * K^alpha                      (49), labour share 1-alpha = 0.6 (Table 3)
  Lhat_i = L_i^(1-f_i) * (L_AI,i)^f_i                     (50), no reallocation: p_i(f_i) = 1 (line 1465)
  L_AI,i = C_i * S                                        (51)
  dX/dt = v_X * Lhat_X^lambda_X * X^(1-beta_X), X = A, S, H   (52)-(54), lambda = 1, beta = 1/r (line 1576)
  dC/dt = a_C * H * Y - delta_C * C                       (55)
  dK/dt = a_K * Y - delta_K * K                           (56)
  C_i = kappa_i * C (fixed compute shares, lines 1497 to 1500), L_i = ell_i * exp(n_i t).
Start: balanced growth path with zero automation at t = 0; L_AI,i,0 = L_i,0 (lines 1471 to 1474), which with
S_0 = 1 gives kappa_i = ell_i and C_0 = 1; a_K and a_C set so that the stocks grow on the path at t = 0
(lines 1477 to 1496). v_i set so that g_i,0 = r_i n_i (line 1449).

State: x = (ln S, ln H, ln A, ln C, ln K). Growth rates are continuous rates per year (d ln X / dt).
Variable names follow the paper; alpha_L below is the labour share 1 - alpha (the authors' simulator calls it alpha).
"""
import math
import numpy as np
from scipy.integrate import solve_ivp

PAPER = dict(  # every value with its line in the October text (3.txt), see out/choices.tsv
    alpha_L=0.6,               # labour share 1 - alpha, Table 3
    rS=1.0, rH=5.0, rA=0.32,   # Table 3
    lam=1.0,                   # line 1576
    nS=1.10, nH=0.074, nA=0.04, nY=0.01,   # lines 1453 to 1460
    delta_K=0.07, KY=4.0,      # lines 1477 to 1485
    delta_C=0.20,              # line 1488
    ell=dict(Y=0.95, S=0.005, H=0.005, A=0.04),  # not in the paper (lines 1502 to 1503: not needed); sensitivity shows it
)

SIMULATOR = dict(PAPER, rA=1 / 3.1, delta_C=0.30)   # the simulator's own values (index.html lines 873 to 880)


class Model:
    def __init__(self, P, f):
        self.P = P
        self.f = f  # dict S, H, A, Y
        a = P['alpha_L']
        ell = P['ell']
        self.r = dict(S=P['rS'], H=P['rH'], A=P['rA'])
        self.beta = {k: P['lam'] / v for k, v in self.r.items()}
        self.n = dict(S=P['nS'], H=P['nH'], A=P['nA'], Y=P['nY'])
        g0 = {k: self.r[k] * self.n[k] for k in 'SHA'}
        gY0 = g0['A'] / a + P['nY']               # BGP output growth with zero automation
        gC0 = g0['H'] + gY0                       # BGP compute growth (gC = gH + gY)
        self.g0, self.gY0, self.gC0 = g0, gY0, gC0
        # levels at t = 0: S = H = A = 1, C = 1 (kappa_i = ell_i), K = KY * Y
        Y0 = ell['Y'] * P['KY'] ** ((1 - a) / a)  # from Y = ell_Y^a (KY*Y)^(1-a)
        self.Y0, self.K0, self.C0 = Y0, P['KY'] * Y0, 1.0
        self.a_K = (gY0 + P['delta_K']) * self.K0 / Y0
        self.a_C = (gC0 + P['delta_C']) * self.C0 / (1.0 * Y0)
        # v_i: g_i,0 = v_i * Lhat_i,0^lambda * X_0^(-beta) = v_i * ell_i^lambda
        self.v = {k: g0[k] / ell[k] ** P['lam'] for k in 'SHA'}
        self.ell = ell
        self.a = a

    def x0(self):
        return np.array([0.0, 0.0, 0.0, math.log(self.C0), math.log(self.K0)])

    def growth(self, t, x):
        P, f, a, ell = self.P, self.f, self.a, self.ell
        lnS, lnH, lnA, lnC, lnK = x
        def lnLhat(i):
            lnL = math.log(ell[i]) + self.n[i] * t
            lnAI = math.log(ell[i]) + lnC + lnS       # C_i S with C_i = kappa_i C, kappa_i = ell_i
            return (1 - f[i]) * lnL + f[i] * lnAI
        lnX = dict(S=lnS, H=lnH, A=lnA)
        g = {k: self.v[k] * math.exp(P['lam'] * lnLhat(k) - self.beta[k] * lnX[k]) for k in 'SHA'}
        lnY = lnA + a * lnLhat('Y') + (1 - a) * lnK
        Y, H, C, K = math.exp(lnY), math.exp(lnH), math.exp(lnC), math.exp(lnK)
        gC = self.a_C * H * Y / C - P['delta_C']
        gK = self.a_K * Y / K - P['delta_K']
        gLhatY = (1 - f['Y']) * self.n['Y'] + f['Y'] * (gC + g['S'])
        gY = g['A'] + a * gLhatY + (1 - a) * gK
        return dict(S=g['S'], H=g['H'], A=g['A'], C=gC, K=gK, Y=gY)

    def rhs(self, t, x):
        g = self.growth(t, x)
        return [g['S'], g['H'], g['A'], g['C'], g['K']]


def ec(P, f):
    """Explosion condition (59): fY + fS rS + fH rH + fA rA / (1 - alpha), 1 - alpha the labour share."""
    return f['Y'] + f['S'] * P['rS'] + f['H'] * P['rH'] + f['A'] * P['rA'] / P['alpha_L']


def date_ivp(P, f, series='Y', level=100.0, method='DOP853', rtol=1e-10, atol=1e-12, T=40.0):
    """First time the chosen growth rate reaches `level` per year. series: 'Y' (output) or 'any'
    (the largest of gS, gH, gA, gY). Returns None if not reached by T."""
    m = Model(P, f)
    def ev(t, x):
        g = m.growth(t, x)
        val = g['Y'] if series == 'Y' else max(g['S'], g['H'], g['A'], g['Y'])
        return val - level
    ev.terminal, ev.direction = True, 1
    sol = solve_ivp(m.rhs, (0.0, T), m.x0(), method=method, rtol=rtol, atol=atol, events=ev)
    if sol.t_events[0].size:
        return float(sol.t_events[0][0])
    return None


def date_rk4_simulator_rule(P, f, dt=0.02, T=40.0, thresh=6 * math.log(2)):
    """The simulator's numerical method and stopping rule, applied to our model (gate only): fixed-step RK4 at dt,
    stop at the first step where the backward difference of ln g over one step exceeds `thresh` for any of
    gS, gH, gA, gY (index.html lines 989 and 1019 to 1072)."""
    m = Model(P, f)
    x = m.x0(); t = 0.0
    def k(tt, xx):
        return np.array(m.rhs(tt, xx))
    gp = m.growth(0.0, x)
    for step in range(1, int(round(T / dt)) + 1):
        k1 = k(t, x); k2 = k(t + dt / 2, x + dt / 2 * k1); k3 = k(t + dt / 2, x + dt / 2 * k2); k4 = k(t + dt, x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += dt
        try:
            g = m.growth(t, x)
        except OverflowError:
            return None
        vals = [g['S'], g['H'], g['A'], g['Y']]; prev = [gp['S'], gp['H'], gp['A'], gp['Y']]
        if not all(np.isfinite(vals)):
            return None
        if all(v > 0 for v in vals + prev):
            h = max((math.log(v) - math.log(p)) / dt for v, p in zip(vals, prev))
            if h > thresh:
                return t
        gp = g
    return None


MAIN = dict(S=1.0, H=0.05, A=0.05, Y=0.05)   # the main experiment, line 1526
