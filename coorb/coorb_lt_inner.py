#!/usr/bin/env python
"""Long-term (Myr) evolution of covariance clones of a terrestrial-planet co-orbital.

Sun + 8 planets (Earth-Moon barycentre) from Horizons at the covariance epoch, MERCURIUS (dt yr), optional
general relativity for the Sun via REBOUNDx 'gr_potential'.  Clones are drawn exactly as in coorb_clones2.py
(seed 1, clone 0 = nominal).  Each clone is integrated forward (sign=+1) or backward (sign=-1) for T years;
phi, a, e, i are stored every `samp` years.  Collisions/ejections stop a clone (NaN afterwards).
usage: coorb_lt_inner.py "DES" PLANET OUT.npz nclones T samp dt sign gr(0/1) nproc
"""
import sys, json, math, multiprocessing as mp
import numpy as np
sys.path.insert(0, '/home/rithin_nagaraj/coorb')
import coorb_clones2 as cc

G = {}
def init(fn, planet, T, samp, dt, sign, gr):
    import rebound
    G.update(sim=rebound.Simulation(fn), planet=planet, T=T, samp=samp, dt=dt, sign=sign, gr=gr)


def run(el):
    import rebound
    sim = G['sim'].copy(); sim.integrator = 'mercurius'; sim.dt = G['dt'] * G['sign']
    a, e, inc, node, peri, M = el
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
    sim.N_active = sim.N - 1
    import os
    adot = float(os.environ.get("ADOT", "0"))  # Yarkovsky-like drift da/dt in au/Myr (bracketing test)
    if G['gr'] or adot != 0:
        import reboundx
        rx = reboundx.Extras(sim)   # one Extras instance per simulation
        if G['gr']:
            gr = rx.load_force('gr_potential'); rx.add_force(gr)
            gr.params['c'] = 63241.077  # au/yr
        if adot != 0:
            mof = rx.load_force('modify_orbits_forces'); rx.add_force(mof)
            sim.particles[-1].params['tau_a'] = (a / adot) * 1e6  # a(t) = a0 exp(t/tau_a); sign gives direction
        G['rx'] = rx  # keep alive
    n = int(G['T'] / G['samp']); out = np.full((4, n), np.nan, dtype=np.float32)
    t0 = sim.t
    for k in range(n):
        try:
            sim.integrate(t0 + G['sign'] * (k + 1) * G['samp'], exact_finish_time=0)
            o = sim.particles[-1].orbit(primary=sim.particles['Sun'])
            op = sim.particles[G['planet']].orbit(primary=sim.particles['Sun'])
        except Exception:
            break
        if not (0 < o.a < 5) or o.e >= 1: break
        x = (o.M - o.omega + o.Omega - op.l) if o.inc > math.pi / 2 else (o.l - op.l)
        out[:, k] = ((math.degrees(x) + 180) % 360 - 180, o.a, o.e, math.degrees(o.inc))
    return out


if __name__ == '__main__':
    des, planet, outfn = sys.argv[1], sys.argv[2], sys.argv[3]
    n, T, samp, dt, sign, gr, nproc = (int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]),
                                       int(sys.argv[8]), int(sys.argv[9]), int(sys.argv[10]))
    d = cc.fetch(des); epoch, els, meta = cc.clones_from_cov(d, n)
    fn = outfn + '.base.bin'; cc.base(epoch, fn, planet in cc.INNER)
    with mp.Pool(nproc, initializer=init, initargs=(fn, planet, T, samp, dt, sign, gr)) as pool:
        R = np.array(pool.map(run, els, chunksize=1))
    t = sign * np.arange(1, R.shape[2] + 1) * samp
    np.savez_compressed(outfn, t=t, phi=R[:, 0], a=R[:, 1], e=R[:, 2], i=R[:, 3], els=np.array(els),
                        meta=json.dumps(meta), des=des, planet=planet, gr=gr, dt=dt)
    print('saved', outfn, R.shape, flush=True)
