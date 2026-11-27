#!/usr/bin/env python
"""Semi-analytic 1:1 resonance structure for 2026 LO4 with Venus (numerical averaging, Gallardo 2020 style).

For fixed osculating (e, i, Omega, omega) of the asteroid and Venus at epoch, the resonant disturbing function
    R(sigma) = mu_V * < 1/|r - r_V|  -  r . r_V / |r_V|^3 >_{lambda_V}
is averaged over lambda_V in [0, 2pi) with lambda = lambda_V + sigma.  Energy
    H(a, sigma) = -mu/(2a) - n_V sqrt(mu a) - R(sigma)
(au, yr, Msun; mu = 4 pi^2).  Stable equilibria are minima of R (L4/L5 tadpoles, QS if a local minimum exists
inside the near-planet peak); maxima of R are unstable (L3, and the barrier where the orbits come closest).
The numerical trajectory (clone 0 of c2_LO4.npz, a and phi smoothed over 5 yr) is overlaid on H level curves.
Outputs lo4_sa.json (extrema, trajectory energy, turning points) and figs/fig6_semianalytic.png.
"""
import sys, json, math, numpy as np
sys.path.insert(0, '/home/rithin_nagaraj/coorb')

MU = 4 * math.pi ** 2


def kep(a, e, inc, Om, om, M):
    E = M.copy()
    for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * math.sqrt(1 - e * e) * np.sin(E)
    cO, sO, co, so, ci, si = math.cos(Om), math.sin(Om), math.cos(om), math.sin(om), math.cos(inc), math.sin(inc)
    X = (cO * co - sO * so * ci) * x + (-cO * so - sO * co * ci) * y
    Y = (sO * co + cO * so * ci) * x + (-sO * so + cO * co * ci) * y
    Z = (so * si) * x + (co * si) * y
    return np.stack([X, Y, Z], -1)


def Rsig(ast, ven, mu_v, sig, nl=2000):
    lv = np.linspace(0, 2 * np.pi, nl, endpoint=False)
    aV, eV, iV, OV, oV = ven; varpiV = OV + oV
    rv = kep(aV, eV, iV, OV, oV, (lv - varpiV) % (2 * np.pi))
    a, e, i, O, o = ast; varpi = O + o
    out = []
    for s in sig:
        r = kep(a, e, i, O, o, (lv + s - varpi) % (2 * np.pi))
        d = np.linalg.norm(r - rv, axis=1); rvn = np.linalg.norm(rv, axis=1)
        out.append(mu_v * np.mean(1 / d - np.sum(r * rv, 1) / rvn ** 3))
    return np.array(out)


if __name__ == '__main__':
    import rebound, coorb_clones2 as cc
    d = cc.fetch('2026 LO4'); epoch, els, meta = cc.clones_from_cov(d, 1)
    cc.base(epoch, '/tmp/sa.bin', True)
    sim = rebound.Simulation('/tmp/sa.bin')
    a, e, inc, node, peri, M = els[0]
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
    ov = sim.particles['Venus'].orbit(primary=sim.particles['Sun']); oa = sim.particles[-1].orbit(primary=sim.particles['Sun'])
    mu_v = MU * sim.particles['Venus'].m
    ven = (ov.a, ov.e, ov.inc, ov.Omega, ov.omega); ast = (ov.a, oa.e, oa.inc, oa.Omega, oa.omega)
    sig = np.radians(np.arange(-180, 180.01, 0.25))
    R = Rsig(ast, ven, mu_v, sig)
    sd = np.degrees(sig)
    # extrema
    dR = np.diff(R); mins = [float(sd[k + 1]) for k in range(len(dR) - 1) if dR[k] < 0 and dR[k + 1] > 0]
    maxs = [float(sd[k + 1]) for k in range(len(dR) - 1) if dR[k] > 0 and dR[k + 1] < 0]
    # trajectory (clone 0, +-1.5 kyr), smoothed over 5 yr
    D = np.load('c2_LO4.npz', allow_pickle=True); m = len(D['t']) // 2
    ph = D['phi'][0][m - 1500:m + 1500]; aa = D['a'][0][m - 1500:m + 1500]
    u = np.degrees(np.unwrap(np.radians(ph))); k = 5
    us = np.convolve(u, np.ones(k) / k, 'valid'); as_ = np.convolve(aa, np.ones(k) / k, 'valid')
    nV = math.sqrt(MU * (1 + sim.particles['Venus'].m) / ov.a ** 3)
    K = lambda A: -MU / (2 * A) - nV * np.sqrt(MU * A)
    Ri = np.interp(((us + 180) % 360) - 180, sd, R)
    Htraj = K(as_) - Ri
    # turning points of the smoothed trajectory
    du = np.diff(us); tp = [float(((us[j + 1] + 180) % 360) - 180) for j in range(len(du) - 1) if du[j] * du[j + 1] < 0]
    res = dict(R_minima_deg=mins, R_maxima_deg=maxs, barrier_deg=float(sd[np.argmax(R)]),
               R_at_barrier=float(R.max()), R_at_0=float(np.interp(0, sd, R)), R_at_180=float(np.interp(180, sd, R)),
               turning_points_deg=tp[:12], H_traj_median=float(np.median(Htraj)), H_traj_iqr=[float(np.percentile(Htraj, 25)), float(np.percentile(Htraj, 75))],
               H_barrier_at_a_V=float(K(ov.a) - R.max()), elements=dict(e=oa.e, i=math.degrees(oa.inc), om=math.degrees(oa.omega), Om=math.degrees(oa.Omega)))
    json.dump(res, open('lo4_sa.json', 'w'), indent=1); print(json.dumps(res))
    np.savez('lo4_sa.npz', sig=sd, R=R)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    BLUE, ORANGE, INK2 = '#2a78d6', '#eb6834', '#52514e'
    plt.rcParams.update({'font.size': 8.5, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.1))
    ax[0].plot(sd, R / mu_v, color=INK2, lw=1.2)
    for t in tp[:12]: ax[0].axvline(t, color=BLUE, lw=0.4, alpha=0.6)
    ax[0].set_xlabel('σ = λ − λ$_{Venus}$ (deg)'); ax[0].set_ylabel('R(σ) / μ$_{Venus}$ (au$^{-1}$)')
    ax[0].set_xlim(-180, 180); ax[0].set_xticks([-180, -90, 0, 90, 180])
    ax[0].set_title('averaged disturbing function; blue = turning points', fontsize=8, loc='left')
    A = np.linspace(0.7195, 0.7270, 300); SS, AA = np.meshgrid(sd, A)
    HH = K(AA) - np.interp(SS, sd, R)
    lev = np.percentile(HH, np.linspace(2, 99.5, 40))
    ax[1].contour(SS, AA, HH, levels=np.sort(np.unique(np.append(lev, res['H_traj_median']))), colors='#c8c6c0', linewidths=0.4)
    ax[1].contour(SS, AA, HH, levels=[res['H_traj_median']], colors=ORANGE, linewidths=1.0)
    ax[1].plot(((us + 180) % 360) - 180, as_, '.', color=BLUE, ms=0.6)
    ax[1].set_xlabel('σ (deg)'); ax[1].set_ylabel('a (au)'); ax[1].set_xlim(-180, 180); ax[1].set_xticks([-180, -90, 0, 90, 180])
    ax[1].set_title('H(a,σ) levels; orange = trajectory energy', fontsize=8, loc='left')
    plt.tight_layout(); plt.savefig('figs/fig6_semianalytic.png', dpi=200)
