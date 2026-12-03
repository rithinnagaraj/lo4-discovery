import numpy as np, sys, csv
sys.path.insert(0, ".")
from orbit import ephem
from astropy.time import Time
import warnings; warnings.filterwarnings('ignore')
t_end = Time("2026-06-07 00:00", scale='utc').tt.jd; t_beg = Time("2012-09-01 00:00", scale='utc').tt.jd
jds = np.arange(t_end, t_beg-0.25, -0.25)
e = ephem(jds)[::-1]
utc = Time(e[:,0], format='jd', scale='tt').utc
with open('lo4_ephemeris_2012-2026_6h.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['utc','jd_utc','ra_deg','dec_deg','V','elong_deg','sky','helio_au','geo_au','phase_deg'])
    for k,row in enumerate(e):
        w.writerow([utc[k].iso[:16], f"{utc[k].jd:.4f}", f"{row[1]:.5f}", f"{row[2]:.5f}", f"{row[3]:.2f}", f"{row[4]:.2f}", 'evening' if row[5]>0 else 'morning', f"{row[6]:.4f}", f"{row[7]:.4f}", f"{row[8]:.1f}"])
print('rows', len(e))
