"""Step 13. Is the candidate trailed like LO4? Fit the frame's own star shape (empirical PSF), unsmeared and smeared
along LO4's predicted motion, and calibrate the statistics on (a) real field sources of similar S/N and (b) fake LO4s."""
from frames import *
key = '2015-09-03T23:48:12'; F = load(key); Z, sig = F['Z'], F['sig']
cat = detect(Z, sig); P, nstars = empirical_psf(F, cat)
sx = np.sqrt((P * (np.mgrid[:2*R+1, :2*R+1][1] - R) ** 2).sum()); print(f'empirical PSF from {nstars} stars (rms width {sx*PIXSCALE:.2f}")')
rate, pa = motion(key); C = np.load(OUT / 'clones2015.npz'); ra, dec = C[key.replace(':', '')]
ANG = motion_pixel_angle(F, pa, ra[0], dec[0]); L = F['H']['EXPTIME'] / 60 * rate / PIXSCALE
ANG10 = int(round(ANG / 10) * 10); PERP = (ANG10 + 90) % 180
print(f'LO4 predicted: trail {L*PIXSCALE:.2f}" at sky PA {pa:.1f} deg = pixel angle {ANG:.0f} (grid {ANG10}); perpendicular {PERP}')
MOD = {a: trail_psf(P, a, L) for a in range(0, 180, 10)}; MOD['pt'] = P
cx, cy = F['w'].all_world2pix([CANDIDATE], 0)[0]
def stamp_at(img, x, y, r=10): ix, iy = int(round(x)), int(round(y)); return img[iy - r:iy + r + 1, ix - r:ix + r + 1]
def stats(img, x, y):
    s = stamp_at(img, x, y); cp, _ = fit_chi2(s, MOD['pt'], sig); ct, f = fit_chi2(s, MOD[ANG10], sig); cq, _ = fit_chi2(s, MOD[PERP], sig)
    return cp - ct, cq - ct, f
T1, T2, f = stats(Z, cx, cy)
print(f'candidate: chi2(point) - chi2(LO4 trail) = {T1:.1f};  chi2(perpendicular trail) - chi2(LO4 trail) = {T2:.1f};  trailed-model i = {F["H"]["MAGZERO"]-2.5*np.log10(f):.2f}')
# free fit of trail length and angle
grid = {}
for Ls in (0, 0.8, 1.6, 2.0, 2.47, 3.0, 3.6, 4.4):
    for a in range(ANG10 - 30, ANG10 + 35, 10):
        grid[(Ls, a)] = fit_chi2(stamp_at(Z, cx, cy), trail_psf(P, a % 180, Ls / PIXSCALE) if Ls else P, sig)[0]
b = min(grid, key=grid.get); c0 = grid[b]
print(f'free fit: best trail {b[0]:.2f}" at pixel angle {b[1]} (LO4: {L*PIXSCALE:.2f}" at {ANG:.0f})')
print('  delta-chi2 by length:', ', '.join(f'{Ls}": {min(v for (l, a), v in grid.items() if l == Ls) - c0:.1f}' for Ls in (0, 0.8, 1.6, 2.0, 2.47, 3.0, 3.6, 4.4)))
print('  delta-chi2 by angle (at 2.47"):', ', '.join(f'{a}: {grid[(2.47, a)] - c0:.1f}' for a in range(ANG10 - 30, ANG10 + 35, 10)))
# calibration: field sources (null) and injected fakes (alternative)
X, Y = cat['xcentroid'], cat['ycentroid']
null = np.array([stats(Z, x, y)[:2] for x, y, s in zip(X, Y, cat['snr']) if 7 < s < 18 and interior(F, x, y) and np.hypot(x - cx, y - cy) > 5])
rng = np.random.default_rng(1); alt = []; inj = MOD[ANG10] * f
while len(alt) < 150:
    x, y = rng.integers(40, 1330), rng.integers(40, 1330)
    if not interior(F, x, y, 30) or np.min(np.hypot(X - x, Y - y)) < 12: continue
    img = Z.copy(); img[y - R:y + R + 1, x - R:x + R + 1] += inj; alt.append(stats(img, x, y)[:2])
alt = np.array(alt)
print(f'field sources S/N 7-18: N={len(null)};  fake LO4s at the candidate brightness: N={len(alt)}')
for t1, t2 in ((5, 10), (10, 20), (15, 30)):
    pn = ((null[:, 0] >= t1) & (null[:, 1] >= t2)).sum(); pa_ = np.mean((alt[:, 0] >= t1) & (alt[:, 1] >= t2))
    print(f'  pass both thresholds {t1}/{t2}: fakes {100*pa_:.0f}%, field sources {pn}/{len(null)}  (candidate {T1:.1f}/{T2:.1f})')
np.savez(OUT / 'trail_test.npz', null=null, alt=alt, T=(T1, T2), flux=f, psf=P, ang=ANG10, L=L)
