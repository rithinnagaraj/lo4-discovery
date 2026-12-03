"""Step 15. (a) IF the candidate is LO4, how much would it sharpen future positions? (linear update of the JPL covariance)
(b) How sharply will recovery observations re-predict the 2015 position? (the pre-registered test T5d)"""
from common import *
C = np.load(OUT / 'clones2015.npz'); S = C['S']; key = '2015-09-03T23:48:12'; r3, d3 = C[key.replace(':', '')]
Y = offsets(r3, d3)[1:]; y_obs = offsets(np.array([CANDIDATE[0]]), np.array([CANDIDATE[1]]), r3[0], d3[0])[0]
Cxy = np.cov(np.hstack([S[1:], Y]).T)[:6, 6:]; K = Cxy @ np.linalg.inv(np.cov(Y.T) + np.eye(2) * 0.25 ** 2)
mu2 = MEAN + K @ (y_obs - Y.mean(0)); C2 = COV - K @ Cxy.T
print('(a) element shifts if the candidate is LO4 (in JPL sigmas):', np.round((mu2 - MEAN) / np.sqrt(np.diag(COV)), 2))
dates = ['2026-12-15T00:00', '2027-02-01T00:00', '2027-03-15T00:00', '2027-04-30T00:00', '2027-08-01T00:00', '2028-03-01T00:00']
A = propagate(clones(300, seed=5), dates); B = propagate(clones(300, seed=5, mean=mu2, cov=C2), dates)
for d in dates:
    a, b = A[d], B[d]; ua = ellipse(offsets(a['ra'], a['dec'])[1:])[0]; ub = ellipse(offsets(b['ra'], b['dec'])[1:])[0]
    print(f'   {d[:10]}: 3-sigma {ua:5.1f}" now -> {ub:4.1f}" with the 2015 point')
# (b) simulated recovery astrometry, linear conditioning of the 2015 position
fut = ['2027-01-10T09:00', '2027-01-25T09:00', '2027-02-10T09:00', '2027-03-01T09:00', '2027-03-20T09:00', '2027-04-10T09:00', '2027-04-28T09:00']
Pf = propagate(S, fut, site='CTIO'); Yf = {d: offsets(Pf[d]['ra'], Pf[d]['dec'])[1:] for d in fut}
ev, evec = np.linalg.eigh(np.cov(Y.T)); u = evec[:, 1]; s0 = np.sqrt(ev[1])
def post(ds, err):
    Yb = np.hstack([Yf[d] for d in ds]); Cab = np.cov(np.hstack([Y, Yb]).T)[:2, 2:]
    Cp = np.cov(Y.T) - Cab @ np.linalg.inv(np.cov(Yb.T) + np.eye(Yb.shape[1]) * err ** 2) @ Cab.T; return np.sqrt(u @ Cp @ u)
print(f'(b) 2015-09-03 along-track 1-sigma now {s0:.1f}"')
for ds, lab in ((fut[:2], '2 nights in Jan 2027'), (fut[:4], '4 nights to Mar 2027'), (fut, '7 nights to end Apr 2027')):
    print(f'   after {lab:24s}: {post(ds, 0.3):.1f}" (0.3" astrometry), {post(ds, 0.15):.1f}" (0.15")')
from scipy.stats import norm
s_c = (Y @ u).mean(); sc = float(offsets(np.array([CANDIDATE[0]]), np.array([CANDIDATE[1]]), r3[0], d3[0])[0] @ u)
p = norm.cdf((sc + 20) / s0) - norm.cdf((sc - 20) / s0)
print(f'   candidate sits {sc:+.1f}" along; chance an unrelated object passes a +-20" window by luck: {p:.2f}')
np.savez(OUT / 'conditioned.npz', mu2=mu2, C2=C2)
