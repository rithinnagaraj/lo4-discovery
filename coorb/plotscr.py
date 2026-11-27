import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
planet, out = sys.argv[1], sys.argv[2]; names = sys.argv[3:]
D = np.load(f'/home/rithin_nagaraj/coorb/scr_{planet}.npz', allow_pickle=True)
pd = list(D['pdes']); samp = float(D['samp']); T = float(D['T'])
fig, ax = plt.subplots(len(names), 2, figsize=(12, 2.2*len(names)), squeeze=False)
for k, nm in enumerate(names):
    j = pd.index(nm); P = D['P'][j]; A = D['A'][j]
    t = (np.arange(P.shape[0]) - P.shape[0]//2) * samp
    ax[k,0].plot(t, P[:,0], ',', ms=1); ax[k,0].set_ylim(-180,180); ax[k,0].set_title(nm+' phi')
    ax[k,1].plot(t, A); ax[k,1].set_title('a')
plt.tight_layout(); plt.savefig(out, dpi=80)
