"""Step 12. Plant fake trailed LO4s at clone positions and count how many the detector recovers (S/N > 5 within 2")."""
from frames import *
C = np.load(OUT / 'clones2015.npz'); rng = np.random.default_rng(7)
SEEING = {'2015-09-02T00:02:36': 1.67, '2015-09-03T23:48:12': 1.94}   # FWHM (arcsec) measured from stars in each cutout
def stamp(flux, fwhm_pix, L_pix, ang, size=41):
    s = fwhm_pix / 2.355; yy, xx = np.mgrid[:size, :size] - size // 2; img = np.zeros((size, size))
    for t in np.linspace(-0.5, 0.5, 25):
        img += np.exp(-((xx - t * L_pix * np.cos(np.radians(ang))) ** 2 + (yy - t * L_pix * np.sin(np.radians(ang))) ** 2) / (2 * s * s))
    return flux * img / img.sum()
for iso, fwhm in SEEING.items():
    F = load(iso); d0 = F['D']; ra, dec = C[iso.replace(':', '')]
    rate, pa = motion(iso); ang = motion_pixel_angle(F, pa, ra[0], dec[0]); L = F['H']['EXPTIME'] / 60 * rate / PIXSCALE
    px, py = F['w'].all_world2pix(np.vstack([ra[1:], dec[1:]]).T, 0).T
    print(f'{iso}: {F["H"]["EXPTIME"]:.0f} s, seeing {fwhm}", motion {rate:.2f}"/min at PA {pa:.1f} deg, trail {L*PIXSCALE:.2f}" (pixel angle {ang:.0f})')
    for imag in (20.0, 20.5, 21.0, 21.5):
        flux = 10 ** (-0.4 * (imag - F['H']['MAGZERO'])); rec = cov = 0; N = 150
        for k in rng.choice(len(px), N, replace=False):
            x, y = px[k], py[k]
            if not interior(F, x, y, 25): continue
            cov += 1; x0, y0 = int(x) - 60, int(y) - 60
            cut = np.nan_to_num(d0[y0:y0 + 121, x0:x0 + 121]).copy(); cx, cy = x - x0, y - y0; ix, iy = int(round(cx)), int(round(cy))
            cut[iy - 20:iy + 21, ix - 20:ix + 21] += stamp(flux, fwhm / PIXSCALE, L, ang)
            c = detect(cut, F['sig'], ('xcentroid', 'ycentroid', 'segment_flux', 'area'))
            if c is not None and ((np.hypot(c['xcentroid'] - cx, c['ycentroid'] - cy) * PIXSCALE < 2.0) & (c['snr'] > 5)).any(): rec += 1
        print(f'   i = {imag}: clone positions on working pixels {cov}/{N}; recovered {rec}/{cov} = {rec/max(cov,1):.2f}; overall {rec/N:.2f}')
