#!/usr/bin/env python
"""Classify covariance-clone integrations of a candidate co-orbital.

For each clone, in sliding windows of W years (step W/4), phi = lambda - lambda_p is classified as
  L4 / L5 : phi stays in (0,180) / (-180,0)          (tadpole)
  QS      : phi straddles 0 but never reaches +-180    (quasi-satellite)
  HS      : phi straddles 180 but never crosses 0      (horseshoe)
  circ    : unwrapped phi spans > 360 deg              (not co-orbital)
  drift   : bounded but < 2 turning points             (no demonstrated libration)
The 'current' state is the window centred on t = 0. The contiguous duration of the current state is the
span of consecutive windows (around t = 0) with the same label.
usage: coorb_analyze.py RUN.npz [W=15000] [--plot out.png]
"""
import sys, json, numpy as np


def turning_points(x):
    d = np.sign(np.diff(x)); d = d[d != 0]
    return int(np.sum(d[1:] != d[:-1]))


def label(phi):
    phi = phi[~np.isnan(phi)]
    if len(phi) < 10: return 'lost'
    u = np.degrees(np.unwrap(np.radians(phi)))
    if np.ptp(u) > 360: return 'circ'
    # smooth short-period wiggles (orbital-period terms) before counting turning points
    k = max(3, len(u) // 60)
    s = np.convolve(u, np.ones(k) / k, mode='valid')
    tp = turning_points(s)
    if tp < 2: return 'drift'
    if np.all(phi > 0) and np.all(phi < 180): return 'L4'
    if np.all(phi < 0) and np.all(phi > -180): return 'L5'
    p360 = phi % 360
    crosses0 = np.any(np.abs(np.diff(np.sign(phi))) > 0) and np.min(np.abs(phi)) < 90
    if crosses0 and np.max(np.abs(phi)) < 179: return 'QS'
    if np.all((p360 > 1) & (p360 < 359)) and p360.min() < 180 < p360.max(): return 'HS'
    return 'CP'


def analyze(fn, W=15000):
    D = np.load(fn, allow_pickle=True)
    t, phi = D['t'], D['phi']
    step = t[1] - t[0]
    nw = int(W / step); hop = nw // 4
    starts = np.arange(0, len(t) - nw + 1, hop)
    centres = t[starts + nw // 2]
    i0 = int(np.argmin(np.abs(centres)))
    rows = []
    for c in range(phi.shape[0]):
        labs = [label(phi[c, s:s + nw]) for s in starts]
        cur = labs[i0]
        lo = i0
        while lo - 1 >= 0 and labs[lo - 1] == cur: lo -= 1
        hi = i0
        while hi + 1 < len(labs) and labs[hi + 1] == cur: hi += 1
        # co-orbital (any of L4/L5/QS/HS/CP) contiguous span
        co = {'L4', 'L5', 'QS', 'HS', 'CP'}
        clo, chi = i0, i0
        if cur in co:
            while clo - 1 >= 0 and labs[clo - 1] in co: clo -= 1
            while chi + 1 < len(labs) and labs[chi + 1] in co: chi += 1
        rows.append(dict(clone=c, current=cur, since=float(centres[lo] - W / 2) if cur in co else None,
                         until=float(centres[hi] + W / 2) if cur in co else None,
                         co_since=float(centres[clo] - W / 2) if cur in co else None,
                         co_until=float(centres[chi] + W / 2) if cur in co else None, labels=labs))
    return D, centres, rows


def summarize(D, rows):
    from collections import Counter
    cur = Counter(r['current'] for r in rows)
    n = len(rows)
    nom = rows[0]
    meta = json.loads(str(D['meta']))
    out = dict(object=str(D['des']), planet=str(D['planet']), nclones=n, nominal=nom['current'],
               current_fractions={k: round(v / n, 3) for k, v in cur.most_common()},
               cond=meta.get('cond'), arc_days=meta.get('arc'), nobs=meta.get('nobs'),
               first=meta.get('first'), last=meta.get('last'))
    lab = nom['current']
    same = [r for r in rows if r['current'] == lab]
    if lab not in ('circ', 'drift', 'lost') and same:
        out['state_since_median_yr'] = float(np.median([r['since'] for r in same]))
        out['state_until_median_yr'] = float(np.median([r['until'] for r in same]))
        out['frac_state_whole_run'] = round(np.mean([(r['since'] <= D['t'][0] + 1) and (r['until'] >= D['t'][-1] - 1) for r in same]) * len(same) / n, 3)
    return out


if __name__ == '__main__':
    fn = sys.argv[1]
    W = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 15000
    D, centres, rows = analyze(fn, W)
    print(json.dumps(summarize(D, rows)))
    if '--plot' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        out = sys.argv[sys.argv.index('--plot') + 1]
        t, phi, a = D['t'], D['phi'], D['a']
        fig, ax = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
        for c in range(1, min(phi.shape[0], 40)):
            ax[0].plot(t / 1e3, phi[c], ',', color='#b0b0b0', alpha=.5)
        ax[0].plot(t / 1e3, phi[0], ',', color='#2a78d6')
        ax[0].set_ylabel('φ = λ − λ$_p$ (deg)'); ax[0].set_ylim(-180, 180); ax[0].set_yticks([-180, -60, 0, 60, 180])
        ax[1].plot(t / 1e3, a[0], color='#2a78d6', lw=.6); ax[1].set_ylabel('a (au)'); ax[1].set_xlabel('time from epoch (kyr)')
        ax[0].set_title(f"{D['des']} — {D['planet']} co-orbital clones (blue = nominal)")
        fig.tight_layout(); fig.savefig(out, dpi=150)
