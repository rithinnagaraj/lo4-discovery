#!/usr/bin/env python
"""Figures for the 2026 LO4 executive summary (static PNG, matplotlib). Run on the VM in ~/coorb."""
import json, os, re, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

BLUE, ORANGE, GRAY, INK, INK2, RULE = '#2a78d6', '#eb6834', '#9a9893', '#0b0b0b', '#52514e', '#d9d7d0'
plt.rcParams.update({'font.size': 8.5, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': RULE, 'grid.linewidth': 0.5, 'legend.frameon': False})
os.makedirs('figs', exist_ok=True)

# --- Fig 1: resonant angle and semimajor axis of 100 clones -------------------------------------------
D = np.load('c2_LO4.npz', allow_pickle=True); t = D['t'] / 1000
fig, ax = plt.subplots(2, 1, figsize=(7.2, 3.9), sharex=True)
for k in range(100):
    ax[0].plot(t, D['phi'][k], ',', color=BLUE, alpha=0.25, rasterized=True)
    ax[1].plot(t, D['a'][k], color=BLUE, lw=0.3, alpha=0.25, rasterized=True)
ax[0].plot(t, D['phi'][0], ',', color=INK, rasterized=True)
ax[0].axhline(0, color=ORANGE, lw=1); ax[0].text(3.05, 0, ' Venus', color=INK2, va='center', fontsize=7.5)
ax[0].set_ylim(-180, 180); ax[0].set_yticks([-180, -90, 0, 90, 180])
ax[0].set_ylabel('φ = λ − λ$_{Venus}$ (deg)')
ax[1].axhline(0.72333, color=ORANGE, lw=1); ax[1].set_ylabel('a (au)'); ax[1].set_xlabel('time from 2026 (kyr)')
ax[0].set_title('2026 LO4: 100 covariance clones, all in the same compound horseshoe–quasi-satellite state', fontsize=8.5, loc='left', color=INK)
plt.tight_layout(); plt.savefig('figs/fig1_phi_clones.png', dpi=200); plt.close()

# --- Fig 2: rotating frame + distances --------------------------------------------------------------
R = np.load('lo4_rot.npz')
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw=dict(width_ratios=[1, 1.35]))
m0 = len(D['t']) // 2; seg = slice(m0, m0 + 700)
ax[0].plot(D['phi'][0][seg], D['a'][0][seg], '.', color=BLUE, ms=1.2)
ax[0].axvline(0, color=ORANGE, lw=1); ax[0].text(3, 0.7258, 'Venus', color=INK2, fontsize=7.5)
ax[0].set_xlim(-180, 180); ax[0].set_xticks([-180, -90, 0, 90, 180])
ax[0].set_xlabel('φ (deg)'); ax[0].set_ylabel('a (au)')
ax[0].set_title('phase portrait (700 yr): reversals at φ ≈ +19°, +25°', fontsize=8, loc='left')
w = int(8.0 / 0.01); nb = len(R['t']) // w
tb = R['t'][:nb * w].reshape(nb, w).mean(1)
ax[1].plot(tb, R['dV'][:nb * w].reshape(nb, w).min(1), color=BLUE, lw=1.0, label='distance to Venus (8-yr minimum)')
ax[1].plot(tb, R['dE'][:nb * w].reshape(nb, w).min(1), color=GRAY, lw=1.0, label='distance to Earth (8-yr minimum)')
ax[1].axhline(0.0067, color=ORANGE, lw=0.8, ls='--'); ax[1].text(5, 0.0078, 'Venus Hill radius', color=INK2, fontsize=7, ha='left')
ax[1].set_yscale('log'); ax[1].set_ylim(0.004, 3); ax[1].set_xlabel('time from 2026 (yr)'); ax[1].set_ylabel('au')
ax[1].legend(loc='lower right', fontsize=7, bbox_to_anchor=(1, 0.08))
ax[1].set_title(f"closest: Venus {R['dV'].min():.3f} au, Earth {R['dE'].min():.3f} au", fontsize=8, loc='left')
plt.tight_layout(); plt.savefig('figs/fig2_phase.png', dpi=200); plt.close()

# --- Fig 3: e vs H for known Venus co-orbitals -------------------------------------------------------
rows = [l.split() for l in open('vco.out') if 'e=' in l]
pts = []
for r in rows:
    s = ' '.join(r); name = s.split(' e=')[0].strip()
    e = float(re.search(r'e=([\d.]+)', s).group(1)); H = float(re.search(r'H=([\d.]+)', s).group(1))
    pts.append((name, e, H))
fig, ax = plt.subplots(figsize=(7.2, 3.0))
for n, e, H in pts:
    if n == '2026 LO4': continue
    ax.plot(e, H, 'o', color=GRAY, ms=5.5, mec='white', mew=0.6)
for n, e, H in pts:
    if n in ('2020 SB', '2001 CK32', '2020 CL1'):
        ax.annotate(n, (e, H), (6, -3), textcoords='offset points', fontsize=7, color=INK2)
lo = [p for p in pts if p[0] == '2026 LO4'][0]
ax.plot(lo[1], lo[2], 'o', color=BLUE, ms=9, mec='white', mew=0.8)
ax.annotate('2026 LO4', (lo[1], lo[2]), (8, -4), textcoords='offset points', fontsize=8, color=INK, weight='bold')
ax.axvspan(0, 0.359, color=BLUE, alpha=0.06, lw=0)
ax.axvline(0.359, color=ORANGE, lw=1)
ax.text(0.352, 26.8, 'aphelion inside Earth’s perihelion (Atira) ←', ha='right', fontsize=7.2, color=INK2)
ax.invert_yaxis(); ax.set_xlim(0.15, 0.72); ax.set_xlabel('eccentricity e'); ax.set_ylabel('absolute magnitude H (brighter ↑)')
ax.set_title('2026 LO4 vs the 20 previously known Venus co-orbitals (JPL orbits, Nov 2026)', fontsize=8.5, loc='left')
plt.tight_layout(); plt.savefig('figs/fig3_e_H.png', dpi=200); plt.close()

# --- Fig 4: clone divergence ------------------------------------------------------------------------
import coorb_spread as cs
fig, ax = plt.subplots(figsize=(7.2, 3.0))
for fn, lab in (('c2_2001CK32.npz', '2001 CK32'), ('c2_2002VE68.npz', 'Zoozve'), ('c2_2020SB.npz', '2020 SB'), ('c2_2020CL1.npz', '2020 CL1')):
    r, tt, med = cs.spread(fn); ax.semilogy(tt / 1000, np.maximum(med, 1e-4), color=GRAY, lw=0.6)
    j = np.argmax(med > 20) if (med > 20).any() else len(med) - 1
r, tt, med = cs.spread('c2_LO4.npz'); ax.semilogy(tt / 1000, np.maximum(med, 1e-4), color=BLUE, lw=1.1, label='2026 LO4 (100 clones)')
ax.plot([], [], color=GRAY, lw=0.8, label='known Venus co-orbitals: 2001 CK32, Zoozve, 2020 SB, 2020 CL1 (30 clones each)')
ax.set_ylim(1e-4, 400); ax.set_xlabel('time from epoch (kyr)'); ax.set_ylabel('median |φ$_{clone}$ − φ$_{nominal}$| (deg)')
ax.legend(loc='lower left', fontsize=7)
ax.set_title('Clone divergence: LO4 stays phase-coherent; known Venus co-orbitals decorrelate in 1–2 kyr', fontsize=8.5, loc='left')
plt.tight_layout(); plt.savefig('figs/fig4_divergence.png', dpi=200); plt.close()

# --- Fig 5: observability ---------------------------------------------------------------------------
txt = open('lo4_eph.txt').read().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
from datetime import datetime
dates, mag, elo, unc = [], [], [], []
for l in txt:
    p = l.split()
    dt = datetime.strptime(p[0], '%Y-%b-%d'); m = p[8]
    try: mv = float(m)
    except ValueError: mv = np.nan
    dates.append(dt); mag.append(mv); elo.append(float(p[10])); unc.append(max(float(p[12]), float(p[13])))
fig, ax = plt.subplots(2, 1, figsize=(7.2, 3.2), sharex=True)
ax[0].plot(dates, elo, color=BLUE, lw=1.5); ax[0].axhline(40, color=ORANGE, lw=0.8, ls='--')
ax[0].text(dates[-1], 41.5, 'typical twilight-survey limit ~40°', ha='right', fontsize=7, color=INK2)
ax[0].set_ylabel('solar elong. (deg)')
ax[1].plot(dates, mag, color=BLUE, lw=1.5); ax[1].invert_yaxis(); ax[1].set_ylabel('V (mag)')
ax[0].set_title('Recovery window: Dec 2026 – Mar 2027 (elongation 40–47°, V ≈ 20.6–21.0, 3σ position error ≤ 5″)', fontsize=8.5, loc='left')
plt.tight_layout(); plt.savefig('figs/fig5_observability.png', dpi=200); plt.close()
print('figs done')
