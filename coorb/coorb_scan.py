#!/usr/bin/env python
"""Whole-catalogue co-orbital classifier (prograde and retrograde) for one planet.

1. Query JPL SBDB for every object whose osculating semimajor axis lies in the planet's co-orbital zone.
2. Integrate the nominal orbit (and optional clones) with REBOUND (MERCURIUS), with the Sun and planets
   taken from JPL Horizons at the common epoch.
3. Sample the resonant angle phi = lambda - lambda_p (for retrograde orbits, the 1:-1 angle
   phi* = lambda - lambda_p - 2*Omega, after Morais & Namouni 2013), and classify each time window:
     L4  : phi stays inside (0, 180) and its mean is near +60
     L5  : phi stays inside (-180, 0)
     QS  : phi librates about 0 and never reaches +-180
     HS  : phi librates about 180 and never crosses 0
     CP  : compound / other bounded libration
     circ: circulating (phi covers > 340 deg in the window)
usage: coorb_scan.py PLANET OUTPREFIX [years=20000] [window=2000] [nproc=30]
"""
import sys, json, math, urllib.request, urllib.parse, multiprocessing as mp
import numpy as np

PL = {  # planet: (Horizons id, a [au], zone half-width as fraction of a, dt [yr], fold inner planets?)
    'Venus':   ('299', 0.7233, 0.020, 0.005, False),
    'Earth':   ('399', 1.0000, 0.020, 0.005, False),
    'Mars':    ('499', 1.5237, 0.015, 0.008, False),
    'Saturn':  ('699', 9.537, 0.06, 0.25, True),
    'Uranus':  ('799', 19.19, 0.05, 0.5, True),
    'Neptune': ('899', 30.07, 0.04, 0.5, True),
}
EPOCH = 2461200.5  # SBDB standard epoch (2026-Jun-?); objects at other epochs are skipped
FIELDS = 'spkid,full_name,pdes,prefix,kind,a,e,i,om,w,ma,epoch,condition_code,data_arc,n_obs_used,H,first_obs,last_obs'


def query(planet):
    _, ap, frac, _, _ = PL[planet]
    lo, hi = ap * (1 - frac), ap * (1 + frac)
    cdata = json.dumps({"AND": [f"a|RG|{lo:.4f}|{hi:.4f}"]})
    url = 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode(
        {'fields': FIELDS, 'sb-cdata': cdata, 'full-prec': 'true'})
    d = json.load(urllib.request.urlopen(url, timeout=300))
    rows = [dict(zip(d['fields'], r)) for r in d['data']]
    return rows


def base_sim(planet):
    import rebound
    hid, ap, _, dt, fold = PL[planet]
    sim = rebound.Simulation()
    sim.units = ('yr', 'AU', 'Msun')
    date = f'JD{EPOCH}'
    names = ['Sun', 'Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune']
    ids = ['10', '199', '299', '399', '499', '599', '699', '799', '899']
    if fold:  # giant-planet zones: inner planets' mass added to the Sun (standard practice)
        sim.add('10', date=date, hash='Sun')
        sim.particles[0].m += sum([1.66e-7, 2.447e-6, 3.04e-6, 3.227e-7])
        for n, i in zip(names[5:], ids[5:]): sim.add(i, date=date, hash=n)
    else:
        for n, i in zip(names, ids):
            sim.add(i if n != 'Earth' else '3', date=date, hash=n)  # Earth-Moon barycentre
    sim.move_to_com()
    return sim


def classify(phi):
    """phi in degrees, wrapped to (-180,180]."""
    rng = np.ptp(np.unwrap(np.radians(phi))) * 180 / np.pi
    if rng > 340: return 'circ'
    if np.all(phi > 0) and np.all(phi < 180): return 'L4'
    if np.all(phi < 0) and np.all(phi > -180): return 'L5'
    p180 = (phi + 360) % 360  # 0..360, centred at 180
    if np.all(np.abs(phi) < 179.5) and np.min(np.abs(phi)) < 30 and np.ptp(phi) < 340:
        if (phi.min() < 0 < phi.max()): return 'QS'
    if np.all((p180 > 0.5) & (p180 < 359.5)) and (p180.min() < 180 < p180.max()): return 'HS'
    return 'CP'


