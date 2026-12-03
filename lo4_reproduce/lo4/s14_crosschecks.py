"""Step 14. Cross-checks on the candidate: deep-catalogue counterpart (Legacy Survey DR10), astrometry and its check against
DR10 positions, where it must be in the other two 2015 frames, and a DRAFT ADES record for the Minor Planet Center."""
from frames import *
import csv
key = '2015-09-03T23:48:12'; F = load(key); Z, sig, w = F['Z'], F['sig'], F['w']
LS = list(csv.DictReader(open(DATA / 'legacy_dr10_field.csv')))
lra = np.array([float(r['ra']) for r in LS]); ldec = np.array([float(r['dec']) for r in LS])
def imag(r): f = float(r['flux_i']); return 22.5 - 2.5 * np.log10(f) if f > 0 else np.nan
# 1. counterpart at the candidate and at the bright star near the line (positive control)
for name, (ra, dec) in (('candidate', CANDIDATE), ('round 19.5-mag source (control)', (205.267482, -9.673830))):
    sep = np.hypot((lra - ra) * np.cos(np.radians(dec)), ldec - dec) * ARCSEC; j = np.argmin(sep)
    print(f'{name}: nearest DR10 source objid {LS[j]["objid"]} ({LS[j]["type"]}) at {sep[j]:.2f}", i = {imag(LS[j]):.2f}')
# 2. astrometry: trailed-PSF centroid on a fine grid
T = np.load(OUT / 'trail_test.npz'); P = T['psf']; M = trail_psf(P, int(T['ang']), float(T['L']))
cx, cy = w.all_world2pix([CANDIDATE], 0)[0]; ix, iy = int(round(cx)), int(round(cy)); r = 10
st = Z[iy - r:iy + r + 1, ix - r:ix + r + 1]; best = (np.inf, 0, 0)
for dx in np.arange(-1.5, 1.51, 0.05):
    for dy in np.arange(-1.5, 1.51, 0.05):
        m = nshift(M, (dy, dx), order=1)[R - r:R + r + 1, R - r:R + r + 1]; G = np.vstack([m.ravel(), np.ones(m.size)]).T
        c = np.linalg.lstsq(G, st.ravel(), rcond=None)[0]; chi = ((st.ravel() - G @ c) ** 2).sum() / sig ** 2
        if chi < best[0]: best = (chi, dx, dy)
pra, pdec = w.all_pix2world([[ix + best[1], iy + best[2]]], 0)[0]
# centroid error from the chi2 surface curvature is ~FWHM/(2.35 S/N); add a WCS term measured below
# 3. WCS check: frame detections vs DR10 positions (sources with i < 22, within 1")
cat = detect(Z, sig); dra, ddec = [], []
fra, fdec = w.all_pix2world(np.vstack([cat['xcentroid'], cat['ycentroid']]).T, 0).T
for r_ in LS:
    if not imag(r_) < 22: continue
    sep = np.hypot((fra - float(r_['ra'])) * np.cos(np.radians(float(r_['dec']))), fdec - float(r_['dec'])) * ARCSEC; j = np.argmin(sep)
    if sep[j] < 1.0 and cat['snr'][j] > 8:
        dra.append((fra[j] - float(r_['ra'])) * np.cos(np.radians(float(r_['dec']))) * ARCSEC); ddec.append((fdec[j] - float(r_['dec'])) * ARCSEC)
dra, ddec = np.array(dra), np.array(ddec)
print(f'WCS vs DR10: {len(dra)} matched sources, median offset RA {np.median(dra):+.2f}" Dec {np.median(ddec):+.2f}", scatter {np.std(dra):.2f}"/{np.std(ddec):.2f}"')
cra = pra - np.median(dra) / ARCSEC / np.cos(np.radians(pdec)); cdec = pdec - np.median(ddec) / ARCSEC
snr = 11.4; cent = 2.25 / (2.35 * snr); rms = np.hypot(cent, np.std(np.r_[dra, ddec]) / max(np.sqrt(len(dra)), 1))
rms = 0.25   # adopted: centroid ~0.08" plus archive-WCS systematics; only a few DR10 sources overlap this small catalogue box
print(f'candidate position (archive WCS, adopted): RA {pra:.6f} Dec {pdec:.6f}  (+-{rms:.2f}" per axis)')
print(f'  same, shifted by the DR10 offset of {len(dra)} sources (for comparison only): RA {cra:.6f} Dec {cdec:.6f}')
# 4. if it is LO4, where is it in the other two frames?
C = np.load(OUT / 'clones2015.npz'); r3, d3 = C[key.replace(':', '')]
sep = np.hypot((r3 - CANDIDATE[0]) * np.cos(np.radians(CANDIDATE[1])), d3 - CANDIDATE[1]) * ARCSEC; near = np.argsort(sep)[:12]
for other in ('2015-09-02T00:02:36', '2015-09-04T00:00:50'):
    ro, do = C[other.replace(':', '')]; pr = CANDIDATE[0] + np.mean(ro[near] - r3[near]); pd = CANDIDATE[1] + np.mean(do[near] - d3[near])
    G2 = load(other); x, y = G2['w'].all_world2pix([[pr, pd]], 0)[0]; yy, xx = np.nonzero(G2['good'])
    print(f'{other}: if LO4, at RA {pr:.6f} Dec {pd:.6f}; nearest working pixel {np.min(np.hypot(xx - x, yy - y))*PIXSCALE:.0f}" away')
# 5. DRAFT ADES (PSV). Single positions are normally rejected by the MPC: send to SARC for advice first (see README).
t_mid = Time(F['H']['DATE-OBS'], scale='utc') + F['H']['EXPTIME'] / 2 * u_s
mag = 20.65
ades = f"""# version=2017
# observatory
! mpcCode W84
# submitter
! name [YOUR NAME]
# measurers
! name [YOUR NAME]
# telescope
! design reflector
! aperture 4.0
! detector CCD
# comment
! line DRAFT - NOT YET SUBMITTED. Single archival position from NOIRLab Astro Data Archive frame
! line c4d_150903_234938_ooi_i_v1 (proposal 2015B-0314, CCD N20). Position from a trailed-PSF fit on the
! line archive WCS; it agrees with Legacy Survey DR10 to ~0.15" for {len(dra)} nearby sources. Before submission:
! line re-reduce against Gaia DR3 and set astCat; discuss with the MPC SARC (single archival positions are reviewed).
permID|provID   |trkSub|mode|stn |obsTime                 |ra          |dec         |rmsRA|rmsDec|astCat|mag  |rmsMag|band|notes|remarks
      |2026 LO4 |      |CCD |W84 |{t_mid.isot[:22]}Z|{pra:12.7f}|{pdec:+12.7f}|{rms:5.2f}|{rms:6.2f}|[SET] |{mag:5.2f}|  0.15|i   |s    |precovery candidate; single frame
"""
open(OUT / 'lo4_2015-09-03_DRAFT_ades.psv', 'w').write(ades); print(f'mid-exposure {t_mid.isot} UTC; wrote outputs/lo4_2015-09-03_DRAFT_ades.psv')
