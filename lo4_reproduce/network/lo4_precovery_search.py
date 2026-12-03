"""Precovery search for 2026 LO4 in public DECam (NOIRLab) and ZTF (IRSA) archives.

Run on a machine with internet access:
    pip install astroquery astropy scipy numpy
    python lo4_precovery_search.py            # DECam + ZTF
    python lo4_precovery_search.py --decam    # DECam only
    python lo4_precovery_search.py --ztf      # ZTF only
    python lo4_precovery_search.py --decam --from 2018-01-01 --to 2020-12-31
                                              # one date range, written to decam_candidates_2018-2020.csv
    python lo4_precovery_search.py --ztf-cutouts   # rank ZTF images, fetch limits and cutouts

Inputs (same folder):
    lo4_ephemeris_2012-2026_6h.csv  geocentric astrometric RA/Dec every 6 h (JPL solution 1 orbit,
                                    REBOUND + DE421, matches Horizons to < 2 arcsec)
    nights_ctio.csv                 nights when LO4 was >= 15 deg up at Sun -12 deg from Cerro Tololo,
                                    elongation >= 30 deg and V <= 21.5
    nights_palomar.csv              the same for Palomar (ZTF)

Outputs:
    decam_candidates.csv  DECam exposures whose field centre lay within 1.1 deg of LO4's predicted
                          position at the exposure mid-time (a detector gap can still hide it)
    ztf_most_results.csv  IRSA MOST matches in ZTF images

Positions here are geocentric; topocentric parallax at LO4's distance is up to ~20 arcsec.
Before measuring any image, get the exact topocentric position and 3-sigma ellipse from Horizons
(the script prints a URL for each candidate).
"""
import csv, sys, time
import numpy as np
from scipy.interpolate import CubicSpline
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u

# JPL SBDB solution 1 (2026-10-21), heliocentric ecliptic J2000, epoch JD 2461200.5 TDB
ELEMENTS = dict(epoch_mjd=61200.0, a=0.7217597221969103, e=0.1944727872110572, i=25.09652074312002,
                node=307.9423620260661, peri=110.2296677978562, M=109.1970785031195)
DECAM_RADIUS_DEG = 1.1


def load_ephemeris(path='lo4_ephemeris_2012-2026_6h.csv'):
    rows = list(csv.DictReader(open(path)))
    jd = np.array([float(r['jd_utc']) for r in rows])
    ra = np.unwrap(np.radians([float(r['ra_deg']) for r in rows]))
    dec = np.array([float(r['dec_deg']) for r in rows])
    V = np.array([float(r['V']) for r in rows])
    s_ra, s_dec = CubicSpline(jd, ra), CubicSpline(jd, dec)

    def at(jd_utc):
        r = np.degrees(s_ra(jd_utc)) % 360
        d = s_dec(jd_utc)
        k = np.clip(np.searchsorted(jd, jd_utc), 0, len(jd) - 1)
        # motion rate in arcsec/min from the spline derivative
        dra = s_ra(jd_utc, 1) * np.cos(np.radians(d))
        rate = np.degrees(np.hypot(dra, np.radians(s_dec(jd_utc, 1)))) * 3600 / 1440
        return r, d, V[k], rate
    return at


def pick(row, *names):
    for n in names:
        if n in row.colnames:
            return row[n]
    return None


def horizons_url(t_iso, site='807'):
    from urllib.parse import quote
    q = (f"format=text&COMMAND='2026 LO4'&OBJ_DATA='NO'&MAKE_EPHEM='YES'&EPHEM_TYPE='OBSERVER'"
         f"&CENTER='{site}'&TLIST='{Time(t_iso).jd:.6f}'&QUANTITIES='1,9,23,36,37'")
    return 'https://ssd.jpl.nasa.gov/api/horizons.api?' + quote(q, safe="=&'")


def parse_time(val):
    """NOIRLab dates come as ISO strings, sometimes with a space, 'Z' or a +00:00 offset."""
    txt = str(val).strip().replace(' ', 'T')
    for sep in ('+', 'Z'):
        if sep in txt[10:]:
            txt = txt[:10] + txt[10:].split(sep)[0]
    return Time(txt, format='isot', scale='utc')


