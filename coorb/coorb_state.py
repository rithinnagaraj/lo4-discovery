#!/usr/bin/env python
"""Geometric co-orbital state classifier for clone files from coorb_clones2.py.

In each sliding window (length W, hop W/4) phi (deg, wrapped to [-180,180)) is labelled:
  circ : phi visits every 10-deg bin (no avoided arc)
  L4   : phi stays inside (0, 180)        L5 : phi stays inside (-180, 0)
  QS   : phi never enters |phi| > 170 (avoids 180) and crosses 0
  HS   : phi never enters |phi| < min_gap (avoids 0) and crosses +-180, reaching both sides past +-90
  CP   : any other non-circulating pattern (an avoided arc exists elsewhere)
The state at t=0 is the window centred on 0; its duration is the contiguous run of identical labels.
usage: coorb_state.py CLONES.npz W [--plot out.png]
"""
import sys, json, numpy as np


def zigzag(u, thr):
    """Number of reversals of u whose swing from the previous extreme exceeds thr (deg)."""
    n = 0; d = 0; hi = lo = u[0]
    for v in u[1:]:
        hi = max(hi, v); lo = min(lo, v)
        if d == 0:
            if hi - v > thr: d = -1; lo = v
            elif v - lo > thr: d = 1; hi = v
        elif d == 1 and hi - v > thr: n += 1; d = -1; lo = v
        elif d == -1 and v - lo > thr: n += 1; d = 1; hi = v
    return n


def label(x, thr_min=3.0):
    """Libration test on the UNWRAPPED angle u.
    Libration requires >= 2 significant reversals of u (swing > 30% of its range) and a bounded range (< 540 deg;
    overlapping horseshoes whose turning points wander can slightly exceed 360).  Without reversals the window is
    'circ' (range >= 360) or 'drift' (slow, incomplete); reversals with an unbounded range are 'CP' (jumping/sticking).
    Librating windows are typed by which of 0 / 180 deg the interval [lo, hi] contains:
    L4 (inside (0,180)), L5 (inside (-180,0)), QS (contains 0 only), HS (contains 180 only),
    HQS (contains both: compound / overlapping horseshoe, e.g. Cruithne)."""
    x = x[~np.isnan(x)]
    if len(x) < 10: return 'lost'
    u = np.degrees(np.unwrap(np.radians(x)))
    lo, hi = u.min(), u.max()
    nrev = zigzag(u, max(thr_min, 0.3 * min(hi - lo, 360)))
    if nrev < 2: return 'circ' if hi - lo >= 360 else 'drift'
    if hi - lo >= 540: return 'CP'
    def has(v):  # does [lo, hi] contain an angle congruent to v?
        k = np.ceil((lo - v) / 360.0); return v + 360 * k <= hi
    z, h = has(0.0), has(180.0)
    if not z and not h: return 'L4' if ((lo % 360) < 180) else 'L5'
    if z and not h: return 'QS'
    if h and not z: return 'HS'
    return 'HQS'


def analyse(fn, W):
    D = np.load(fn, allow_pickle=True)
    t, phi = D['t'], D['phi']
    step = t[1] - t[0]; w = int(W / step); hop = max(1, w // 4)
    centres = np.arange(w // 2, len(t) - w // 2, hop)
    tc = t[centres]; i0 = int(np.argmin(np.abs(tc)))
    labs = np.array([[label(p[c - w // 2:c + w // 2]) for c in centres] for p in phi])
    now = labs[:, i0]
    res = []
    for k in range(len(phi)):
        s = now[k]; a = i0; b = i0
        while a > 0 and labs[k, a - 1] == s: a -= 1
        while b < len(tc) - 1 and labs[k, b + 1] == s: b += 1
        res.append((s, float(tc[a]), float(tc[b])))
    vals, cnt = np.unique(now, return_counts=True)
    summ = dict(object=str(D['des']), planet=str(D['planet']), W=W, n=len(phi),
                fractions={str(v): int(c) for v, c in zip(vals, cnt)}, nominal=res[0],
                tspan=[float(t[0]), float(t[-1])])
    top = vals[np.argmax(cnt)]
    st = np.array([r[1] for r in res if r[0] == top]); en = np.array([r[2] for r in res if r[0] == top])
    summ.update(state=str(top), start_median=float(np.median(st)), start_q=[float(np.percentile(st, 10)), float(np.percentile(st, 90))],
                end_median=float(np.median(en)), end_q=[float(np.percentile(en, 10)), float(np.percentile(en, 90))])
    return summ, D


if __name__ == '__main__':
    fn, W = sys.argv[1], float(sys.argv[2])
    summ, D = analyse(fn, W)
    print(json.dumps(summ))
    if '--plot' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        out = sys.argv[sys.argv.index('--plot') + 1]
        fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
        for k in range(min(6, len(D['phi']))):
            ax[0].plot(D['t'], D['phi'][k], ',', alpha=0.7 if k else 1)
            ax[1].plot(D['t'], D['a'][k], lw=0.6)
        ax[0].set_ylabel('phi = lambda - lambda_p (deg)'); ax[0].set_ylim(-180, 180)
        ax[1].set_ylabel('a (au)'); ax[1].set_xlabel('t (yr from epoch)')
        ax[0].set_title(f"{D['des']} vs {D['planet']}: {summ['fractions']}")
        plt.tight_layout(); plt.savefig(out, dpi=90)
