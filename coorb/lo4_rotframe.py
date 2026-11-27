#!/usr/bin/env python
"""Nominal 2026 LO4 orbit in the frame co-rotating with Venus, plus distances to Venus and Earth.

Integrates the JPL nominal orbit (all 8 planets, MERCURIUS dt=0.002 yr) for T years from the covariance epoch,
records heliocentric positions every 0.01 yr, rotates into the frame where Venus's mean longitude is fixed, and
reports the minimum distances to Venus and Earth.  Writes lo4_rot.npz and lo4_rot.png.
usage: lo4_rotframe.py [T=800]
"""
import sys, math, numpy as np
sys.path.insert(0, '/home/rithin_nagaraj/coorb')
import coorb_clones2 as cc
import rebound

T = float(sys.argv[1]) if len(sys.argv) > 1 else 800
d = cc.fetch('2026 LO4'); epoch, els, meta = cc.clones_from_cov(d, 1)
cc.base(epoch, '/tmp/lo4_rot.bin', True)
sim = rebound.Simulation('/tmp/lo4_rot.bin'); sim.integrator = 'mercurius'; sim.dt = 0.002
a, e, inc, node, peri, M = els[0]
sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
sim.N_active = sim.N - 1
n = int(T / 0.01)
X = np.zeros((n, 3)); dV = np.zeros(n); dE = np.zeros(n); phi = np.zeros(n); tt = np.zeros(n)
for k in range(n):
    sim.integrate((k + 1) * 0.01)
    s, p, v, ea = sim.particles['Sun'], sim.particles[-1], sim.particles['Venus'], sim.particles['Earth']
    r = np.array([p.x - s.x, p.y - s.y, p.z - s.z])
    ov = v.orbit(primary=s); th = ov.l
    c, sn = math.cos(-th), math.sin(-th)
    X[k] = (c * r[0] - sn * r[1], sn * r[0] + c * r[1], r[2])
    dV[k] = math.dist((p.x, p.y, p.z), (v.x, v.y, v.z)); dE[k] = math.dist((p.x, p.y, p.z), (ea.x, ea.y, ea.z))
    phi[k] = (math.degrees(p.orbit(primary=s).l - th) + 180) % 360 - 180; tt[k] = (k + 1) * 0.01
np.savez_compressed('/home/rithin_nagaraj/coorb/lo4_rot.npz', X=X, dV=dV, dE=dE, phi=phi, t=tt)
print('min dist Venus %.4f au at t=%.1f yr; min dist Earth %.4f au' % (dV.min(), tt[dV.argmin()], dE.min()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
ax[0].plot(X[:, 0], X[:, 1], lw=0.2, color='C0'); ax[0].plot([0.7233], [0], 'o', color='orange', label='Venus')
ax[0].plot([0], [0], '*', color='gold', ms=12); ax[0].set_aspect('equal'); ax[0].legend()
ax[0].set_title(f'2026 LO4, frame rotating with Venus ({T:.0f} yr)')
ax[1].plot(tt, dV, lw=0.3); ax[1].set_ylabel('distance to Venus (au)'); ax[1].set_xlabel('t (yr)')
plt.tight_layout(); plt.savefig('/home/rithin_nagaraj/coorb/lo4_rot.png', dpi=90)
