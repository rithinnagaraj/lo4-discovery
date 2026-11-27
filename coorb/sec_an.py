import numpy as np, json
out={}
for fn in ('sec_fwd.npz','sec_bck.npz'):
    D=np.load(fn); t=D['t']; R=D['R']  # (n,9,T): phi a e i om Om iV OmV omV
    res=[]
    for k in range(R.shape[0]):
        om=R[k,4]; ok=~np.isnan(om); om=om[ok]; tt=t[ok]
        u=np.degrees(np.unwrap(np.radians(om)))
        # mean precession rate and libration test
        rate=(u[-1]-u[0])/(tt[-1]-tt[0])*1e3  # deg/kyr
        rng=u.max()-u.min()
        Om=np.degrees(np.unwrap(np.radians(R[k,5][ok]))); rOm=(Om[-1]-Om[0])/(tt[-1]-tt[0])*1e3
        varpi=np.degrees(np.unwrap(np.radians(R[k,4][ok]+R[k,5][ok])))
        rvp=(varpi[-1]-varpi[0])/(tt[-1]-tt[0])*1e3
        # omega period
        P=360/abs(rate) if rate!=0 else np.inf
        res.append(dict(rate_om=rate,range_om=rng,rate_Om=rOm,rate_varpi=rvp,P_om_kyr=P))
        if k<3: print(fn,k,'omega rate %.2f deg/kyr (P=%.0f kyr) range %.0f; Omega rate %.2f; varpi rate %.2f'%(rate,P,rng,rOm,rvp))
    lib=sum(r['range_om']<360 for r in res)
    print(fn,'omega librating (range<360) in',lib,'/',len(res),' median P_om=%.0f kyr'%np.median([r['P_om_kyr'] for r in res]))
    # e-cycle period from nominal via FFT
    e=R[0,2]; e=e[~np.isnan(e)]; f=np.fft.rfftfreq(len(e),abs(t[1]-t[0])); p=np.abs(np.fft.rfft(e-e.mean()))**2
    j=np.argmax(p[1:])+1; print('  dominant e period %.0f kyr'%(1/f[j]/1e3))
    # co-orbital vs omega: fraction co-orbital as function of omega (nominal+clones, windowed via |phi| proxy skipped)
    out[fn]=res
json.dump(out,open('sec_summary.json','w'))
