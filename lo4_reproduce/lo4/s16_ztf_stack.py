"""Step 16. ZTF precovery: stack each night's frames along LO4's predicted motion and search the 3-sigma region.
Reads data/ztf_cutouts (IRSA cutouts fetched by s01/s02 network steps) and data/ztf_ranked.csv."""
from common import *
import glob, csv
from collections import defaultdict
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import shift as ndshift, convolve
from scipy.interpolate import CubicSpline
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
PALOMAR = SITES['Palomar']
EPH = str(DATA / 'lo4_ephemeris_2012-2026_6h.csv')
D0 = str(DATA)
def topocentric(jd_utc, site, eph='lo4_ephemeris_2012-2026_6h.csv'):
    """Accurate topocentric RA/Dec from the integrated ephemeris (parallax matters at ~20 arcsec)."""
    rows = list(csv.DictReader(open(eph)))
    jd = np.array([float(r['jd_utc']) for r in rows])
    ra = CubicSpline(jd, np.unwrap(np.radians([float(r['ra_deg']) for r in rows])))
    de = CubicSpline(jd, np.radians([float(r['dec_deg']) for r in rows]))
    gd = CubicSpline(jd, [float(r['geo_au']) for r in rows])
    lat, lon = np.radians(site[0]), np.radians(site[1])
    out = []
    for t in np.atleast_1d(jd_utc):
        a, d, g = ra(t), de(t), gd(t)
        v = g * np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
        th = np.radians((280.46061837 + 360.98564736629 * (t - 2451545.0)) % 360) + lon
        site_v = 6378.137 / 149597870.7 * np.array([np.cos(lat) * np.cos(th), np.cos(lat) * np.sin(th), np.sin(lat)])
        w = v - site_v
        out.append((np.degrees(np.arctan2(w[1], w[0])) % 360, np.degrees(np.arcsin(w[2] / np.linalg.norm(w)))))
    return out



rank = {r['pid']: r for r in csv.DictReader(open(D0 + '/ztf_ranked.csv'))}
# Horizons 3-sigma semi-major axis (arcsec), site I41
SMAA = {'2023-03-27': 25.77, '2024-12-14': 10.2, '2024-12-19': 9.61, '2024-12-21': 9.39, '2024-12-22': 9.27, '2024-12-23': 9.13,
        '2024-12-29': 8.10, '2024-12-31': 7.66, '2025-01-02': 7.19, '2025-01-03': 6.94, '2025-08-12': 5.0, '2025-08-14': 5.0}
frames = defaultdict(list)
for f in sorted(glob.glob(D0 + '/ztf_cutouts/*.fits')):
    pid = f.split('_')[-1].replace('.fits', '')
    h = fits.open(f)[0]
    jd = h.header['OBSJD'] + h.header['EXPTIME'] / 2 / 86400
    ra, dec = topocentric([jd], PALOMAR, EPH)[0]
    w = WCS(h.header); x, y = w.all_world2pix([[ra, dec]], 0)[0]
    d = h.data.astype(float); b = np.nanmedian(d)
    frames[f.split('/')[-1][:10]].append(dict(d=d - b, sig=1.4826 * np.nanmedian(np.abs(d - b)), zp=h.header['MAGZP'],
                                             x=x, y=y, w=w, ra=ra, dec=dec, seeing=h.header.get('SEEING', 2.0),
                                             V=float(rank[pid]['pred_V'])))
