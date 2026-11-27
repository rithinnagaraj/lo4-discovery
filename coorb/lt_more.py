import numpy as np, json
out={}
for fn in ('lt_LO4_fwd1M.npz','lt_LO4_bck1M.npz'):
    D=np.load(fn,allow_pickle=True); t=D['t']; a=D['a']; e=D['e']; phi=D['phi']
    Q=a*(1+e)
    first=[]
    for k in range(len(a)):
        j=np.where(Q[k]>0.983)[0]; first.append(float(abs(t[j[0]])) if len(j) else np.inf)
    first=np.array(first)
    # clone coherence: circular spread of phi vs nominal over time, and spread in a
    d=np.abs(((phi-phi[0]+180)%360)-180)
    med=np.nanmedian(d[1:],0)
    jdec=np.argmax(med>30) if (med>30).any() else -1
    sa=np.nanstd(a,0)
    print(fn,'first Q>0.983 (kyr): min %.0f median %.0f  n_never %d'%(np.min(first)/1e3,np.median(first)/1e3,np.isinf(first).sum()))
    print('  sorted', np.round(np.sort(first)/1e3,0).tolist())
    print('  clone decorrelation (median dphi>30deg) at |t| = %.0f kyr'%(abs(t[jdec])/1e3))
    for x in (2e4,5e4,1e5,1.5e5,2e5,3e5):
        j=np.argmin(abs(abs(t)-x)); print('   |t|=%dk med dphi=%.1f  std a=%.5f'%(x/1e3,med[j],sa[j]))
    out[fn]=dict(firstQ=first.tolist(),t_decor=float(abs(t[jdec])))
json.dump(out,open('lt_more.json','w'))
