import numpy as np, csv
from astropy.time import Time
import sys; sys.path.insert(0,'.')
from orbit import bary, earth
rows=list(csv.DictReader(open('lo4_ephemeris_2012-2026_6h.csv')))
JD=np.array([float(r['jd_utc']) for r in rows]); RA=np.unwrap(np.radians([float(r['ra_deg']) for r in rows])); DEC=np.array([float(r['dec_deg']) for r in rows])
Vv=np.array([float(r['V']) for r in rows]); EL=np.array([float(r['elong_deg']) for r in rows]); SKY=np.array([r['sky'] for r in rows])
def interp(jd):
    from scipy.interpolate import CubicSpline
    return None
from scipy.interpolate import CubicSpline
csr=CubicSpline(JD,RA); csd=CubicSpline(JD,DEC)
def pos(jd): return np.degrees(csr(jd))%360, csd(jd)
def gmst(jd): return (280.46061837+360.98564736629*(jd-2451545.0))%360
def alt(lat,lon,ra,dec,jd):
    H=np.radians(gmst(jd)+lon-ra); la=np.radians(lat); d=np.radians(dec)
    return np.degrees(np.arcsin(np.sin(la)*np.sin(d)+np.cos(la)*np.cos(d)*np.cos(H)))
def sunradec(jd):
    tt=jd+69.2/86400; v=bary('sun',tt)-earth(tt); d=np.linalg.norm(v)
    return np.degrees(np.arctan2(v[1],v[0]))%360, np.degrees(np.arcsin(v[2]/d))
def nights(lat,lon,name):
    out=[]
    d0=Time("2012-09-01",scale='utc').jd; d1=Time("2026-06-06",scale='utc').jd
    for day in np.arange(d0,d1+1):
        k=np.argmin(abs(JD-day)); sky=SKY[k]
        if EL[k]<30 or Vv[k]>21.5: continue
        sr,sd=sunradec(day)
        ts=day-0.5-lon/360+np.arange(0,1,2/1440)
        sa=alt(lat,lon,sr,sd,ts)
        idx=np.where(sa<-12)[0]
        if not len(idx): continue
        i=idx[-1] if sky=='morning' else idx[0]
        t=ts[i]; r,dd=pos(t); a=alt(lat,lon,r,dd,t)
        if a<15: continue
        k2=np.argmin(abs(JD-t))
        out.append((Time(t,format='jd').iso[:16],f"{t:.4f}",f"{r:.4f}",f"{dd:.4f}",f"{Vv[k2]:.2f}",f"{EL[k2]:.1f}",sky,f"{a:.1f}"))
    with open(f'nights_{name}.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['twilight_utc_sun-12','jd_utc','ra_deg','dec_deg','V','elong_deg','sky','alt_deg']); w.writerows(out)
    print(name,len(out))
nights(-30.17,-70.80,'ctio')
nights(33.36,-116.86,'palomar')