ZP0 = 26.0
res, stacks = [], {}
for night, fr in sorted(frames.items()):
    ny = min(F['d'].shape[0] for F in fr); nx = min(F['d'].shape[1] for F in fr)
    cx, cy = (nx - 1) / 2, (ny - 1) / 2
    T, Dd, W = [], [], []
    ra0, de0 = fr[0]['w'].all_pix2world([[cx, cy]], 0)[0]
    for F in fr:
        s = 10 ** (0.4 * (ZP0 - F['zp'])); dd = F['d'][:ny, :nx] * s
        T.append(ndshift(dd, (cy - F['y'], cx - F['x']), order=1, cval=np.nan))
        xs, ys = F['w'].all_world2pix([[ra0, de0]], 0)[0]
        Dd.append(ndshift(dd, (cy - ys, cx - xs), order=1, cval=np.nan))
        W.append(1 / (F['sig'] * s) ** 2)
    W = np.array(W)[:, None, None]
    def comb(A):
        A = np.array(A); m = np.isfinite(A)
        return np.where(m, A, 0).__mul__(W).sum(0) / np.where(m, W, 0).sum(0)
    Tk, Sd = comb(T), comb(Dd)
    stacks[night] = (Tk, Sd, fr)
    seeing = np.median([F['seeing'] for F in fr]); rap = max(1.5, 0.67 * seeing)
    k = np.zeros((9, 9)); yy, xx = np.mgrid[-4:5, -4:5]; k[(xx ** 2 + yy ** 2) <= rap ** 2] = 1
    good = np.isfinite(Tk)
    A = convolve(np.where(good, Tk, 0), k, mode='constant') * (k.sum() / np.maximum(convolve(good.astype(float), k, mode='constant'), 1e-9))
    edge = 8; inner = np.zeros_like(A, bool); inner[edge:-edge, edge:-edge] = True
    vals = A[inner]; med = np.median(vals); sig = 1.4826 * np.median(np.abs(vals - med))
    SN = (A - med) / sig
    # search region: circle of radius (3-sigma semi-major + 2") around the predicted position (~1.01"/px)
    R = (SMAA[night] + 2.0) / 1.012
    gy, gx = np.mgrid[:ny, :nx]
    reg = ((gx - cx) ** 2 + (gy - cy) ** 2 <= R ** 2) & inner
    smax = SN[reg].max(); iy, ix = np.unravel_index(np.argmax(np.where(reg, SN, -99)), SN.shape)
    # false-alarm calibration: same-size circles at random places away from the centre
    rng = np.random.default_rng(0); mx = []
    for _ in range(500):
        x0, y0 = rng.uniform(edge + R, nx - edge - R), rng.uniform(edge + R, ny - edge - R)
        if np.hypot(x0 - cx, y0 - cy) < R + 4: continue
        rr = ((gx - x0) ** 2 + (gy - y0) ** 2 <= R ** 2) & inner
        if rr.sum() > 0.8 * reg.sum(): mx.append(SN[rr].max())
    mx = np.array(mx); pfa = (mx >= smax).mean() if len(mx) else np.nan
    rp = min(F['V'] for F in fr) - 0.2
    exp_sn = 0.8 * 10 ** (-0.4 * (rp - ZP0)) / sig
    lim5 = ZP0 - 2.5 * np.log10(5 * sig / 0.8)
    res.append(dict(night=night, n=len(fr), r=rp, lim5=lim5, exp=exp_sn, smax=smax, off=np.hypot(ix - cx, iy - cy) * 1.012,
                    pfa=pfa, R=R * 1.012))
print('night       frames  LO4 r  stack lim  expected S/N  best S/N in region (offset)  chance of that by noise')
for r in res:
    print(f"{r['night']}  {r['n']}      {r['r']:.2f}  {r['lim5']:.2f}      {r['exp']:4.1f}         {r['smax']:4.1f} ({r['off']:4.1f}\" of {r['R']:.0f}\")              {r['pfa']:.2f}")
st = {k: (v[0], v[1]) for k, v in stacks.items()}

# Horizons 3-sigma ellipse at I41: (SMAA", SMIA", theta deg from the RA axis)
ELL = {'2023-03-27': (25.77, 0.45, -4.43), '2024-12-22': (9.27, 0.47, 72.9), '2024-12-23': (9.13, 0.46, 74.2),
       '2024-12-31': (7.66, 0.44, 86.8), '2025-01-02': (7.19, 0.43, -88.8)}
nights = list(ELL)
fig, axs = plt.subplots(2, len(nights), figsize=(3.2 * len(nights), 6.6))
for j, n in enumerate(nights):
    T, Sd = st[n]
    f0 = sorted(glob.glob(f'{D0}/ztf_cutouts/{n}_*.fits'))[0]
    w = WCS(fits.open(f0)[0].header)
    ny, nx = T.shape; cx, cy = (nx - 1) / 2, (ny - 1) / 2
    ra0, de0 = w.all_pix2world([[cx, cy]], 0)[0]
    # pixel direction of East and North (1 arcsec steps)
    pe = w.all_world2pix([[ra0 + 1 / 3600 / np.cos(np.radians(de0)), de0]], 0)[0] - [cx, cy]
    pn = w.all_world2pix([[ra0, de0 + 1 / 3600]], 0)[0] - [cx, cy]
    a, b, th = ELL[n]
    half = 28
    for i, (img, title) in enumerate([(T, 'tracks LO4'), (Sd, 'tracks stars')]):
        cut = img[int(cy) - half:int(cy) + half + 1, int(cx) - half:int(cx) + half + 1]
        lo, hi = np.nanpercentile(cut, [5, 99.5])
        ax = axs[i, j]; ax.imshow(cut, origin='lower', cmap='gray_r', vmin=lo, vmax=hi)
        for sgn in (1, -1):
            t = np.radians(sgn * th); ang = np.linspace(0, 2 * np.pi, 200)
            e = a * np.cos(ang) * np.cos(t) - b * np.sin(ang) * np.sin(t)
            nn = a * np.cos(ang) * np.sin(t) + b * np.sin(ang) * np.cos(t)
            px = half + e * pe[0] + nn * pn[0]; py = half + e * pe[1] + nn * pn[1]
            ax.plot(px, py, color='tab:red' if sgn == 1 else 'tab:orange', lw=0.8)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f'{n}\n{title}' if i == 0 else title, fontsize=9)
plt.tight_layout(); plt.savefig(OUT / 'ztf_stacks.png', dpi=130)
print('saved')