PROC_RANK = {'instcal': 0, 'resampled': 1, 'raw': 2}   # prefer calibrated images; skip stacks


def search_decam(at, date_from='0000', date_to='9999', tag=''):
    from astroquery.noirlab import NOIRLab
    NOIRLab.TIMEOUT = 180            # dense Milky Way fields return thousands of files
    nights = [n for n in csv.DictReader(open('nights_ctio.csv'))
              if date_from <= n['twilight_utc_sun-12'][:10] <= date_to]
    out_csv, out_fail = f'decam_candidates{tag}.csv', f'decam_failed_nights{tag}.txt'
    best, failed = {}, []

    def save():
        out = sorted(best.values(), key=lambda r: r['date_obs'])
        with open(out_csv, 'w', newline='') as f:
            if out:
                w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
        with open(out_fail, 'w') as f:
            f.write('\n'.join(failed))
        return out
    print(f'DECam: querying NOIRLab SIA for {len(nights)} nights ...', flush=True)
    for n, night in enumerate(nights):
        jd0 = float(night['jd_utc'])
        c = SkyCoord(float(night['ra_deg']) * u.deg, float(night['dec_deg']) * u.deg)
        tab = None
        for attempt in range(3):         # successful queries are cached, so a rerun skips them
            try:
                tab = NOIRLab.query_region(c, radius=1.5)
                break
            except Exception as ex:
                print(f"  {night['twilight_utc_sun-12']}: attempt {attempt + 1} failed ({type(ex).__name__})", flush=True)
                time.sleep(5 * (attempt + 1))
        if tab is None:
            failed.append(night['twilight_utc_sun-12'])
            continue
        if n == 0:
            print('  columns returned:', tab.colnames, flush=True)
        if n % 100 == 0:
            print(f'  night {n}/{len(nights)} ({night["twilight_utc_sun-12"][:10]}), {len(best)} candidates so far', flush=True)
        for row in tab:
            if 'decam' not in str(pick(row, 'instrument') or '').lower():
                continue
            obs_type = str(pick(row, 'obs_type') or 'object').lower()
            prod_type = str(pick(row, 'prod_type') or 'image').lower()
            proc_type = str(pick(row, 'proc_type') or 'raw').lower()
            if obs_type != 'object' or prod_type != 'image' or proc_type not in PROC_RANK:
                continue
            t_obs = pick(row, 'dateobs_center', 'file_dateobs', 'dateobs_min', 'date_obs')
            if t_obs is None or str(t_obs) in ('', 'None', '--'):
                continue
            try:
                t = parse_time(t_obs)
            except Exception:
                continue
            exptime = float(pick(row, 'exposure') or 0)
            if pick(row, 'dateobs_center') is None:      # file_dateobs is the start: move to mid-exposure
                t = t + exptime / 2 * u.s
            if abs(t.jd - jd0) > 0.6:
                continue
            ra_c, dec_c = pick(row, 'ra_center', 'ra'), pick(row, 'dec_center', 'dec')
            if ra_c is None or dec_c is None:
                continue
            r, d, V, rate = at(t.jd)
            sep = SkyCoord(r * u.deg, d * u.deg).separation(SkyCoord(float(ra_c) * u.deg, float(dec_c) * u.deg)).deg
            if sep > DECAM_RADIUS_DEG:
                continue
            key = t.isot[:19]                               # one row per exposure
            rec = dict(date_obs=t.isot[:19], filename=str(pick(row, 'archive_filename') or ''),
                       url=str(pick(row, 'url') or ''), proc_type=proc_type,
                       filter=str(pick(row, 'filter', 'ifilter') or ''), exposure=f'{exptime:g}',
                       proposal=str(pick(row, 'proposal') or ''),
                       release_date=str(pick(row, 'file_release_date', 'release_date') or '')[:10],
                       pred_ra=f'{r:.5f}', pred_dec=f'{d:.5f}', pred_V=f'{V:.2f}', rate_arcsec_min=f'{rate:.2f}',
                       sep_from_centre_deg=f'{sep:.3f}', horizons=horizons_url(t.isot))
            if key not in best or PROC_RANK[proc_type] < PROC_RANK[best[key]['proc_type']]:
                best[key] = rec
                save()          # results are on disk as soon as they are found
        time.sleep(0.5)
    out = save()
    print(f'DECam: {len(out)} candidate exposures written to {out_csv}', flush=True)
    print(f'DECam: {len(failed)} nights still failing after 3 tries (listed in {out_fail}); rerun to retry them', flush=True)


