"""Step 20. Pre-registered predictions (made 2 Dec 2026): recovery ephemeris with 3-sigma uncertainty, and the dated test list."""
from common import *
import csv
from orbit import bary, earth
from astropy.coordinates import Angle
import astropy.units as u
def sun_radec(jd_tt):
    s = bary('sun', jd_tt) - earth(jd_tt); d = np.linalg.norm(s)
    return np.degrees(np.arctan2(s[1], s[0])) % 360, np.degrees(np.arcsin(s[2] / d))
def alt(lat, lon, ra, dec, jd_ut):
    gmst = (280.46061837 + 360.98564736629 * (jd_ut - 2451545.0)) % 360
    H = np.radians(gmst + lon - ra); la, de = np.radians(lat), np.radians(dec)
    return np.degrees(np.arcsin(np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(H)))
def alt_at_morning_twilight(site, day_iso, ra, dec, rate_ra, rate_dec):
    """LO4 altitude when the Sun rises through -12 deg (nautical twilight) on the morning of the local date."""
    lat, lon = SITES[site]; t0 = Time(day_iso, scale='utc').jd - lon / 360.0   # ~local midnight
    ts = t0 + np.arange(0, 0.5, 1 / 1440)
    sa = np.array([alt(lat, lon, *sun_radec(Time(t, format='jd', scale='utc').tt.jd), t) for t in ts[::10]])
    k = np.where((sa[:-1] < -12) & (sa[1:] >= -12))[0]
    if not len(k): return np.nan, ''
    t = ts[::10][k[0]]; dt = t - Time(day_iso, scale='utc').jd
    return alt(lat, lon, ra + rate_ra * dt, dec + rate_dec * dt, t), Time(t, format='jd').isot[11:16]
def table(start, stop, step, fn):
    days = [Time(start) + i * step * u.day for i in range(int((Time(stop) - Time(start)).jd // step) + 1)]
    iso = [d.isot[:16] for d in days]; nxt = [(d + 1 * u.day).isot[:16] for d in days]
    P = propagate(clones(400), iso); Q = propagate(clones(0), nxt)
    rows = []
    for a, b in zip(iso, nxt):
        p = P[a]; ra, dec = p['ra'][0], p['dec'][0]
        dra = ((Q[b]['ra'][0] - ra + 180) % 360 - 180); ddec = Q[b]['dec'][0] - dec
        rate = np.hypot(dra * np.cos(np.radians(dec)), ddec) * ARCSEC / 1440; pa = np.degrees(np.arctan2(dra * np.cos(np.radians(dec)), ddec)) % 360
        smaa, smia, epa = ellipse(offsets(p['ra'], p['dec'])[1:])
        V = hg_mag(p['r_helio'][0], p['delta'][0], p['phase'][0])
        a1, t1 = alt_at_morning_twilight('CTIO', a[:10], ra, dec, dra, ddec); a2, t2 = alt_at_morning_twilight('Maunakea', a[:10], ra, dec, dra, ddec)
        rows.append(dict(date_utc=a.replace('T', ' '), ra_deg=f'{ra:.5f}', dec_deg=f'{dec:+.5f}',
                         ra_hms=Angle(ra, u.deg).to_string(u.hour, sep=':', precision=1, pad=True), dec_dms=Angle(dec, u.deg).to_string(sep=':', precision=0, alwayssign=True, pad=True),
                         V=f'{V:.1f}', elong_deg=f'{p["elong"][0]:.1f}', sky='morning' if p['dlam'][0] < 0 else 'evening', phase_deg=f'{p["phase"][0]:.0f}',
                         r_au=f'{p["r_helio"][0]:.3f}', delta_au=f'{p["delta"][0]:.3f}', rate_arcsec_min=f'{rate:.2f}', motion_pa_deg_EofN=f'{pa:.0f}',
                         unc3_major_arcsec=f'{smaa:.1f}', unc3_minor_arcsec=f'{smia:.2f}', unc_pa_deg_EofN=f'{epa:.0f}',
                         alt_deg_CTIO_sun_m12=f'{a1:.0f}', alt_deg_Maunakea_sun_m12=f'{a2:.0f}'))
    with open(OUT / fn, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows
R1 = table('2026-12-05T00:00', '2027-05-31T00:00', 5, 'lo4_recovery_ephemeris_2026-12_2027-05.csv')
R2 = table('2028-02-01T00:00', '2028-07-01T00:00', 10, 'lo4_next_window_ephemeris_2028.csv')
for r in R1[::3]: print(r['date_utc'][:10], r['ra_hms'], r['dec_dms'], 'V', r['V'], 'elong', r['elong_deg'], r['sky'], '3sig', r['unc3_major_arcsec'], 'alt CTIO', r['alt_deg_CTIO_sun_m12'], 'MK', r['alt_deg_Maunakea_sun_m12'])
print('2028:', ', '.join(f"{r['date_utc'][:10]} elong {r['elong_deg']} V {r['V']} 3sig {r['unc3_major_arcsec']}" for r in R2[::3]))
PRE = [
 ('P1', 'Recovery lands inside the error ellipse', 'Positions measured Dec 2026 - Apr 2027 fall within the 3-sigma ellipses of lo4_recovery_ephemeris (3-5 arcsec), i.e. the 112-day orbit is right', 'Any recovery astrometry (MPC)', 'Fails if LO4 is not found within 3-sigma despite adequate depth (V limit > 21.5) at elongation > 40 deg'),
 ('P2', 'The 2015 candidate is LO4 (test T5d)', 'An orbit refitted with recovery data places LO4 on 2015-09-03 23:48:12.7 UTC (from Cerro Tololo, W84) within 25 arcsec of RA 205.27402, Dec -9.69241', 'Refit with recovery astrometry; compare', 'Fails if the refitted position is more than 3-sigma (of the refit) from the candidate'),
 ('P3', 'LO4 is slightly fainter than JPL predicts', 'Recovery photometry gives H about 0.2-0.4 mag fainter than 18.98 (2015 candidate at i 20.65 vs predicted 20.3-20.5; ZTF stacks require at least ~0.2 mag)', 'Calibrated recovery photometry', 'Fails if H is within 0.1 mag of 18.98 or brighter'),
 ('P4', 'Co-orbital state survives the longer arc', 'With a >1-yr arc, 100% of covariance clones stay in the compound horseshoe-quasi-satellite state over +-3 kyr; reversals at phi = +17 to +25 deg; a librates within 0.7210-0.7257 au', 'Re-run the clone integration on the new JPL orbit', 'Fails if any clone circulates or reversal points move outside +15 to +27 deg'),
 ('P5', 'Venus encounters', 'Close approaches to Venus of 0.04-0.09 au in 2036-2043, never inside Venus Hill sphere', 'Ephemeris from the improved orbit', 'Fails if an approach < 0.034 au or outside that window'),
 ('P6', 'More objects like it', 'Deep twilight surveys (DECam, Rubin twilight observations) will find further Atira Venus co-orbitals with e 0.15-0.30 and H 19-22', 'Survey discoveries, years', 'Weakens if none are found after Rubin covers low elongations for several years')]
with open(OUT / 'lo4_preregistered_predictions.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'made_utc', 'prediction', 'statement', 'how_tested', 'fails_if'])
    for p in PRE: w.writerow([p[0], '2026-12-02', *p[1:]])
print('wrote outputs/lo4_recovery_ephemeris_2026-12_2027-05.csv, lo4_next_window_ephemeris_2028.csv, lo4_preregistered_predictions.csv')
