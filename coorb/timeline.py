import sys, json, numpy as np
sys.path.insert(0,"/home/rithin_nagaraj/coorb"); import coorb_state as cs
fn, W = sys.argv[1], float(sys.argv[2])
D=np.load(fn,allow_pickle=True); t=D["t"]; phi=D["phi"]; step=t[1]-t[0]; w=int(W/step)
cent=np.arange(w//2,len(t)-w//2,w//2)
labs=np.array([[cs.label(p[c-w//2:c+w//2]) for c in cent] for p in phi])
tc=t[cent]
states=["L4","L5","QS","HS","HQS","CP","drift","circ","lost"]
frac={s:(labs==s).mean(0).tolist() for s in states}
json.dump(dict(t=tc.tolist(),frac=frac,nominal=labs[0].tolist()),open(fn.replace(".npz","_timeline.json"),"w"))
# print compact nominal timeline (run-length)
prev=None
for tt,l in zip(tc,labs[0]):
    if l!=prev: print(int(tt), l); prev=l
co=np.isin(labs,["L4","L5","QS","HS","HQS","CP"])
print("fraction co-orbital (any) at windows -40,-20,-10,0,10,20,40 kyr:", [round(float(co[:,np.argmin(abs(tc-x))].mean()),2) for x in (-40000,-20000,-10000,0,10000,20000,40000)])
