import sys, json, numpy as np
for planet, W in (('Venus',1000),('Earth',1000),('Mars',3000),('Saturn',10000),('Uranus',30000),('Neptune',50000)):
    D = np.load(f'/home/rithin_nagaraj/coorb/scr_{planet}.npz', allow_pickle=True)
    meta = {json.loads(l)['pdes']: json.loads(l) for l in open(f'/home/rithin_nagaraj/coorb/scr_{planet}.jsonl')}
    samp = float(D['samp']); out=[]
    for pd, P in zip(D['pdes'], D['P']):
        m = P.shape[0]//2; h = int(W/samp)
        x = P[m-h:m+h, 0]; x = x[~np.isnan(x)]
        if len(x) < h: continue
        hist = np.histogram(x, bins=72, range=(-180,180))[0] > 0
        # largest run of empty bins (circular)
        e = np.concatenate([~hist, ~hist]); best=run=0
        for v in e:
            run = run+1 if v else 0; best=max(best,run)
        best = min(best,72)*5
        if best >= 20:
            empty = np.where(~hist)[0]*5-180
            r = meta[str(pd)]
            out.append((best, str(pd), r['phi_long'], r['condition_code'], r['data_arc'], r['H'], round(float(r['e']),3), round(float(r['i']),1), r['first_obs'], 'gap_ctr~%d'%int(np.degrees(np.angle(np.exp(1j*np.radians(empty)).mean())))))
    print('==', planet, len(out))
    for o in sorted(out, reverse=True): print('  ', o)
