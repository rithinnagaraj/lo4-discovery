import sys, json, numpy as np
sys.path.insert(0,"/home/rithin_nagaraj/coorb"); import coorb_state as cs
W=float(sys.argv[1]); out={}
CO=["L4","L5","QS","HS","HQS","CP"]
for fn in sys.argv[2:]:
    D=np.load(fn,allow_pickle=True); t=D["t"]; phi=D["phi"]; a=D["a"]; e=D["e"]; step=abs(t[1]-t[0]); w=int(W/step)
    cent=np.arange(w//2,len(t)-w//2,w//2)
    def lab(p,c):
        x=p[c-w//2:c+w//2]
        return 'lost' if np.isnan(x).any() else cs.label(x)
    labs=np.array([[lab(p,c) for c in cent] for p in phi]); tc=t[cent]
    co=np.isin(labs,CO)
    Q=a*(1+e); q=a*(1-e)
    res=dict(t=tc.tolist(), co_frac=co.mean(0).tolist(), nominal=labs[0].tolist(),
             frac={s:(labs==s).mean(0).tolist() for s in CO+["drift","circ","lost"]},
             duty_per_clone=co.mean(1).tolist(), duty_mean=float(co.mean()),
             lost=int((labs[:,-1]=='lost').sum()), n=int(len(phi)),
             Qmax=float(np.nanmax(Q)), qmin=float(np.nanmin(q)), amin=float(np.nanmin(a)), amax=float(np.nanmax(a)),
             emax=float(np.nanmax(e)), imax=float(np.nanmax(D['i'])),
             state_mix={s:float((labs==s).mean()) for s in CO+["drift","circ","lost"]})
    # episode lengths (nominal + all clones)
    ep=[]
    for row in co:
        r=0
        for v in row:
            if v: r+=1
            elif r: ep.append(r*W/2); r=0
        if r: ep.append(r*W/2)
    res['episode_len_median']=float(np.median(ep)) if ep else 0; res['episode_len_p90']=float(np.percentile(ep,90)) if ep else 0; res['n_episodes']=len(ep)
    out[fn]=res
    print(fn, 'duty', round(res['duty_mean'],3),'lost',res['lost'],'/',res['n'],'Qmax',round(res['Qmax'],3),'qmin',round(res['qmin'],3),'a',round(res['amin'],4),round(res['amax'],4),'emax',round(res['emax'],3),'imax',round(res['imax'],1))
    print('  mix', {k:round(v,3) for k,v in res['state_mix'].items()})
    print('  episodes median/p90 (yr)', res['episode_len_median'], res['episode_len_p90'], 'n', res['n_episodes'])
    for x in (1e4,5e4,1e5,2e5,5e5,9.9e5):
        j=np.argmin(abs(abs(tc)-x)); print('   |t|=%d co=%.2f'%(x,co[:,j].mean()))
json.dump(out,open('lt_summary_%d.json'%int(W),'w'))
