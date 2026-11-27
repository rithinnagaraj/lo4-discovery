#!/usr/bin/env python
"""Covariance-clone verification of a candidate co-orbital.

Fetches the JPL SBDB orbit and its 6x6 covariance (elements e, q, tp, node, peri, i), draws N clones,
integrates them with REBOUND (MERCURIUS; Sun + giant planets from Horizons, inner-planet mass folded
into the Sun) backward and forward, records phi = lambda - lambda_planet every `step` years, and
classifies each clone in sliding windows of length `win` years.

usage: coorb_clones.py "DESIGNATION" PLANET OUT.npz [nclones=200] [tback=50000] [tfwd=50000] [step=20] [nproc=30]
"""
import os, sys, json, math, urllib.request, urllib.parse, multiprocessing as mp
import numpy as np

PLANETS = {'Saturn': '699', 'Uranus': '799', 'Neptune': '899', 'Jupiter': '599'}
GM_SUN = 4 * math.pi ** 2  # au^3/yr^2


def fetch(des):
    url = 'https://ssd-api.jpl.nasa.gov/sbdb.api?' + urllib.parse.urlencode({'sstr': des, 'cov': 'mat', 'full-prec': '1'})
    return json.load(urllib.request.urlopen(url, timeout=120))


def clones_from_cov(d, n, seed=1):
    orb = d['orbit']
    cov = orb['covariance']
    labels = cov['labels']
    epoch = float(cov['epoch'])
    el = {e['name']: float(e['value']) for e in cov['elements']}
    el['node'] = el.get('node', el.get('om')); el['peri'] = el.get('peri', el.get('w'))
    mean = np.array([el[k] for k in labels])
    C = np.array(cov['data'], dtype=float)
    rng = np.random.default_rng(seed)
    X = rng.multivariate_normal(mean, C, size=n)
    X[0] = mean  # clone 0 = nominal
    out = []
    for x in X:
        p = dict(zip(labels, x))
        e, q, tp, node, peri, inc = p['e'], p['q'], p['tp'], p['node'], p['peri'], p['i']
        a = q / (1 - e)
        nmot = math.sqrt(GM_SUN / a ** 3)  # rad/yr
        M = (nmot * (epoch - tp) / 365.25) % (2 * math.pi)
        out.append((a, e, math.radians(inc), math.radians(node), math.radians(peri), M))
    return epoch, out, dict(labels=labels, mean=mean.tolist(), sig=np.sqrt(np.diag(C)).tolist(),
                            cond=orb.get('condition_code'), arc=orb.get('data_arc'), nobs=orb.get('n_obs_used'),
                            first=orb.get('first_obs'), last=orb.get('last_obs'), soln=orb.get('soln_date'))


def base(epoch, fn):
    import rebound
    sim = rebound.Simulation(); sim.units = ('yr', 'AU', 'Msun')
    date = f'JD{epoch}'
    sim.add('10', date=date, hash='Sun')
    sim.particles[0].m += 1.66e-7 + 2.447e-6 + 3.04e-6 + 3.227e-7
    for n, i in [('Jupiter', '5'), ('Saturn', '6'), ('Uranus', '7'), ('Neptune', '8')]:
        sim.add(i, date=date, hash=n)
    sim.move_to_com(); sim.save_to_file(fn)


G = {}
def init(fn, planet, tback, tfwd, step, dt):
    import rebound
    G.update(sim=rebound.Simulation(fn), planet=planet, tback=tback, tfwd=tfwd, step=step, dt=dt)


def run(el):
    import rebound
    res = {}
    for direction, T in ((-1, G['tback']), (1, G['tfwd'])):
        sim = G['sim'].copy()
        sim.integrator = 'mercurius'; sim.dt = G['dt'] * direction
        a, e, inc, node, peri, M = el
        sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M)
        sim.N_active = sim.N - 1
        nst = int(T / G['step'])
        phi = np.full(nst, np.nan); aa = np.full(nst, np.nan); ee = np.full(nst, np.nan); ii = np.full(nst, np.nan)
        for k in range(nst):
            try:
                sim.integrate(direction * (k + 1) * G['step'])
                o = sim.particles[-1].orbit(primary=sim.particles['Sun'])
                op = sim.particles[G['planet']].orbit(primary=sim.particles['Sun'])
            except Exception:
                break
            if not (0 < o.a < 200): break
            ang = os.environ.get('COORB_ANGLE', 'phi')
            if ang == 'phi':
                x = o.l - op.l
            else:  # retrograde 1:-1 angles, lambda* = M + omega - Omega (Morais & Namouni 2013)
                lstar = o.M + o.omega - o.Omega
                x = lstar - op.l - (2 * o.omega if ang == 'phiA' else 0.0)
            phi[k] = (math.degrees(x) + 180) % 360 - 180
            aa[k] = o.a; ee[k] = o.e; ii[k] = math.degrees(o.inc)
        res[direction] = (phi, aa, ee, ii)
    # stitch: time from -tback .. +tfwd
    pb, ab, eb, ib = (x[::-1] for x in res[-1]); pf, af, ef, if_ = res[1]
    return np.concatenate([pb, pf]), np.concatenate([ab, af]), np.concatenate([eb, ef]), np.concatenate([ib, if_])


if __name__ == '__main__':
    des, planet, out = sys.argv[1], sys.argv[2], sys.argv[3]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 200
    tback = float(sys.argv[5]) if len(sys.argv) > 5 else 50000
    tfwd = float(sys.argv[6]) if len(sys.argv) > 6 else 50000
    step = float(sys.argv[7]) if len(sys.argv) > 7 else 20
    nproc = int(sys.argv[8]) if len(sys.argv) > 8 else 30
    d = fetch(des)
    epoch, els, meta = clones_from_cov(d, n)
    print(des, d['object']['fullname'], 'epoch', epoch, meta['cond'], meta['arc'], meta['nobs'], meta['first'], meta['last'], flush=True)
    fn = out + '.base.bin'; base(epoch, fn)
    with mp.Pool(nproc, initializer=init, initargs=(fn, planet, tback, tfwd, step, 0.5)) as pool:
        R = pool.map(run, els, chunksize=1)
    phi = np.array([r[0] for r in R]); a = np.array([r[1] for r in R]); e = np.array([r[2] for r in R]); i = np.array([r[3] for r in R])
    t = np.concatenate([-np.arange(int(tback / step), 0, -1) * step, np.arange(1, int(tfwd / step) + 1) * step])
    np.savez_compressed(out, t=t, phi=phi, a=a, e=e, i=i, els=np.array(els), meta=json.dumps(meta), des=des, planet=planet)
    print('saved', out, phi.shape, flush=True)
