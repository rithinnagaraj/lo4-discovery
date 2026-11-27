"""Independent check: phi = lambda - lambda_Venus from JPL Horizons osculating heliocentric ecliptic elements
(JPL integrator + DE441 + SB441-N16 perturbers + GR), compared with our REBOUND nominal (clone 0 of c2_LO4.npz)."""
import json, sys, urllib.request, urllib.parse, numpy as np
def hz(cmd, start, stop, step):
    q = dict(format="json", COMMAND=f"'{cmd}'", OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="ELEMENTS",
             CENTER="'500@10'", REF_PLANE="ECLIPTIC", REF_SYSTEM="ICRF", START_TIME=f"'{start}'",
             STOP_TIME=f"'{stop}'", STEP_SIZE=f"'{step}'", CSV_FORMAT="YES", OUT_UNITS="AU-D")
    d = json.load(urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q), timeout=300))
    r = d["result"]
    if "$$SOE" not in r: print(r[:3000]); sys.exit(1)
    rows = [l.split(",") for l in r.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    # CSV: JD, Cal, EC, QR, IN, OM, W, Tp, N, MA, TA, A, AD, PR
    jd = np.array([float(x[0]) for x in rows]); el = np.array([[float(x[i]) for i in (2,4,5,6,9,11)] for x in rows])
    return jd, el
start, stop, step = sys.argv[1], sys.argv[2], sys.argv[3]
jd, L = hz("DES=2026 LO4;", start, stop, step)
jd2, V = hz("299", start, stop, step)
assert np.allclose(jd, jd2)
lam = lambda E: np.degrees(np.radians(E[:,2]) + np.radians(E[:,3]) + np.radians(E[:,4]))
phi = (lam(L) - lam(V) + 180) % 360 - 180
a = L[:,5]
np.savez("hz_LO4.npz", jd=jd, phi=phi, a=a, e=L[:,0], i=L[:,1])
yr = (jd - 2461247.5) / 365.25
print("span yr:", yr[0].round(1), yr[-1].round(1), "n =", len(yr))
print("a range: %.4f - %.4f" % (a.min(), a.max()))
# smooth over 5 yr like the report, find turning points of unwrapped phi
dt = yr[1]-yr[0]; k = max(1, int(round(5/dt)))
u = np.degrees(np.unwrap(np.radians(phi)))
us = np.convolve(u, np.ones(k)/k, mode="valid"); ys = yr[k//2:k//2+len(us)]
d = np.diff(us); tp = np.where(np.sign(d[1:]) != np.sign(d[:-1]))[0] + 1
print("turning points (yr, phi wrapped):", [(round(ys[j]), round(((us[j]+180)%360)-180, 1)) for j in tp])
# compare with REBOUND nominal
D = np.load("c2_LO4.npz", allow_pickle=True); t = D["t"]; p0 = D["phi"][0]; a0 = D["a"][0]
pr = np.interp(yr, t, np.degrees(np.unwrap(np.radians(p0)))); ar = np.interp(yr, t, a0)
dphi = ((u - pr + 180) % 360) - 180
print("REBOUND vs Horizons: max |dphi| = %.3f deg, max |da| = %.2e au" % (np.abs(dphi - np.median(dphi)).max(), np.abs(a - ar).max()))
print("median offset dphi = %.3f deg" % np.median(dphi))
