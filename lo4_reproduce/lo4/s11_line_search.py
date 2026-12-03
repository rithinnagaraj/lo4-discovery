"""Step 11. Every source within 3" of the clone line on 2015-09-03, and how many unrelated sources to expect there."""
from frames import *
C = np.load(OUT / 'clones2015.npz'); key = '2015-09-03T23:48:12'
ra, dec = C[key.replace(':', '')]
F = load(key); cat = detect(F['Z'], F['sig'])
mag = F['H']['MAGZERO'] - 2.5 * np.log10(np.clip(cat['segment_flux'], 1e-3, None))
sra, sdec = F['w'].all_pix2world(np.vstack([cat['xcentroid'], cat['ycentroid']]).T, 0).T
xy = offsets(ra, dec)[1:]; ev, evec = np.linalg.eigh(np.cov(xy.T)); u = evec[:, 1]; v = np.array([-u[1], u[0]])
al = xy @ u; lo, hi = al.min(), al.max(); s1 = np.sqrt(ev[1])
sxy = offsets(sra, sdec, ra[0], dec[0]); s_al, s_ac = sxy @ u, sxy @ v
print(f'frame {key}: sky noise (1 sigma) {F["sig"]:.1f} ADU, MAGZERO {F["H"]["MAGZERO"]}')
sel = (np.abs(s_ac) < 3) & (s_al > lo - 10) & (s_al < hi + 10) & (cat['snr'] > 5)
rows = []
for i in np.where(sel)[0]:
    print(f'  along {s_al[i]:+6.1f}" ({s_al[i]/s1:+.2f} sigma)  across {s_ac[i]:+5.2f}"  i={mag[i]:.2f}  S/N {cat["snr"][i]:5.1f}'
          f'  elongation {cat["elongation"][i]:.2f}  orientation {cat["orientation"][i]:4.0f}  RA {sra[i]:.6f} Dec {sdec[i]:.6f}')
    rows.append((s_al[i], s_ac[i], mag[i], cat['snr'][i], cat['elongation'][i], cat['orientation'][i], sra[i], sdec[i]))
np.save(OUT / 'line_sources.npy', np.array(rows))
area = F['good'].sum() * PIXSCALE ** 2; dens = ((cat['snr'] > 5) & (mag > 19) & (mag < 21.7)).sum() / area
for wid in (0.4, 1.0, 2.0):
    print(f'expected unrelated sources (i 19-21.7) within +-{wid}" of the line over its full extent: {dens*2*wid*(hi-lo):.2f}')
