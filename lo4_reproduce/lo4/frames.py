"""Image helpers: load a DECam cutout, detect sources, build an empirical PSF, fit trailed models."""
from common import *
from astropy.io import fits
from astropy.wcs import WCS
from astropy.convolution import Gaussian2DKernel, convolve
from photutils.segmentation import detect_sources, SourceCatalog
from scipy.ndimage import shift as nshift, convolve as nconv

def load(iso):
    h = fits.open(FRAMES[iso])[1]; d = h.data.astype(float); good = np.isfinite(d)
    med = np.median(d[good]); sig = 1.4826 * np.median(np.abs(d[good] - med))
    return dict(H=h.header, w=WCS(h.header), raw=d, good=good, sig=sig, Z=np.where(good, d - med, 0.0), D=np.where(good, d - med, np.nan))

def detect(img, sig, cols=('xcentroid', 'ycentroid', 'segment_flux', 'area', 'elongation', 'orientation', 'max_value')):
    sm = convolve(img, Gaussian2DKernel(2.0)); seg = detect_sources(sm, 0.75 * sig, npixels=8)
    if seg is None: return None
    t = SourceCatalog(img, seg, convolved_data=sm).to_table(list(cols))
    out = {c: np.array(t[c].value if hasattr(t[c], 'value') else t[c], dtype=float) for c in cols}
    out['snr'] = out['segment_flux'] / (sig * np.sqrt(out['area']))
    return out

def interior(F, x, y, r=20):
    ix, iy = int(round(x)), int(round(y)); Z = F['D']
    return r <= ix < Z.shape[1] - r and r <= iy < Z.shape[0] - r and np.isfinite(Z[iy - r:iy + r + 1, ix - r:ix + r + 1]).all()

R = 15
def empirical_psf(F, cat):
    """Median of isolated, bright, unsaturated, round stars, recentred to sub-pixel accuracy."""
    X, Y = cat['xcentroid'], cat['ycentroid']
    nn = np.array([np.sort(np.hypot(X - x, Y - y))[1] for x, y in zip(X, Y)])
    pick = [(x, y) for x, y, s, e, n, p in zip(X, Y, cat['snr'], cat['elongation'], nn, cat['max_value'])
            if 60 < s < 600 and e < 1.25 and n * PIXSCALE > 8 and p < 20000 and interior(F, x, y)]
    st = []
    for x, y in pick:
        ix, iy = int(round(x)), int(round(y)); c = F['Z'][iy - R - 2:iy + R + 3, ix - R - 2:ix + R + 3]
        c = nshift(c, (iy - y, ix - x), order=3)[2:-2, 2:-2]; st.append(c / c.sum())
    P = np.clip(np.median(st, 0), 0, None); return P / P.sum(), len(pick)

def trail_psf(P, ang_pix_deg, length_pix):
    if length_pix == 0: return P
    k = np.zeros((2 * R + 1, 2 * R + 1))
    for s in np.linspace(-.5, .5, 41):
        k += nshift(np.pad(np.array([[1.0]]), R), (s * length_pix * np.sin(np.radians(ang_pix_deg)), s * length_pix * np.cos(np.radians(ang_pix_deg))), order=1)
    M = nconv(P, k / k.sum(), mode='constant'); return M / M.sum()

def fit_chi2(stamp, M, sig, r=10):
    """Least-squares amplitude + background, best over a 9x9 sub-pixel shift grid. Returns (chi2, flux)."""
    best, fl = np.inf, 0
    for dx in np.linspace(-1, 1, 9):
        for dy in np.linspace(-1, 1, 9):
            m = nshift(M, (dy, dx), order=1)[R - r:R + r + 1, R - r:R + r + 1]
            G = np.vstack([m.ravel(), np.ones(m.size)]).T; c = np.linalg.lstsq(G, stamp.ravel(), rcond=None)[0]
            chi = ((stamp.ravel() - G @ c) ** 2).sum() / sig ** 2
            if chi < best: best, fl = chi, c[0]
    return best, fl

def motion_pixel_angle(F, pa_motion_deg, ra, dec):
    """Convert a sky position angle of motion (deg, E of N) to an angle in pixel coordinates."""
    w = F['w']; p0 = w.all_world2pix([[ra, dec]], 0)[0]
    e = w.all_world2pix([[ra + 1 / ARCSEC / np.cos(np.radians(dec)), dec]], 0)[0] - p0
    n = w.all_world2pix([[ra, dec + 1 / ARCSEC]], 0)[0] - p0
    v = np.sin(np.radians(pa_motion_deg)) * e + np.cos(np.radians(pa_motion_deg)) * n
    return np.degrees(np.arctan2(v[1], v[0])) % 180

def motion(iso, site='CTIO'):
    """Nominal sky motion at a UTC time: rate (arcsec/min) and position angle (deg E of N)."""
    t = Time(iso, scale='utc'); a, b = (t - 60 * u_s).isot, (t + 60 * u_s).isot
    P = propagate(clones(0), [a, b], site=site)
    d = offsets(P[b]['ra'], P[b]['dec'], P[a]['ra'][0], P[a]['dec'][0])[0]
    return np.hypot(*d) / 2.0, np.degrees(np.arctan2(d[0], d[1])) % 360
from astropy import units as _u
u_s = _u.s