def ztf_windows():
    nights = list(csv.DictReader(open('nights_palomar.csv')))
    days = sorted({n['twilight_utc_sun-12'][:10] for n in nights if n['twilight_utc_sun-12'] >= '2018-03-01'})
    wins, start, prev = [], None, None
    for d in days:
        t = Time(d)
        if start is None:
            start = prev = t
        elif (t - prev).jd > 3:
            wins.append((start, prev)); start = t
        prev = t
    if start is not None:
        wins.append((start, prev))
    return wins


def search_ztf():
    from astroquery.ipac.irsa.most import Most
    Most.TIMEOUT = 300
    rows = []
    for t0, t1 in ztf_windows():
        print(f'ZTF: {t0.iso[:10]} to {t1.iso[:10]}', flush=True)
        res = None
        for attempt in range(3):
            try:
                # name input makes MOST use JPL's ephemeris; manual elements give a two-body orbit
                # that drifts by up to ~11 arcmin over five years for this object
                res = Most.query_object(catalog='ztf', input_mode='name_input', output_mode='Brief',
                                        obj_name='2026 LO4', obs_begin=t0.iso[:10], obs_end=t1.iso[:10])
                break
            except Exception as ex:
                print(f'  attempt {attempt + 1} failed ({type(ex).__name__}: {str(ex)[:120]})', flush=True)
                time.sleep(10 * (attempt + 1))
        if res is None:
            print('  giving up on this window', flush=True)
            continue
        for r in res:
            rows.append({k: str(r[k]) for k in res.colnames})
        time.sleep(1)
    with open('ztf_most_results.csv', 'w', newline='') as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f'ZTF: {len(rows)} matching images written to ztf_most_results.csv', flush=True)


PALOMAR = (33.3563, -116.8650)   # ZTF, MPC code I41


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


