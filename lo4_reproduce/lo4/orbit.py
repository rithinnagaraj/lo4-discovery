"""2026 LO4: propagate the JPL SBDB solution (JPL 1, epoch JD 2461200.5 TDB) with REBOUND (IAS15),
Sun + 8 planets + Moon initialised from DE421; geocentric astrometric RA/Dec with light-time."""
import numpy as np, rebound, de421
from jplephem import Ephemeris
E = Ephemeris(de421)
AU_KM = 149597870.700
C_AUD = 173.144632674  # speed of light, au/day
K2 = 0.01720209895**2
EMRAT = 81.30056
OBL = np.deg2rad(84381.448/3600)
# SBDB solution (soln_date 2026-10-21), heliocentric ecliptic J2000
EL = dict(epoch=2461200.5, a=0.7217597221969103, e=0.1944727872110572, i=25.09652074312002,
          om=307.9423620260661, w=110.2296677978562, ma=109.1970785031195)
H, G = 18.98, 0.15
def bary(name, jd):
    return np.asarray(E.position(name, jd)).ravel()/AU_KM
def earth(jd):
    emb = bary('earthmoon', jd); moon = bary('moon', jd)   # moon is geocentric
    return emb - moon/(1+EMRAT)
def moonb(jd):
    emb = bary('earthmoon', jd); moon = bary('moon', jd)
    return emb + moon*EMRAT/(1+EMRAT)
def vel(fn, jd, h=1e-3):
    return (fn(jd+h)-fn(jd-h))/(2*h)
ecl2eq = np.array([[1,0,0],[0,np.cos(OBL),-np.sin(OBL)],[0,np.sin(OBL),np.cos(OBL)]])
GMR = {'mercury':1/6023600,'venus':1/408523.71,'earth':1/328900.56*EMRAT/(1+EMRAT),'moon':1/328900.56/(1+EMRAT),
       'mars':1/3098708,'jupiter':1/1047.3486,'saturn':1/3497.898,'uranus':1/22902.98,'neptune':1/19412.24}
def helio_state(el, mu=K2):
    s = rebound.Simulation(); s.G = 1.0
    s.add(m=mu)
    s.add(primary=s.particles[0], a=el['a'], e=el['e'], inc=np.deg2rad(el['i']), Omega=np.deg2rad(el['om']),
          omega=np.deg2rad(el['w']), M=np.deg2rad(el['ma']))
    p = s.particles[1]
    return np.array(p.xyz), np.array(p.vxyz)
def build(el=EL, jd0=None):
    jd0 = el['epoch'] if jd0 is None else jd0
    sim = rebound.Simulation(); sim.G = K2; sim.integrator = 'ias15'
    sun = bary('sun', jd0); vsun = vel(lambda t: bary('sun', t), jd0)
    sim.add(m=1.0, x=sun[0], y=sun[1], z=sun[2], vx=vsun[0], vy=vsun[1], vz=vsun[2])
    for nm in ['mercury','venus','earth','moon','mars','jupiter','saturn','uranus','neptune']:
        fn = earth if nm=='earth' else moonb if nm=='moon' else (lambda t, n=nm: bary(n, t))
        r = fn(jd0); v = vel(fn, jd0)
        sim.add(m=GMR[nm], x=r[0], y=r[1], z=r[2], vx=v[0], vy=v[1], vz=v[2])
    r, v = helio_state(el)
    r = ecl2eq @ r; v = ecl2eq @ v
    sim.add(m=0, x=sun[0]+r[0], y=sun[1]+r[1], z=sun[2]+r[2], vx=vsun[0]+v[0], vy=vsun[1]+v[1], vz=vsun[2]+v[2])
    sim.N_active = 10; sim.t = jd0
    return sim
def ephem(jds, el=EL, obs=earth):
    """jds must be monotonic (all before or all after epoch). Returns dict of arrays."""
    sim = build(el); out = []
    for jd in jds:
        sim.integrate(jd, exact_finish_time=1)
        p = sim.particles[-1]; r = np.array(p.xyz); v = np.array(p.vxyz)
        sun = np.array(sim.particles[0].xyz)
        o = obs(jd); rho = r - o
        for _ in range(3):
            tau = np.linalg.norm(rho)/C_AUD
            rho = (r - v*tau) - o
        d = np.linalg.norm(rho)
        rs = (r - v*tau) - sun  # helio at emission (approx sun static)
        so = o - sun
        ra = np.degrees(np.arctan2(rho[1], rho[0])) % 360; dec = np.degrees(np.arcsin(rho[2]/d))
        rh = np.linalg.norm(rs); de = d; ro = np.linalg.norm(so)
        elong = np.degrees(np.arccos(np.dot(rho, -so)/(d*ro)))
        phase = np.degrees(np.arccos(np.dot(-rs, -rho)/(rh*de)))
        a = np.radians(phase)
        phi1 = np.exp(-3.33*np.tan(a/2)**0.63); phi2 = np.exp(-1.87*np.tan(a/2)**1.22)
        V = H + 5*np.log10(rh*de) - 2.5*np.log10((1-G)*phi1 + G*phi2)
        # morning/evening: ecliptic longitude of target vs Sun as seen from observer
        re = ecl2eq.T @ rho; se = ecl2eq.T @ (-so)
        lam_t = np.degrees(np.arctan2(re[1], re[0])); lam_s = np.degrees(np.arctan2(se[1], se[0]))
        dl = (lam_t - lam_s + 180) % 360 - 180   # >0: east of Sun = evening (trails); <0: morning (leads)
        out.append((jd, ra, dec, V, elong, dl, rh, de, phase))
    return np.array(out)
