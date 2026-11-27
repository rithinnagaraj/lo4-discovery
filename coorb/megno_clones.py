import sys, json, multiprocessing as mp
sys.path.insert(0, '/home/rithin_nagaraj/coorb'); import coorb_clones2 as cc
def run(args):
    k, T, fn, els = args
    import rebound
    sim = rebound.Simulation(fn); sim.integrator = 'ias15'
    a, e, inc, node, peri, M = els[k]
    sim.add(primary=sim.particles['Sun'], m=0, a=a, e=e, inc=inc, Omega=node, omega=peri, M=M); sim.N_active = sim.N - 1
    sim.init_megno(seed=1); out = []
    for tt in [T * f for f in (0.1, 0.2, 0.4, 0.6, 0.8, 1.0)]:
        sim.integrate(tt); l = sim.lyapunov(); out.append(dict(t=tt, megno=sim.megno(), lyap_time_yr=(1 / l if l > 0 else None)))
    return dict(clone=k, T=T, checkpoints=out)
if __name__ == '__main__':
    d = cc.fetch('2026 LO4'); epoch, els, meta = cc.clones_from_cov(d, 8)
    fn = '/tmp/megno_lo4c.bin'; cc.base(epoch, fn, True)
    jobs = [(k, 10000.0, fn, els) for k in range(1, 8)] + [(0, 30000.0, fn, els), (0, -30000.0, fn, els)]
    with mp.Pool(len(jobs)) as p: R = p.map(run, jobs, chunksize=1)
    json.dump(R, open('megno_lo4_clones.json', 'w'), indent=1)
    for r in R: print(r['clone'], r['T'], [(int(c['t']), round(c['megno'], 2), round(c['lyap_time_yr']) if c['lyap_time_yr'] else None) for c in r['checkpoints']])
