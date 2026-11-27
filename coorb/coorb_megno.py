#!/usr/bin/env python
"""MEGNO / maximal Lyapunov exponent for nominal orbits (terrestrial-planet co-orbitals).

Sun + 8 planets from Horizons at each object's covariance epoch (JPL nominal), IAS15 with variational equations
(sim.init_megno()).  Reports <Y> (MEGNO; ~2 for quasi-periodic, grows ~ t*LCE/2 if chaotic) and the Lyapunov
time 1/LCE at several checkpoints.
usage: coorb_megno.py OUT.json T DES1 [DES2 ...]
"""
import sys, json, math, multiprocessing as mp
sys.path.insert(0, '/home/rithin_nagaraj/coorb')
import coorb_clones2 as cc


def run(args):
    des, T = args
    import rebound
    import time, random
    for att in range(20):
        try:
            time.sleep(random.uniform(0, 20))
            d = cc.fetch(des); epoch, els, meta = cc.clones_from_cov(d, 1)
            fn = f'/tmp/megno_{des.replace(" ", "")}.bin'; cc.base(epoch, fn, True); break
        except Exception as ex:
            print('retry', des, ex, flush=True); time.sleep(60)
    sim = rebound.Simulation(fn); sim.integrator = 'ias15'
    a, e, inc, node, peri, M = els[0]
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
    sim.N_active = sim.N - 1
    sim.init_megno(seed=1)
    out = []
    for tt in [T * f for f in (0.05, 0.1, 0.2, 0.5, 1.0)]:
        sim.integrate(tt)
        lce = sim.lyapunov()
        out.append(dict(t=tt, megno=sim.megno(), lyap_time_yr=(1 / lce if lce > 0 else None)))
    return dict(object=des, cond=meta['cond'], arc=meta['arc'], checkpoints=out)


if __name__ == '__main__':
    out, T = sys.argv[1], float(sys.argv[2]); names = sys.argv[3:]
    with mp.Pool(len(names)) as pool:
        R = pool.map(run, [(n, T) for n in names], chunksize=1)
    for r in R: print(json.dumps(r))
    json.dump(R, open(out, 'w'), indent=1)
