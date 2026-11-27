#!/usr/bin/env python
"""Census screen: nominal-orbit co-orbital classification for every catalogued object in a planet's zone.

Zone = |a - a_p| < max resonance width (Pan & Gallardo 2025, Table 1; Venus by scaling).
Each nominal orbit (JPL SBDB, standard epoch) is integrated backward and forward with REBOUND/MERCURIUS:
  - Venus/Earth/Mars: Sun + all 8 planets (Earth-Moon barycentre), T = +-3 kyr, sampled every 1 yr
  - Saturn: Sun(+inner masses) + 4 giants, T = +-20 kyr, every 5 yr
  - Uranus: same, T = +-60 kyr, every 20 yr; Neptune: T = +-100 kyr, every 20 yr
Angles recorded: phi = lambda - lambda_p (prograde 1:1), and for i > 90 deg also the retrograde 1:-1 angles
  phiA = lambda* - lambda_p - 2 omega  and  phiB = lambda* - lambda_p,  lambda* = M + omega - Omega.
Labels at two window scales (short ~1 libration period, long ~2.5 periods), centred on t = 0, using
coorb_analyze.label (turning-point criterion). Writes OUT.jsonl (labels + metadata) and OUT.npz (series).
usage: coorb_screen.py PLANET OUT [nproc=30] [limit=0]
"""
import sys, json, math, urllib.request, urllib.parse, multiprocessing as mp
import numpy as np
sys.path.insert(0, '/home/rithin_nagaraj/coorb')
from coorb_analyze import label

CFG = {  # a_p, half-width (au), T (yr), sample (yr), dt (yr), windows (short, long), inner planets explicit?
    'Venus':   (0.7233, 0.020, 3000, 1, 0.002, (300, 1000), True),
    'Earth':   (1.0000, 0.025, 3000, 1, 0.002, (300, 1000), True),
    'Mars':    (1.5237, 0.020, 3000, 1, 0.004, (400, 1200), True),
    'Saturn':  (9.537, 1.10, 20000, 5, 0.1, (1500, 4000), False),
    'Uranus':  (19.19, 1.25, 60000, 20, 0.5, (6000, 15000), False),
    'Neptune': (30.07, 2.00, 100000, 20, 0.5, (10000, 25000), False),
}
EPOCH = 2461200.5
FIELDS = 'spkid,full_name,pdes,kind,a,e,i,om,w,ma,epoch,condition_code,data_arc,n_obs_used,H,first_obs,last_obs'


def query(planet):
    ap, hw = CFG[planet][:2]
    cdata = json.dumps({"AND": [f"a|RG|{ap - hw:.4f}|{ap + hw:.4f}"]})
    url = 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode(
        {'fields': FIELDS, 'sb-cdata': cdata, 'full-prec': 'true'})
    d = json.load(urllib.request.urlopen(url, timeout=300))
    return [dict(zip(d['fields'], r)) for r in d['data']]


def base(planet, fn):
    import rebound
    inner = CFG[planet][6]
    sim = rebound.Simulation(); sim.units = ('yr', 'AU', 'Msun')
    date = f'JD{EPOCH}'
    sim.add('10', date=date, hash='Sun')
    if inner:
        for n, i in [('Mercury', '199'), ('Venus', '299'), ('Earth', '3'), ('Mars', '499')]:
            sim.add(i, date=date, hash=n)
    else:
        sim.particles[0].m += 1.66e-7 + 2.447e-6 + 3.04e-6 + 3.227e-7
    for n, i in [('Jupiter', '599'), ('Saturn', '699'), ('Uranus', '799'), ('Neptune', '899')]:
        sim.add(i, date=date, hash=n)
    sim.move_to_com(); sim.save_to_file(fn)


G = {}
def init(fn, planet):
    import rebound
    G.update(sim=rebound.Simulation(fn), planet=planet)


def wrap(x):
    return (math.degrees(x) + 180) % 360 - 180


