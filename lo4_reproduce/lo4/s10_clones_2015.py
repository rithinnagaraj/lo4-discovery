"""Step 10. Sample 400 orbits from JPL's covariance and propagate them to the three 2015 DECam exposures
(topocentric, Cerro Tololo). Shows the uncertainty region is a straight line ~0.7" wide."""
from common import *
S = clones(400)
P = propagate(S, list(FRAMES), site='CTIO')
np.savez(OUT / 'clones2015.npz', S=S, **{k.replace(':', ''): np.vstack([v['ra'], v['dec']]) for k, v in P.items()})
for iso, v in P.items():
    xy = offsets(v['ra'], v['dec'])[1:]
    ev, evec = np.linalg.eigh(np.cov(xy.T)); u = evec[:, 1]
    along, across = xy @ u, xy @ np.array([-u[1], u[0]])
    print(f'{iso}  nominal RA {v["ra"][0]:.6f} Dec {v["dec"][0]:+.6f}  1-sigma along {np.sqrt(ev[1]):.1f}"  across {np.sqrt(ev[0]):.2f}"'
          f'  max |across| {np.abs(across).max():.2f}"  clone range along {along.min():.0f}..{along.max():.0f}"')
