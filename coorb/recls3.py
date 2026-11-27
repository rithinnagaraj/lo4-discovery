import json, numpy as np, sys, os
sys.path.insert(0,"/home/rithin_nagaraj/coorb"); import coorb_state as cs
for planet, W in (("Venus",1000),("Earth",1000),("Mars",3000)):
  for src in ("scr","skp"):
    fn=f"{src}_{planet}.npz"
    if not os.path.exists(fn): continue
    D=np.load(fn,allow_pickle=True); meta={json.loads(l)["pdes"]:json.loads(l) for l in open(f"{src}_{planet}.jsonl")}
    s=float(D["samp"]); h=int(W/s/2); out=[]
    for pd,P in zip(D["pdes"],D["P"]):
      x=P[:,0]; m=len(x)//2; L=cs.label(x[m-h:m+h])
      if L in ("circ","drift","lost"): continue
      r=meta[str(pd)]
      out.append((L,r["full_name"][:26],r["condition_code"],r["data_arc"],r["H"],round(float(r["a"]),4),round(float(r["e"]),3),round(float(r["i"]),1),r["first_obs"]))
    print("==",planet,src,len(out))
    for o in sorted(out,key=lambda z:z[8] or ""): print("  ",o)
