#!/usr/bin/env python
"""Clone divergence: spread of the resonant angle across covariance clones as a function of time.

For each clone file (coorb_clones2.py output) compute, at every sample, the circular spread of phi across clones
(deg, 1 - |mean exp(i phi)| mapped to an angular std) and the median |phi_k - phi_0| relative to the nominal.
Fits an e-folding time to log(median deviation) where it grows between 0.1 and 30 deg (a Lyapunov-like time,
bounded by the initial covariance).  Also reports max aphelion Q = a(1+e) and min perihelion over all clones.
usage: coorb_spread.py OUT.json FILE1.npz [FILE2.npz ...]
"""
import sys, json, numpy as np


def spread(fn):
    D = np.load(fn, allow_pickle=True)
    t, phi, a, e = D['t'], D['phi'], D['a'], D['e']
    ok = ~np.isnan(phi).any(axis=0)
    dev = np.abs(((phi - phi[0] + 180) % 360) - 180)       # deviation from nominal, deg
    med = np.nanmedian(dev[1:], axis=0)
    res = dict(object=str(D['des']), n=int(phi.shape[0]), t=[float(t[0]), float(t[-1])])
    for sgn, name in ((1, 'fwd'), (-1, 'back')):
        sel = (np.sign(t) == sgn) & ok & (med > 0.1) & (med < 30)
        if sel.sum() > 20:
            p = np.polyfit(np.abs(t[sel]), np.log(med[sel]), 1)
            res[f'efold_{name}_yr'] = float(1 / p[0]) if p[0] > 0 else None
        else:
            res[f'efold_{name}_yr'] = None
        far = (np.sign(t) == sgn)
        res[f'median_dev_end_{name}_deg'] = float(np.nanmedian(dev[1:, far][:, -1] if sgn == 1 else dev[1:, far][:, 0]))
    Q = a * (1 + e); q = a * (1 - e)
    res.update(Q_max=float(np.nanmax(Q)), q_min=float(np.nanmin(q)),
               lost_clones=int(np.isnan(phi[:, -1]).sum() + np.isnan(phi[:, 0]).sum()))
    return res, t, med


if __name__ == '__main__':
    out = sys.argv[1]; R = []
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for fn in sys.argv[2:]:
        r, t, med = spread(fn); R.append(r); print(json.dumps(r))
        ax.semilogy(t, np.maximum(med, 1e-4), lw=0.8, label=r['object'])
    ax.set_xlabel('t (yr from epoch)'); ax.set_ylabel('median |phi_clone - phi_nominal| (deg)'); ax.legend()
    plt.tight_layout(); plt.savefig(out.replace('.json', '.png'), dpi=90)
    json.dump(R, open(out, 'w'), indent=1)
