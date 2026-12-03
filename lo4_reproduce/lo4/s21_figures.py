"""Step 21. Figures: the 2015 search line, the candidate vs its model and a planted fake, and observability 2026-2028."""
from frames import *
import csv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter as gf
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#888', 'axes.labelcolor': '#333', 'xtick.color': '#555', 'ytick.color': '#555'})
BLUE, ORANGE, INK, MUTED = '#2a6fd6', '#c2410c', '#222', '#666'
key = '2015-09-03T23:48:12'; F = load(key); w = F['w']; sig = F['sig']
C = np.load(OUT / 'clones2015.npz'); ra, dec = C[key.replace(':', '')]
# (1) wide view: the full 3-sigma line on the detector
px, py = w.all_world2pix(np.vstack([ra[1:], dec[1:]]).T, 0).T; nx, ny = w.all_world2pix([[ra[0], dec[0]]], 0)[0]
cx, cy = w.all_world2pix([CANDIDATE], 0)[0]; sx, sy = w.all_world2pix([[205.267482, -9.673830]], 0)[0]
xy = offsets(ra, dec)[1:]; ev, evec = np.linalg.eigh(np.cov(xy.T)); u = evec[:, 1]; s1 = np.sqrt(ev[1])
fig, ax = plt.subplots(figsize=(6.6, 5.0), dpi=200)
half = 540; x0, y0 = int(nx), int(ny)
img = gf(np.nan_to_num(F['D']), 1)[y0 - half:y0 + half, x0 - half:x0 + half]
ext = [-half * PIXSCALE, half * PIXSCALE, -half * PIXSCALE, half * PIXSCALE]
ax.imshow(img, origin='lower', cmap='gray_r', vmin=-1 * sig, vmax=4 * sig, extent=ext)
ax.scatter((px - x0) * PIXSCALE, (py - y0) * PIXSCALE, s=1.5, color=BLUE, alpha=0.5, lw=0, label='400 possible positions (JPL orbit uncertainty)')
for (x, y, lab, dx, dy) in ((cx, cy, 'candidate\ni = 20.65, trailed', 10, 16), (sx, sy, 'star (round, in DR10)', 8, -28)):
    X, Y = (x - x0) * PIXSCALE, (y - y0) * PIXSCALE
    ax.add_patch(plt.Circle((X, Y), 4, fill=False, color=ORANGE if 'cand' in lab else MUTED, lw=1.2))
    ax.annotate(lab, (X, Y), (X + dx, Y + dy), color=ORANGE if 'cand' in lab else MUTED, fontsize=8, arrowprops=dict(arrowstyle='-', color='#999', lw=0.6))
ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_xlabel('detector x offset (arcsec)'); ax.set_ylabel('detector y offset (arcsec)')
ax.set_title('3 Sep 2015, DECam i band, 60 s: where the orbit says LO4 must be', fontsize=9.5, color=INK, loc='left')
ax.legend(loc='lower left', fontsize=7.5, frameon=True, markerscale=4)
plt.tight_layout(); plt.savefig(OUT / 'fig_2015_search_line.png'); plt.close()
# (2) candidate, best-fit trailed model, residual, planted fake
T = np.load(OUT / 'trail_test.npz'); P = T['psf']; M = trail_psf(P, int(T['ang']), float(T['L'])) * float(T['flux'])
r = 19; ix, iy = int(round(cx)), int(round(cy)); S = F['Z'][iy - r:iy + r + 1, ix - r:ix + r + 1]
mod = nshift(np.pad(M, r - R), (cy - iy, cx - ix), order=1)
cat = detect(F['Z'], sig); rng = np.random.default_rng(11)
while True:
    x, y = rng.integers(60, 1300), rng.integers(60, 1300)
    if interior(F, x, y, 30) and np.min(np.hypot(cat['xcentroid'] - x, cat['ycentroid'] - y)) > 25: break
