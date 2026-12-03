"""Cut out LO4's predicted position from each DECam candidate exposure.

    python decam_cutouts.py                 # uses decam_candidates.csv
    python decam_cutouts.py other.csv       # or another candidates file
    python decam_cutouts.py --keep          # keep the downloaded detector files

Needs lo4_precovery_search.py and lo4_ephemeris_2012-2026_6h.csv in the same folder.
Writes decam_cutouts/<date>_<filter>_<exptime>s_<detector>.fits.fz (6 arcmin squares for 2015, 2.5 arcmin later,
one per detector the square touches) and decam_cutouts/summary.csv.
"""
import csv, os, sys, time
import numpy as np
import requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from astropy.nddata import Cutout2D
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
import lo4_precovery_search as S

CTIO = (-30.16944, -70.80639)          # Blanco 4-m, MPC code 807
BASE = 'https://astroarchive.noirlab.edu/api/retrieve/'


def size_for(date_obs):
    """Cutout side in arcsec: JPL's 3-sigma ellipse is ~140 arcsec long in 2015, ~30 arcsec by 2022."""
    return 360 if date_obs < '2018' else 150


def hdu_for(md5, ra, dec, side):
    """Ask NOIRLab which detectors (HDUs) of this exposure overlap the cutout box. None = not known."""
    try:
        from astroquery.noirlab import NOIRLab
        NOIRLab.TIMEOUT = 180
        tab = NOIRLab.query_region(SkyCoord(ra * u.deg, dec * u.deg), radius=side / 3600 * 0.75, hdu=True)
    except Exception as ex:
        print(f'    detector lookup failed ({type(ex).__name__}); will download the whole exposure', flush=True)
        return None, False
    cols = tab.colnames
    md5col = next((c for c in cols if c.endswith('md5sum')), None)
    idxcol = next((c for c in cols if c.endswith('hdu_idx')), None)
    if md5col is None or idxcol is None:
        print('    detector lookup columns:', cols, flush=True)
        return None, False
    idx = sorted({int(r[idxcol]) for r in tab if str(r[md5col]) == md5})
    if not idx:
        return None, True                      # no detector of this exposure listed near the spot
    return idx, False


def download(md5, hdu_idx, path):
    url = BASE + md5 + '/' + ('?hdus=0,' + ','.join(map(str, hdu_idx)) if hdu_idx else '')
    with requests.get(url, stream=True, timeout=600) as r:
        r.raise_for_status()
        n = 0
        with open(path, 'wb') as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk); n += len(chunk)
    return n