def _tangent(ra, dec, ra0, dec0):
    ra, dec, ra0, dec0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    return (np.degrees(np.cos(dec) * np.sin(ra - ra0) / c),
            np.degrees((np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / c))


def _edge_margin_deg(px, py, cx, cy):
    """Signed distance from point to the nearest edge of a convex quadrilateral (>0 inside)."""
    o = np.argsort(np.arctan2(cy, cx)); cx, cy = np.asarray(cx)[o], np.asarray(cy)[o]
    d = []
    for k in range(4):
        x1, y1, x2, y2 = cx[k], cy[k], cx[(k + 1) % 4], cy[(k + 1) % 4]
        d.append(((x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)) / np.hypot(x2 - x1, y2 - y1))
    return min(d)


def predicted_V(r, delta, phase_deg, H=18.98, G=0.15):
    a = np.radians(phase_deg)
    p1, p2 = np.exp(-3.33 * np.tan(a / 2) ** 0.63), np.exp(-1.87 * np.tan(a / 2) ** 1.22)
    return H + 5 * np.log10(r * delta) - 2.5 * np.log10((1 - G) * p1 + G * p2)


def ztf_cutouts(top_nights=12, size_arcsec=120):
    """Rank ZTF images by LO4's predicted brightness, fetch each image's limiting magnitude,
    and download small cutouts centred on the accurate predicted position."""
    import os, requests
    rows = list(csv.DictReader(open('ztf_most_results.csv')))
    jds = [float(r['obsjd']) for r in rows]
    pos = topocentric(jds, PALOMAR)
    ranked = []
    for r, (ra, dec) in zip(rows, pos):
        ra0, dec0 = float(r['ra']), float(r['dec'])
        cx, cy = zip(*[_tangent(float(r[f'ra{k}']), float(r[f'dec{k}']), ra0, dec0) for k in (1, 2, 3, 4)])
        px, py = _tangent(ra, dec, ra0, dec0)
        margin = _edge_margin_deg(px, py, cx, cy) * 60
        if margin < 1.0:            # outside, or within 1 arcmin of the edge
            continue
        V = predicted_V(float(r['sun_dist']), float(r['geo_dist']), float(r['phase']))
        ff = r['filefracday']
        base = (f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{ff[:4]}/{ff[4:8]}/{ff[8:]}/"
                f"ztf_{ff}_{int(r['field']):06d}_{r['filtercode']}_c{int(r['ccdid']):02d}_{r['imgtypecode']}_q{r['qid']}_sciimg.fits")
        ranked.append(dict(obsdate=r['obsdate'], obsjd=r['obsjd'], pid=r['pid'], filter=r['filtercode'],
                           pred_V=f'{V:.2f}', pred_ra=f'{ra:.6f}', pred_dec=f'{dec:.6f}',
                           edge_margin_arcmin=f'{margin:.1f}', maglimit='',
                           cutout_url=f'{base}?center={ra:.6f},{dec:.6f}&size={size_arcsec}arcsec&gzip=false'))
    print(f'ZTF: {len(ranked)} of {len(rows)} images contain the accurate predicted position', flush=True)
    # limiting magnitude per image from the IRSA metadata table
    pids = [x['pid'] for x in ranked]
    lim = {}
    for i in range(0, len(pids), 50):
        q = ('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?ct=csv&WHERE=pid%20IN%20('
             + ','.join(pids[i:i + 50]) + ')')
        try:
            resp = requests.get(q, timeout=120); resp.raise_for_status()
            for m in csv.DictReader(resp.text.splitlines()):
                if 'maglimit' in m:
                    lim[m['pid']] = m['maglimit']
                elif i == 0:
                    print('  metadata columns:', list(m.keys())); break
        except Exception as ex:
            print(f'  metadata query failed ({type(ex).__name__}: {str(ex)[:120]})', flush=True)
    for x in ranked:
        x['maglimit'] = lim.get(x['pid'], '')
    ranked.sort(key=lambda x: float(x['pred_V']))
    with open('ztf_ranked.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(ranked[0].keys())); w.writeheader(); w.writerows(ranked)
    print('ZTF: ranking written to ztf_ranked.csv', flush=True)
    # cutouts for the brightest nights (all frames of each night, for stacking along the motion)
    nights = []
    for x in ranked:
        if x['obsdate'][:10] not in nights:
            nights.append(x['obsdate'][:10])
    keep = set(nights[:top_nights])
    os.makedirs('ztf_cutouts', exist_ok=True)
    got = 0
    for x in ranked:
        if x['obsdate'][:10] not in keep:
            continue
        fn = f"ztf_cutouts/{x['obsdate'][:10]}_{x['pid']}.fits"
        if os.path.exists(fn):
            got += 1; continue
        try:
            resp = requests.get(x['cutout_url'], timeout=120)
            if resp.status_code in (401, 403):
                print(f"  {fn}: not public ({resp.status_code})", flush=True); continue
            resp.raise_for_status()
            open(fn, 'wb').write(resp.content); got += 1
        except Exception as ex:
            print(f"  {fn}: failed ({type(ex).__name__}: {str(ex)[:100]})", flush=True)
        time.sleep(0.3)
    print(f'ZTF: {got} cutouts in ztf_cutouts/ for the {len(keep)} brightest nights', flush=True)


if __name__ == '__main__':
    if '--ztf-cutouts' in sys.argv:
        ztf_cutouts()
        sys.exit()
    at = load_ephemeris()
    if '--ztf' not in sys.argv:
        args = sys.argv
        d0 = args[args.index('--from') + 1] if '--from' in args else '0000'
        d1 = args[args.index('--to') + 1] if '--to' in args else '9999'
        tag = f'_{d0[:4]}-{d1[:4]}' if ('--from' in args or '--to' in args) else ''
        search_decam(at, d0, d1, tag)
    if '--decam' not in sys.argv:
        search_ztf()