inj = F['Z'][y - r:y + r + 1, x - r:x + r + 1] + np.pad(M, r - R)
fig, axs = plt.subplots(1, 4, figsize=(12, 3.6), dpi=150); ext = [-r * PIXSCALE, r * PIXSCALE] * 2
for a, im, tt in zip(axs, [S, mod, S - mod, inj], ['3 Sep 2015, 60 s, i band\nthe candidate', 'best fit: LO4-length trail\nat LO4’s predicted direction', 'data minus fit', 'a fake LO4 planted\nat the same brightness']):
    a.imshow(gf(im, 1), origin='lower', cmap='gray_r', vmin=-1.2 * sig, vmax=3.5 * sig, extent=ext); a.set_title(tt, fontsize=9.5, color=INK); a.set_xticks([]); a.set_yticks([])
    for s_ in a.spines.values(): s_.set_color('#bbb')
ang = np.radians(int(T['ang']))
axs[0].annotate('', xy=(3.4 * np.cos(ang), 3.4 * np.sin(ang)), xytext=(1.6 * np.cos(ang), 1.6 * np.sin(ang)), arrowprops=dict(arrowstyle='->', color=ORANGE, lw=1.5))
axs[0].text(3.9 * np.cos(ang), 3.9 * np.sin(ang) + 0.4, 'predicted\nmotion', color=ORANGE, fontsize=8, ha='center', va='bottom')
axs[0].text(-r * PIXSCALE + 0.4, -r * PIXSCALE + 0.4, '10″ box', fontsize=7.5, color='#555', va='bottom')
fig.text(0.5, 0.01, 'Candidate at RA 205.27402°, Dec −9.69241°: 0.37″ off the orbit’s line, 1.1σ along it. Trail fit: 2.47″ at the predicted angle (LO4: 2.46″). Images lightly smoothed.', ha='center', fontsize=8.5, color='#333')
plt.tight_layout(rect=(0, 0.06, 1, 0.95)); plt.savefig(OUT / 'fig_precovery_candidate.png'); plt.close()
# (3) observability through 2028
days = [(Time('2026-11-25T00:00') + i * 5 * u_s * 86400).isot[:16] for i in range(int(800 / 5))]
Pc = propagate(clones(200, seed=3), days)
el = np.array([Pc[d]['elong'][0] for d in days]); V = np.array([hg_mag(Pc[d]['r_helio'][0], Pc[d]['delta'][0], Pc[d]['phase'][0]) for d in days])
U = np.array([ellipse(offsets(Pc[d]['ra'], Pc[d]['dec'])[1:])[0] for d in days]); morning = np.array([Pc[d]['dlam'][0] < 0 for d in days])
import matplotlib.dates as mdates
t = [Time(d).datetime for d in days]
fig, axs = plt.subplots(3, 1, figsize=(7.2, 5.6), dpi=200, sharex=True)
axs[0].plot(t, el, color=BLUE, lw=1.6); axs[0].axhline(40, color=ORANGE, lw=0.9, ls='--')
axs[0].text(t[-1], 41.5, 'twilight surveys reach ~40°', ha='right', fontsize=7.5, color=ORANGE)
for k in range(len(t) - 1):
    if el[k] > 40: axs[0].axvspan(t[k], t[k + 1], color=BLUE, alpha=0.07, lw=0)
axs[0].set_ylabel('solar elongation (°)')
axs[1].plot(t, V, color=BLUE, lw=1.6); axs[1].invert_yaxis(); axs[1].set_ylabel('V magnitude')
axs[2].plot(t, U, color=BLUE, lw=1.6); axs[2].set_yscale('log'); axs[2].set_ylabel('3σ position error (″)')
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
axs[2].yaxis.set_major_locator(FixedLocator([2, 5, 10, 20, 50])); axs[2].yaxis.set_major_formatter(FixedFormatter(['2', '5', '10', '20', '50'])); axs[2].yaxis.set_minor_locator(NullLocator())
for a in axs: a.grid(color='#e5e5e5', lw=0.6); a.spines[['top', 'right']].set_visible(False)
axs[2].xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
sk = 'morning' if morning[np.argmax(el[:60])] else 'evening'
axs[0].set_title(f'Shaded: elongation > 40°. Dec 2026 – mid-Apr 2027 is a {sk}-twilight window', fontsize=9, loc='left', color=INK)
plt.tight_layout(); plt.savefig(OUT / 'fig_observability.png'); plt.close()
print('wrote fig_2015_search_line.png, fig_precovery_candidate.png, fig_observability.png')
