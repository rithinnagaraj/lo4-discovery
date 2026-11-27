#!/usr/bin/env python
"""Independent-orbit and reference-frame checks for 2026 LO4.

(1) MPC orbit (MPEC 2026-U62 elements, epoch JD 2461200.5) instead of JPL's, integrated +-3 kyr.
(2) The same JPL nominal orbit, with phi measured in the frame of Venus's orbital plane
    (whole system rotated so z is along Venus's orbital angular momentum at epoch).
(3) IAS15 (adaptive, high-accuracy) instead of MERCURIUS, JPL nominal, +-1 kyr.
Prints the coorb_state label in 1-kyr windows centred on -2, -1, 0, +1, +2 kyr.
"""
import sys, math, numpy as np
sys.path.insert(0, '/home/rithin_nagaraj/coorb')
import rebound, coorb_clones2 as cc, coorb_state as cs

MPC = dict(a=0.7217604, e=0.1944720, inc=25.09656, Omega=307.94243, omega=110.22913, M=109.19769, epoch=2461200.5)


def series(sim, T, step, rotate=False, integrator='mercurius', dt=0.002):
    out = {}
    for sgn in (-1, 1):
        s = sim.copy(); s.integrator = integrator
        if integrator == 'mercurius': s.dt = dt * sgn
        else: s.dt = 0.001 * sgn
        n = int(T / step); ph = np.full(n, np.nan); t0 = s.t
        for k in range(n):
            s.integrate(t0 + sgn * (k + 1) * step, exact_finish_time=0 if integrator != 'ias15' else 1)
            o = s.particles[-1].orbit(primary=s.particles['Sun']); op = s.particles['Venus'].orbit(primary=s.particles['Sun'])
            ph[k] = (math.degrees(o.l - op.l) + 180) % 360 - 180
        out[sgn] = ph
    return np.concatenate([out[-1][::-1], out[1]])


def labels(ph, step):
    m = len(ph) // 2; h = int(500 / step)
    return [cs.label(ph[max(0, m - h + o):m + h + o]) for o in range(-2 * 2 * h // 2 * 2, 2 * 2 * h // 2 * 2 + 1, 2 * h) if 0 <= m - h + o and m + h + o <= len(ph)]


if __name__ == '__main__':
    # (1) MPC orbit
    cc.base(MPC['epoch'], '/tmp/lo4_mpc.bin', True)
    sim = rebound.Simulation('/tmp/lo4_mpc.bin')
    sim.add(primary=sim.particles['Sun'], m=0, a=MPC['a'], e=MPC['e'], inc=math.radians(MPC['inc']),
            Omega=math.radians(MPC['Omega']), omega=math.radians(MPC['omega']), M=math.radians(MPC['M']))
    sim.N_active = sim.N - 1
    ph = series(sim, 3000, 1); print('MPC orbit, ecliptic phi:', labels(ph, 1), flush=True)
    np.save('/home/rithin_nagaraj/coorb/lo4_mpc_phi.npy', ph)
    # (2) JPL nominal in Venus-plane frame
    d = cc.fetch('2026 LO4'); epoch, els, meta = cc.clones_from_cov(d, 1)
    cc.base(epoch, '/tmp/lo4_jpl.bin', True)
    sim = rebound.Simulation('/tmp/lo4_jpl.bin')
    a, e, inc, node, peri, M = els[0]
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
    sim.N_active = sim.N - 1
    v = sim.particles['Venus']; s0 = sim.particles['Sun']
    r = np.array([v.x - s0.x, v.y - s0.y, v.z - s0.z]); w = np.array([v.vx - s0.vx, v.vy - s0.vy, v.vz - s0.vz])
    L = np.cross(r, w)
    rot = rebound.Rotation.to_new_axes(newz=list(L))
    simr = sim.copy(); simr.rotate(rot)
    ph2 = series(simr, 3000, 1); print('JPL nominal, Venus-plane phi:', labels(ph2, 1), flush=True)
    ph1 = series(sim, 3000, 1); print('JPL nominal, ecliptic phi:  ', labels(ph1, 1), flush=True)
    print('max |phi_venusplane - phi_ecliptic| (deg):', float(np.nanmax(np.abs((ph2 - ph1 + 180) % 360 - 180))), flush=True)
    # (3) IAS15, +-1 kyr
    ph3 = series(sim, 1000, 1, integrator='ias15'); m = len(ph3) // 2
    print('JPL nominal, IAS15 +-1 kyr:', cs.label(ph3), ' max|IAS15 - MERCURIUS| over +-1 kyr (deg):',
          float(np.nanmax(np.abs((ph3 - ph1[3000 - 1000:3000 + 1000] + 180) % 360 - 180))), flush=True)
