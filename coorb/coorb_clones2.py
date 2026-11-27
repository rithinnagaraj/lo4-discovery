#!/usr/bin/env python
"""Covariance-clone verification for co-orbital candidates of ANY planet (Venus..Neptune).

Generalises coorb_clones.py:
  * terrestrial planets: Sun + Mercury, Venus, Earth-Moon barycentre, Mars + 4 giant barycentres (all explicit)
  * giant planets: Sun (+ inner-planet masses) + giant-planet barycentres
  * angles: phi = lambda - lambda_p (prograde 1:1) and, for i > 90 deg, the retrograde 1:-1 angle
    phi* = lambda* - lambda_p - 2 varpi*,  lambda* = M + omega - Omega, varpi* = omega - Omega
    (Morais & Namouni 2013), i.e. phi* = M - omega + Omega - lambda_p.
  * clones from the JPL covariance (e, q, tp, node, peri, i) at the covariance epoch; clone 0 = nominal.
Saves t, phi, a, e, i (clones x samples) plus the clone elements.
usage: coorb_clones2.py "DES" PLANET OUT.npz n tback tfwd step dt nproc
"""
import sys, json, math, urllib.request, urllib.parse, multiprocessing as mp
import numpy as np

GM_SUN = 4 * math.pi ** 2
INNER = {'Mercury', 'Venus', 'Earth', 'Mars'}


def fetch(des):
    url = 'https://ssd-api.jpl.nasa.gov/sbdb.api?' + urllib.parse.urlencode({'sstr': des, 'cov': 'mat', 'full-prec': '1'})
    return json.load(urllib.request.urlopen(url, timeout=120))


def clones_from_cov(d, n, seed=1):
    orb = d['orbit']; cov = orb['covariance']; labels = cov['labels']; epoch = float(cov['epoch'])
    el = {e['name']: float(e['value']) for e in cov['elements']}
    el['node'] = el.get('node', el.get('om')); el['peri'] = el.get('peri', el.get('w'))
    C = np.array(cov['data'], dtype=float)
    keep = [j for j, k in enumerate(labels) if k in ('e', 'q', 'tp', 'node', 'peri', 'i')]  # drop non-grav (A1, A2..)
    labels = [labels[j] for j in keep]; C = C[np.ix_(keep, keep)]
    mean = np.array([el[k] for k in labels])
    import os; C = C * float(os.environ.get("COV_SCALE", "1")) ** 2  # stress test: inflate sigmas
    X = np.random.default_rng(seed).multivariate_normal(mean, C, size=n); X[0] = mean
    out = []
    for x in X:
        p = dict(zip(labels, x))
        a = p['q'] / (1 - p['e'])
        M = (math.sqrt(GM_SUN / a ** 3) * (epoch - p['tp']) / 365.25) % (2 * math.pi)
        out.append((a, p['e'], math.radians(p['i']), math.radians(p['node']), math.radians(p['peri']), M))
    meta = dict(cond=orb.get('condition_code'), arc=orb.get('data_arc'), nobs=orb.get('n_obs_used'),
                first=orb.get('first_obs'), last=orb.get('last_obs'), soln=orb.get('soln_date'), epoch=epoch)
    return epoch, out, meta


def base(epoch, fn, inner):
    import rebound
    sim = rebound.Simulation(); sim.units = ('yr', 'AU', 'Msun')
    date = f'JD{epoch}'
    sim.add('10', date=date, hash='Sun')
    if inner:
        for n, i in [('Mercury', '199'), ('Venus', '299'), ('Earth', '3'), ('Mars', '499')]:
            sim.add(i, date=date, hash=n)
    else:
        sim.particles[0].m += 1.66e-7 + 2.447e-6 + 3.04e-6 + 3.227e-7
    for n, i in [('Jupiter', '5'), ('Saturn', '6'), ('Uranus', '7'), ('Neptune', '8')]:
        sim.add(i, date=date, hash=n)
    sim.move_to_com(); sim.save_to_file(fn)


G = {}
def init(fn, planet, tback, tfwd, step, dt):
    import rebound
    G.update(sim=rebound.Simulation(fn), planet=planet, tback=tback, tfwd=tfwd, step=step, dt=dt)


def run(el):
    res = {}
    for direction, T in ((-1, G['tback']), (1, G['tfwd'])):
        sim = G['sim'].copy(); sim.integrator = 'mercurius'; sim.dt = G['dt'] * direction
        a, e, inc, node, peri, M = el
        sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
        sim.N_active = sim.N - 1
        t0 = sim.t; nst = int(T / G['step'])
        out = np.full((4, nst), np.nan)
        for k in range(nst):
            try:
                sim.integrate(t0 + direction * (k + 1) * G['step'])
                o = sim.particles[-1].orbit(primary=sim.particles['Sun'])
                op = sim.particles[G['planet']].orbit(primary=sim.particles['Sun'])
            except Exception:
                break
            if not (0 < o.a < 200) or o.e >= 1: break
            if o.inc > math.pi / 2:
                x = o.M - o.omega + o.Omega - op.l
            else:
                x = o.l - op.l
            out[:, k] = ((math.degrees(x) + 180) % 360 - 180, o.a, o.e, math.degrees(o.inc))
        res[direction] = out
    return np.concatenate([res[-1][:, ::-1], res[1]], axis=1)


if __name__ == '__main__':
    des, planet, out = sys.argv[1], sys.argv[2], sys.argv[3]
    n, tback, tfwd, step, dt = int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])
    nproc = int(sys.argv[9])
    d = fetch(des)
    epoch, els, meta = clones_from_cov(d, n)
    print(des, d['object']['fullname'], meta, flush=True)
    fn = out + '.base.bin'; base(epoch, fn, planet in INNER)
    with mp.Pool(nproc, initializer=init, initargs=(fn, planet, tback, tfwd, step, dt)) as pool:
        R = np.array(pool.map(run, els, chunksize=1))
    t = np.concatenate([-np.arange(int(tback / step), 0, -1) * step, np.arange(1, int(tfwd / step) + 1) * step])
    np.savez_compressed(out, t=t, phi=R[:, 0], a=R[:, 1], e=R[:, 2], i=R[:, 3], els=np.array(els),
                        meta=json.dumps(meta), des=des, planet=planet)
    print('saved', out, R.shape, flush=True)