def run(row):
    planet = G['planet']
    ap, hw, T, samp, dt, wins, inner = CFG[planet]
    a, e, inc, om, w, ma = (float(row[k]) for k in ('a', 'e', 'i', 'om', 'w', 'ma'))
    retro = inc > 90
    series = {}
    for direction in (-1, 1):
        sim = G['sim'].copy(); sim.integrator = 'mercurius'; sim.dt = dt * direction
        sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=math.radians(inc), Omega=math.radians(om),
                omega=math.radians(w), M=math.radians(ma))
        sim.N_active = sim.N - 1
        n = int(T / samp)
        P = np.full((n, 3), np.nan); A = np.full(n, np.nan)
        for k in range(n):
            try:
                sim.integrate(direction * (k + 1) * samp)
                o = sim.particles[-1].orbit(primary=sim.particles['Sun'])
                op = sim.particles[planet].orbit(primary=sim.particles['Sun'])
            except Exception:
                break
            if not (0 < o.a < 10 * ap): break
            P[k, 0] = wrap(o.l - op.l)
            if retro:
                lstar = o.M + o.omega - o.Omega
                P[k, 1] = wrap(lstar - op.l - 2 * o.omega)
                P[k, 2] = wrap(lstar - op.l)
            A[k] = o.a
        series[direction] = (P, A)
    P = np.concatenate([series[-1][0][::-1], series[1][0]]); A = np.concatenate([series[-1][1][::-1], series[1][1]])
    mid = P.shape[0] // 2
    labs = {}
    for wname, W in zip(('short', 'long'), wins):
        h = int(W / samp / 2)
        for j, ang in enumerate(('phi', 'phiA', 'phiB')):
            if j > 0 and not retro: continue
            labs[f'{ang}_{wname}'] = label(P[mid - h:mid + h, j])
    meta = {k: row.get(k) for k in ('full_name', 'pdes', 'kind', 'a', 'e', 'i', 'condition_code', 'data_arc', 'n_obs_used', 'H', 'first_obs', 'last_obs')}
    meta['full_name'] = (meta['full_name'] or '').strip()
    return meta, labs, P.astype(np.float32), A.astype(np.float32)


if __name__ == '__main__':
    planet, out = sys.argv[1], sys.argv[2]
    nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    rows = query(planet)
    skipped = [r['pdes'] for r in rows if not r['epoch'] or abs(float(r['epoch']) - EPOCH) > 0.6 or not r['e'] or float(r['e']) >= 1]
    if '--only-skipped' in sys.argv:
        # Fallback: heliocentric osculating elements at EPOCH from JPL Horizons (it propagates each orbit,
        # comets included with their own non-grav model where applicable).
        import rebound
        fixed = []
        for r in rows:
            if r['pdes'] not in set(skipped): continue
            try:
                s = rebound.Simulation(); s.units = ('yr', 'AU', 'Msun')
                s.add('10', date=f'JD{EPOCH}'); s.add(f"DES={r['pdes']};", date=f'JD{EPOCH}')
                o = s.particles[1].orbit(primary=s.particles[0])
                if o.e >= 1: continue
                r = dict(r, a=o.a, e=o.e, i=math.degrees(o.inc), om=math.degrees(o.Omega) % 360,
                         w=math.degrees(o.omega) % 360, ma=math.degrees(o.M) % 360, epoch=EPOCH)
                fixed.append(r)
            except Exception as ex:
                print('horizons failed', r['pdes'], str(ex)[:80], flush=True)
        rows, skipped = fixed, [p for p in skipped if p not in {r['pdes'] for r in fixed}]
    rows = [r for r in rows if r['pdes'] not in set(skipped)]
    if limit: rows = rows[:limit]
    print(planet, 'zone objects:', len(rows), 'skipped (non-standard epoch / hyperbolic):', len(skipped), flush=True)
    fn = out + '.base.bin'; base(planet, fn)
    metas, labsl, Ps, As = [], [], [], []
    with mp.Pool(nproc, initializer=init, initargs=(fn, planet)) as pool, open(out + '.jsonl', 'w') as fo:
        for meta, labs, P, A in pool.imap(run, rows, chunksize=1):
            fo.write(json.dumps(dict(meta, **labs)) + '\n'); fo.flush()
            metas.append(meta['pdes']); Ps.append(P); As.append(A)
    np.savez_compressed(out + '.npz', pdes=np.array(metas), P=np.array(Ps), A=np.array(As),
                        samp=CFG[planet][3], T=CFG[planet][2], skipped=np.array(skipped))
    print('done', out, flush=True)
