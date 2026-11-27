import sys, math, numpy as np, rebound
sys.path.insert(0,".")
from coorb_clones import fetch, clones_from_cov, base
from coorb_analyze import label
des, planet = sys.argv[1], sys.argv[2]
d = fetch(des); epoch, els, meta = clones_from_cov(d, 1)
base(epoch, "ra.bin")
out = {}
for direction in (-1, 1):
    sim = rebound.Simulation("ra.bin"); sim.integrator = "mercurius"; sim.dt = 0.5*direction
    a,e,inc,node,peri,M = els[0]
    sim.add(primary=sim.particles["Sun"], m=0, a=a,e=e,inc=inc,Omega=node,omega=peri,M=M); sim.N_active = sim.N-1
    rows=[]
    for k in range(3000):
        sim.integrate(direction*(k+1)*20)
        o=sim.particles[-1].orbit(primary=sim.particles["Sun"]); op=sim.particles[planet].orbit(primary=sim.particles["Sun"])
        rows.append([o.M, o.omega, o.Omega, op.l, o.a])
    out[direction]=np.array(rows)
R=np.vstack([out[-1][::-1], out[1]]); t=np.concatenate([-np.arange(3000,0,-1)*20, np.arange(1,3001)*20])
w=lambda x:(np.degrees(x)+180)%360-180
mid=len(t)//2
for sw in (1,-1):
  for so in (1,-1):
    phi=w(R[:,0]+sw*R[:,1]+so*R[:,2]-R[:,3])
    labs=[label(phi[mid-h:mid+h]) for h in (150,375,750)]
    u=np.degrees(np.unwrap(np.radians(phi)))
    nm = "M" + ("+" if sw>0 else "-") + "w" + ("+" if so>0 else "-") + "O-lp"
    print(nm, "windows 6/15/30 kyr:", labs, "range -30..+3 kyr:", round(float(np.ptp(u[mid-1500:mid+150])),1))
