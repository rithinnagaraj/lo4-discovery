"""Clones around an MPC nominal orbit using the (wider) JPL covariance shape - conservative second solution."""
import sys, json, math, numpy as np, multiprocessing as mp
import coorb_clones as C
des, planet, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
mpc = json.loads(sys.argv[5])  # e,q,tp,node,peri,i,epoch
d = C.fetch(des); cov = d["orbit"]["covariance"]; labels = cov["labels"]
Cm = np.array(cov["data"], float)
mean = np.array([mpc[k] for k in labels])
rng = np.random.default_rng(7); X = rng.multivariate_normal(mean, Cm, size=n); X[0] = mean
epoch = mpc["epoch"]; els = []
for x in X:
    p = dict(zip(labels, x)); a = p["q"] / (1 - p["e"]); nm = math.sqrt(C.GM_SUN / a**3)
    M = (nm * (epoch - p["tp"]) / 365.25) % (2 * math.pi)
    els.append((a, p["e"], math.radians(p["i"]), math.radians(p["node"]), math.radians(p["peri"]), M))
fn = out + ".base.bin"; C.base(epoch, fn)
with mp.Pool(30, initializer=C.init, initargs=(fn, planet, 100000, 100000, 20, 0.5)) as pool:
    R = pool.map(C.run, els, chunksize=1)
phi = np.array([r[0] for r in R]); t = np.concatenate([-np.arange(5000, 0, -1) * 20, np.arange(1, 5001) * 20])
meta = dict(cond="MPC U=3", arc="1175", nobs=74, first="2023-06-17", last="2026-09-04")
np.savez_compressed(out, t=t, phi=phi, a=np.array([r[1] for r in R]), e=np.array([r[2] for r in R]), i=np.array([r[3] for r in R]),
                    els=np.array(els), meta=json.dumps(meta), des=des + " (MPC orbit)", planet=planet)
print("saved", out)
