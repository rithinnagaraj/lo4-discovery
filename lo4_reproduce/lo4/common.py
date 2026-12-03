"""Shared paths, orbit-clone sampling and N-body propagation for the 2026 LO4 reproduction kit."""
import json, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / 'data', ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebound
from astropy.time import Time
from orbit import bary, earth, moonb, vel, ecl2eq, GMR, K2, C_AUD

SOL = json.load(open(DATA / 'sbdb_2026LO4_soln1.json'))
EP = SOL['cov_epoch_jd_tdb']; MEAN = np.array(SOL['cov_mean']); COV = np.array(SOL['cov'])
H_MAG, G_SLOPE = SOL['H'], SOL['G']
SITES = {'CTIO': (-30.16944, -70.80639), 'Palomar': (33.3563, -116.8650), 'Maunakea': (19.8261, -155.4719)}
ARCSEC = 3600.0

def clones(n=400, seed=42, mean=MEAN, cov=COV):
    """Row 0 is the nominal orbit; rows 1..n are draws from the JPL covariance."""
    rng = np.random.default_rng(seed)
    return np.vstack([mean, rng.multivariate_normal(mean, cov, n)])

def site_vector(jd_ut, site):
    lat, lon = map(np.radians, SITES[site]) if isinstance(site, str) else map(np.radians, site)
    th = np.radians((280.46061837 + 360.98564736629 * (jd_ut - 2451545.0)) % 360) + lon
    return 6378.137 / 149597870.7 * np.array([np.cos(lat) * np.cos(th), np.cos(lat) * np.sin(th), np.sin(lat)])

def _sim(S):
    sim = rebound.Simulation(); sim.G = K2; sim.integrator = 'ias15'
    sun = bary('sun', EP); vs = vel(lambda t: bary('sun', t), EP)
    sim.add(m=1.0, x=sun[0], y=sun[1], z=sun[2], vx=vs[0], vy=vs[1], vz=vs[2])
    for nm in ['mercury', 'venus', 'earth', 'moon', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune']:
        fn = earth if nm == 'earth' else moonb if nm == 'moon' else (lambda t, n=nm: bary(n, t))
        r = fn(EP); v = vel(fn, EP); sim.add(m=GMR[nm], x=r[0], y=r[1], z=r[2], vx=v[0], vy=v[1], vz=v[2])
    for e, q, tp, om, w, inc in S:
        a = q / (1 - e); M = np.sqrt(K2 / a ** 3) * (EP - tp)
        t = rebound.Simulation(); t.G = K2; t.add(m=1.0)
        t.add(primary=t.particles[0], a=a, e=e, inc=np.radians(inc), Omega=np.radians(om), omega=np.radians(w), M=M)
        p = t.particles[1]; r = ecl2eq @ np.array(p.xyz); v = ecl2eq @ np.array(p.vxyz)
        sim.add(m=0, x=sun[0] + r[0], y=sun[1] + r[1], z=sun[2] + r[2], vx=vs[0] + v[0], vy=vs[1] + v[1], vz=vs[2] + v[2])
    sim.N_active = 10; sim.t = EP
    return sim

def propagate(S, times_utc, site=None):
    """Astrometric RA/Dec (deg, ICRF) of every clone at each UTC time, with light-time; geocentric unless site given.
    Returns dict iso -> dict(ra, dec, r_helio, delta, phase, elong, sky) arrays over clones."""
    out = {}
    order = sorted(times_utc, key=lambda s: Time(s, scale='utc').jd)
    fwd = [s for s in order if Time(s, scale='utc').tt.jd >= EP]; back = [s for s in order if Time(s, scale='utc').tt.jd < EP][::-1]
    for group in (fwd, back):
        sim = _sim(S)
        for iso in group:
            t = Time(iso, scale='utc'); jd = t.tt.jd
            sim.integrate(jd, exact_finish_time=1)
            o = earth(jd) + (site_vector(t.jd, site) if site else 0); sun = np.array(sim.particles[0].xyz)
            R = []
            for k in range(10, sim.N):
                p = sim.particles[k]; r = np.array(p.xyz); v = np.array(p.vxyz); rho = r - o
                for _ in range(3):
                    tau = np.linalg.norm(rho) / C_AUD; rho = r - v * tau - o
                d = np.linalg.norm(rho); rs = r - v * tau - sun; so = o - sun
                ph = np.degrees(np.arccos(np.dot(-rs, -rho) / (np.linalg.norm(rs) * d)))
                el = np.degrees(np.arccos(np.dot(rho, -so) / (d * np.linalg.norm(so))))
                re = ecl2eq.T @ rho; se = ecl2eq.T @ (-so)
                dl = (np.degrees(np.arctan2(re[1], re[0]) - np.arctan2(se[1], se[0])) + 180) % 360 - 180
                R.append((np.degrees(np.arctan2(rho[1], rho[0])) % 360, np.degrees(np.arcsin(rho[2] / d)), np.linalg.norm(rs), d, ph, el, dl))
            R = np.array(R)
            out[iso] = dict(ra=R[:, 0], dec=R[:, 1], r_helio=R[:, 2], delta=R[:, 3], phase=R[:, 4], elong=R[:, 5], dlam=R[:, 6])
    return out

def hg_mag(r, delta, phase, H=H_MAG, G=G_SLOPE):
    a = np.radians(phase); t = np.tan(a / 2)
    phi = (1 - G) * np.exp(-3.33 * t ** 0.63) + G * np.exp(-1.87 * t ** 1.22)
    return H + 5 * np.log10(r * delta) - 2.5 * np.log10(phi)

def offsets(ra, dec, ra0=None, dec0=None):
    """Tangent-plane offsets (arcsec) of all clones from the nominal (row 0) or a given point."""
    ra0 = ra[0] if ra0 is None else ra0; dec0 = dec[0] if dec0 is None else dec0
    return np.vstack([((ra - ra0 + 180) % 360 - 180) * np.cos(np.radians(dec0)) * ARCSEC, (dec - dec0) * ARCSEC]).T

def ellipse(xy):
    """3-sigma semi-major, semi-minor (arcsec) and position angle (deg E of N) of a clone cloud."""
    ev, evec = np.linalg.eigh(np.cov(xy.T)); u = evec[:, 1]
    return 3 * np.sqrt(ev[1]), 3 * np.sqrt(max(ev[0], 0)), np.degrees(np.arctan2(u[0], u[1])) % 180

FRAMES = {  # DECam cutouts of the 2015 exposures (mid-exposure UTC, from DATE-OBS + EXPTIME/2)
    '2015-09-02T00:02:36': DATA / 'decam_cutouts' / '2015-09-02T000236_i_30s_N8.fits.fz',
    '2015-09-03T23:48:12': DATA / 'decam_cutouts' / '2015-09-03T234812_i_60s_N20.fits.fz',
    '2015-09-04T00:00:50': DATA / 'decam_cutouts' / '2015-09-04T000050_i_60s_N24.fits.fz'}
CANDIDATE = (205.274019, -9.692412)   # 2015-09-03 23:48:12 UTC source found by s11_line_search.py
PIXSCALE = 0.2625                     # arcsec/pixel (DECam)