_SIM = None
def init(planet, ser):
    global _SIM, _PLANET
    import rebound
    _PLANET = planet
    _SIM = rebound.Simulation(ser)


def run_one(args):
    row, years, window, nclones, seed = args
    import rebound
    planet = _PLANET
    hid, ap, frac, dt, fold = PL[planet]
    out = []
    rng = np.random.default_rng(seed)
    a, e, inc, om, w, ma = (float(row[k]) for k in ('a', 'e', 'i', 'om', 'w', 'ma'))
    for c in range(1 + nclones):
        sim = _SIM.copy()
        sim.integrator = 'mercurius'
        sim.dt = dt
        ac = a if c == 0 else a * (1 + rng.normal(0, 1) * 1e-4)  # crude clone: 1e-4 relative a jitter
        mac = ma if c == 0 else (ma + rng.normal(0, 0.01)) % 360
        sim.add(primary=sim.particles['Sun'], m=0, a=ac, e=e, inc=math.radians(inc), Omega=math.radians(om),
                omega=math.radians(w), M=math.radians(mac))
        sim.N_active = sim.N - 1
        pl = sim.particles[planet]; tp = sim.particles[-1]
        retro = inc > 90
        nsamp = int(years / 10)
        phis = np.empty(nsamp); avals = np.empty(nsamp)
        ok = True
        for k in range(nsamp):
            try:
                sim.integrate(sim.t + 10)
            except Exception:
                ok = False; break
            o = tp.orbit(primary=sim.particles['Sun']); op = pl.orbit(primary=sim.particles['Sun'])
            if o.a < 0 or o.a > 1e3: ok = False; break
            lam = o.l; lamp = op.l
            if retro:
                # retrograde 1:-1 critical angle (Morais & Namouni 2013): phi* = lambda* - lambda_p - 2*omega,
                # with lambda* = M + omega - Omega (retrograde mean longitude)
                ph = (o.M + o.omega - o.Omega) - lamp - 2 * o.omega
            else:
                ph = lam - lamp
            phis[k] = (math.degrees(ph) + 180) % 360 - 180
            avals[k] = o.a
        n = k + 1 if ok else k
        phis, avals = phis[:n], avals[:n]
        nw = int(window / 10)
        states = [classify(phis[j:j + nw]) for j in range(0, max(n - nw + 1, 1), nw)] if n >= nw else []
        out.append(dict(clone=c, ok=ok, years=n * 10, states=states,
                        phi0=float(phis[0]) if n else None, amean=float(avals.mean()) if n else None))
    return dict(name=row['full_name'].strip(), pdes=row['pdes'], a=a, e=e, i=inc, H=row.get('H'),
                cc=row.get('condition_code'), arc=row.get('data_arc'), nobs=row.get('n_obs_used'),
                first=row.get('first_obs'), last=row.get('last_obs'), kind=row.get('kind'), runs=out)


if __name__ == '__main__':
    planet, outp = sys.argv[1], sys.argv[2]
    years = float(sys.argv[3]) if len(sys.argv) > 3 else 20000
    window = float(sys.argv[4]) if len(sys.argv) > 4 else 2000
    nproc = int(sys.argv[5]) if len(sys.argv) > 5 else 30
    nclones = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    rows = query(planet)
    rows = [r for r in rows if r['epoch'] and abs(float(r['epoch']) - EPOCH) < 0.6 and r['a'] and r['e'] and float(r['e']) < 1]
    print(planet, 'objects in zone at std epoch:', len(rows), flush=True)
    json.dump(rows, open(outp + '.query.json', 'w'))
    sim = base_sim(planet)
    import tempfile, os
    fn = outp + '.base.bin'; sim.save_to_file(fn)
    with mp.Pool(nproc, initializer=init, initargs=(planet, fn)) as pool, open(outp + '.jsonl', 'w') as fo:
        for r in pool.imap_unordered(run_one, [(r, years, window, nclones, k) for k, r in enumerate(rows)]):
            fo.write(json.dumps(r) + '\n'); fo.flush()
