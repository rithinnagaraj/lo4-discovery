#!/usr/bin/env python
"""Secular angles of 2026 LO4 clones: stores phi, a, e, i, omega, Omega (ecliptic) and Venus' i, Omega, omega every samp yr.
usage: coorb_secular.py OUT.npz nclones T samp dt sign nproc"""
import sys, math, json, numpy as np, multiprocessing as mp
sys.path.insert(0, '/home/rithin_nagaraj/coorb'); import coorb_clones2 as cc
G = {}
def init(fn, T, samp, dt, sign):
    import rebound; G.update(sim=rebound.Simulation(fn), T=T, samp=samp, dt=dt, sign=sign)
def run(el):
    sim = G['sim'].copy(); sim.integrator = 'mercurius'; sim.dt = G['dt'] * G['sign']
    a, e, inc, node, peri, M = el
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M); sim.N_active = sim.N - 1
    n = int(G['T'] / G['samp']); out = np.full((9, n), np.nan, dtype=np.float32); t0 = sim.t
    for k in range(n):
        try:
            sim.integrate(t0 + G['sign'] * (k + 1) * G['samp'], exact_finish_time=0)
            o = sim.particles[-1].orbit(primary=sim.particles['Sun']); v = sim.particles['Venus'].orbit(primary=sim.particles['Sun'])
        except Exception: break
        if not (0 < o.a < 5) or o.e >= 1: break
        D = math.degrees
        out[:, k] = (((D(o.l - v.l) + 180) % 360) - 180, o.a, o.e, D(o.inc), D(o.omega) % 360, D(o.Omega) % 360, D(v.inc), D(v.Omega) % 360, D(v.omega) % 360)
    return out
if __name__ == '__main__':
    outfn = sys.argv[1]; n, T, samp, dt, sign, nproc = int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
    d = cc.fetch('2026 LO4'); epoch, els, meta = cc.clones_from_cov(d, n)
    fn = outfn + '.base.bin'; cc.base(epoch, fn, True)
    with mp.Pool(nproc, initializer=init, initargs=(fn, T, samp, dt, sign)) as pool: R = np.array(pool.map(run, els, chunksize=1))
    t = sign * np.arange(1, R.shape[2] + 1) * samp
    np.savez_compressed(outfn, t=t, R=R, cols='phi a e i om Om iV OmV omV'); print('saved', outfn, R.shape)