def find_and_cut(path, ra, dec, side_arcsec):
    """One cutout per detector that overlaps the box; flags the detector holding the nominal position."""
    out = []
    with fits.open(path) as hl:
        prim = hl[0].header
        for h in hl:
            if h.data is None or h.data.ndim != 2:
                continue
            w = WCS(h.header)
            x, y = w.all_world2pix([[ra, dec]], 0)[0]
            ny, nx = h.data.shape
            pix = float(np.mean(proj_plane_pixel_scales(w.celestial))) * 3600   # arcsec per pixel, CD or PC form
            side = int(round(side_arcsec / pix))
            try:
                cut = Cutout2D(h.data.astype(np.float32), (x, y), (side, side), wcs=w, mode='partial', fill_value=np.nan)
            except Exception:
                continue                       # no overlap with this detector
            if not np.isfinite(cut.data).any():
                continue
            hdr = cut.wcs.to_header(relax=True)
            for k in ('DATE-OBS', 'MJD-OBS', 'EXPTIME', 'FILTER', 'AIRMASS', 'OBJECT', 'PROPID', 'MAGZERO', 'MAGZPT',
                      'SEEING', 'FWHMAV', 'SKYBRITE', 'SKYSIGMA', 'GAINA', 'GAINB', 'SATURATA', 'PHOTFLAG'):
                for src in (h.header, prim):
                    if k in src:
                        hdr[k] = src[k]; break
            hdr['CCDNAME'] = h.header.get('EXTNAME', h.name)
            on = bool(0 <= x < nx and 0 <= y < ny)
            hdr['LO4ONCCD'] = (on, 'nominal position falls on this detector')
            out.append((cut.data, hdr, (x, y, nx, ny), on))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keep = '--keep' in sys.argv
    rows = list(csv.DictReader(open(args[0] if args else 'decam_candidates.csv')))
    os.makedirs('decam_cutouts', exist_ok=True); os.makedirs('decam_downloads', exist_ok=True)
    summary = []
    for r in rows:
        md5 = r['url'].rstrip('/').split('/')[-1]
        t = Time(r['date_obs'], format='isot', scale='utc')
        ra, dec = S.topocentric([t.jd], CTIO, 'lo4_ephemeris_2012-2026_6h.csv')[0]
        band = r['filter'].split()[0]
        name = f"{r['date_obs'][:19].replace(':', '')}_{band}_{float(r['exposure']):g}s"
        print(f"{r['date_obs']}  {band}  {r['exposure']} s  LO4 at {ra:.5f} {dec:+.5f}", flush=True)
        side = size_for(r['date_obs'])
        idx, gap = hdu_for(md5, ra, dec, side)
        if gap:
            print('    NOIRLab lists no detector at this spot (likely a chip gap); downloading the whole exposure to check', flush=True)
        path = f'decam_downloads/{md5}.fits.fz'
        try:
            try:
                n = download(md5, idx, path)
            except Exception as ex:
                if not idx:
                    raise
                print(f'    detector-only download refused ({type(ex).__name__}); fetching the whole exposure', flush=True)
                idx = None
                n = download(md5, None, path)
            print(f'    downloaded {n / 1e6:.1f} MB' + ('' if idx else ' (whole exposure)'), flush=True)
        except Exception as ex:
            print(f'    download failed ({type(ex).__name__}: {str(ex)[:120]})', flush=True)
            summary.append(dict(name=name, date_obs=r['date_obs'], band=band, exptime=r['exposure'], status='download failed',
                                pred_ra=f'{ra:.6f}', pred_dec=f'{dec:.6f}', ccd='', nominal_on_ccd='', file=''))
            continue
        cuts = find_and_cut(path, ra, dec, side)
        if not cuts:
            print('    the search box is not on any detector in the file', flush=True)
            summary.append(dict(name=name, date_obs=r['date_obs'], band=band, exptime=r['exposure'], status='not on a detector',
                                pred_ra=f'{ra:.6f}', pred_dec=f'{dec:.6f}', ccd='', nominal_on_ccd='', file=''))
        for data, hdr, where, on in cuts:
            hdr['LO4_RA'] = (ra, 'predicted topocentric RA, CTIO'); hdr['LO4_DEC'] = (dec, 'predicted topocentric Dec')
            hdr['LO4_V'] = (float(r['pred_V']), 'predicted V'); hdr['LO4_RATE'] = (float(r['rate_arcsec_min']), 'arcsec/min')
            hdr['DATEMID'] = (r['date_obs'], 'mid-exposure UTC')
            fn = f"decam_cutouts/{name}_{hdr['CCDNAME']}.fits.fz"
            fits.HDUList([fits.PrimaryHDU(), fits.CompImageHDU(data, hdr, quantize_level=16)]).writeto(fn, overwrite=True)
            print(f"    {hdr['CCDNAME']}: {'holds the predicted position' if on else 'covers part of the box'} -> {fn}", flush=True)
            summary.append(dict(name=name, date_obs=r['date_obs'], band=band, exptime=r['exposure'], status='ok',
                                pred_ra=f'{ra:.6f}', pred_dec=f'{dec:.6f}', ccd=hdr['CCDNAME'], nominal_on_ccd=on, file=fn))
        if not keep:
            os.remove(path)
        time.sleep(1)
    with open('decam_cutouts/summary.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys())); w.writeheader(); w.writerows(summary)
    print(f"done: {sum(s['status'] == 'ok' for s in summary)} cutouts in decam_cutouts/", flush=True)
    print('next: zip -r decam_for_claude.zip decam_cutouts', flush=True)


if __name__ == '__main__':
    main()
