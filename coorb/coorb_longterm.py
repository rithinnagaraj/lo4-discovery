#!/usr/bin/env python
"""Long-term stability of covariance clones (Neptune/Uranus Trojans).

Re-uses the clone initial conditions saved by coorb_clones.py (els, at the covariance epoch), builds the
Sun (+ inner-planet masses) + Jupiter..Neptune at that epoch from Horizons, and integrates every clone with
WHFast (symplectic corrector 11) at step dt for T years. phi = lambda - lambda_p is sampled every `samp` yr.
A clone is 'lost' from L5 (L4) when phi leaves (-180, 0) ((0, 180)); we record that time, plus the libration
centre, half-amplitude and period over the first Myr.
usage: coorb_longterm.py CLONES.npz PLANET L5|L4 T_years OUT.json [dt=1] [samp=500] [nproc=30]
"""
import sys, json, math, multiprocessing as mp
import numpy as np


def build(epoch, fn):
    import rebound
    sim = rebound.Simulation(); sim.units = ('yr', 'AU', 'Msun')
    date = f'JD{epoch}'
    sim.add('10', date=date, hash='Sun')
    sim.particles[0].m += 1.66e-7 + 2.447e-6 + 3.04e-6 + 3.227e-7
    for n, i in [('Jupiter', '5'), ('Saturn', '6'), ('Uranus', '7'), ('Neptune', '8')]:
        sim.add(i, date=date, hash=n)
    sim.move_to_com(); sim.save_to_file(fn)


G = {}
def init(fn, planet, side, T, dt, samp):
    import rebound
    G.update(sim=rebound.Simulation(fn), planet=planet, side=side, T=T, dt=dt, samp=samp)


def run(args):
    idx, el = args
    sim = G['sim'].copy()
    sim.integrator = 'whfast'; sim.ri_whfast.safe_mode = 0; sim.ri_whfast.corrector = 11; sim.dt = G['dt']
    a, e, inc, node, peri, M = el
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
    sim.N_active = sim.N - 1
    pl = sim.particles[G['planet']]; tp = sim.particles[-1]
    n = int(G['T'] / G['samp'])
    lost = None; phis = []
    t0 = sim.t
    for k in range(n):
        sim.integrate(t0 + (k + 1) * G['samp'], exact_finish_time=0)
        o = tp.orbit(primary=sim.particles['Sun']); op = pl.orbit(primary=sim.particles['Sun'])
        phi = (math.degrees(o.l - op.l) + 180) % 360 - 180
        if (k + 1) * G['samp'] <= 1e6: phis.append(phi)
        ok = (-180 < phi < 0) if G['side'] == 'L5' else (0 < phi < 180)
        if not ok or not (0 < o.a < 100):
            lost = (k + 1) * G['samp']; break
    ph = np.array(phis)
    res = dict(clone=idx, lost_at=lost, survived=lost is None)
    if len(ph) > 10:
        res.update(centre=float(np.mean(ph)), half_amp=float((ph.max() - ph.min()) / 2))
    return res


if __name__ == '__main__':
    fn, planet, side, T, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
    dt = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
    samp = float(sys.argv[7]) if len(sys.argv) > 7 else 500
    nproc = int(sys.argv[8]) if len(sys.argv) > 8 else 30
    D = np.load(fn, allow_pickle=True)
    meta = json.loads(str(D['meta']))
    import os, urllib.request, urllib.parse
    d = json.load(urllib.request.urlopen('https://ssd-api.jpl.nasa.gov/sbdb.api?' + urllib.parse.urlencode(
        {'sstr': str(D['des']).split(' (')[0], 'cov': 'mat', 'full-prec': '1'}), timeout=120))
    epoch = float(d['orbit']['covariance']['epoch'])
    if os.environ.get('COORB_EPOCH'): epoch = float(os.environ['COORB_EPOCH'])
    base = out + '.base.bin'; build(epoch, base)
    els = D['els']
    with mp.Pool(nproc, initializer=init, initargs=(base, planet, side, T, dt, samp)) as pool:
        R = pool.map(run, list(enumerate(els)), chunksize=1)
    surv = [r for r in R if r['survived']]
    summ = dict(object=str(D['des']), side=side, T=T, dt=dt, nclones=len(R), survived=len(surv),
                frac=len(surv) / len(R), nominal_survived=R[0]['survived'], nominal_lost_at=R[0]['lost_at'],
                lost_times=sorted([r['lost_at'] for r in R if not r['survived']]),
                centre_median=float(np.median([r['centre'] for r in R if 'centre' in r])),
                half_amp_median=float(np.median([r['half_amp'] for r in R if 'half_amp' in r])))
    json.dump(dict(summary=summ, clones=R), open(out, 'w'))
    print(json.dumps(summ))
