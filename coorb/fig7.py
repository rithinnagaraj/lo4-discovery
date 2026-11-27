import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
BLUE, ORANGE, GRAY, INK, INK2, RULE = '#2a78d6', '#eb6834', '#9a9893', '#0b0b0b', '#52514e', '#d9d7d0'
plt.rcParams.update({'font.size': 8.5, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': RULE, 'grid.linewidth': 0.5, 'legend.frameon': False})
S = json.load(open('lt_summary_1500.json'))
fig, ax = plt.subplots(2, 1, figsize=(7.2, 3.9), sharex=True)
for fn in ('lt_LO4_bck1M.npz', 'lt_LO4_fwd1M.npz'):
    r = S[fn]; t = np.array(r['t']) / 1e3; c = np.array(r['co_frac'])
    o = np.argsort(t); t, c = t[o], c[o]
    k = 13; cs = np.convolve(c, np.ones(k) / k, 'same')
    ax[0].fill_between(t, 0, c, color=BLUE, alpha=0.18, lw=0, step='mid')
    ax[0].plot(t, cs, color=BLUE, lw=1.2)
    D = np.load(fn, allow_pickle=True); tt = np.abs(D['t']); Q = D['a'] * (1 + D['e'])
    b = 200; nb = Q.shape[1] // b
    Qb = Q[:, :nb * b].reshape(Q.shape[0], nb, b).max(2)
    tb = np.sign(D['t'][0]) * tt[:nb * b].reshape(nb, b).mean(1) / 1e3
    ax[1].fill_between(tb, np.nanmin(Qb, 0), np.nanmax(Qb, 0), color=BLUE, alpha=0.18, lw=0)
    ax[1].plot(tb, np.nanmedian(Qb, 0), color=BLUE, lw=1.0)
ax[0].set_ylim(0, 1.02); ax[0].set_ylabel('fraction of clones\nco-orbital with Venus')
ax[0].axvline(0, color=INK2, lw=0.6)
ax[0].set_title('±1 Myr, 32+32 clones, 8 planets + GR: current co-orbital phase began ≲25 kyr ago; episodes recur (duty cycle 58% future, 32% past)', fontsize=8, loc='left')
ax[1].axhline(0.983, color=ORANGE, lw=1); ax[1].text(-990, 0.995, 'Earth perihelion (0.983 au): above = Earth-crossing', color=INK2, fontsize=7)
ax[1].set_ylabel('aphelion Q (au)\n(1-kyr max; median, range)'); ax[1].set_xlabel('time from 2026 (kyr)')
ax[1].set_xlim(-1000, 1000); ax[1].set_ylim(0.75, 1.3)
plt.tight_layout(); plt.savefig('figs/fig7_longterm.png', dpi=200); print('ok')
