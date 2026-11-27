# 2026 LO4: working notes (21 Nov 2026), revised after the adversarial review

> **Final status:** superseded by `report_lo4/executive_summary_LO4.pdf` (claims C1–C8, after the second review).
> Results that came after these notes:
> - **Stress test:** 100/100 H-QS at 10× and 30× covariance.
> - **MEGNO:** 2.00–2.16 at 10 kyr for the nominal and 7 clones. The nominal stays at ≈2 until +24 kyr, then reaches 2.6 at +30 kyr and 6.1 at −30 kyr. The comparators reach 37–184.
> - **1-Myr runs (GR):**
>   - Duty cycle 58% (future) and 32% (past).
>   - No clone is Earth-crossing before +200 kyr (forward) or −252 kyr (backward).
>   - Co-orbital fraction ≤ 0.19 from −180 to −25 kyr.
>   - Clones return at +85–105 kyr.
> - **Yarkovsky ±4e-4 au/Myr:** timing unchanged; duty cycle 52%/58%.
> - **ω test:** inconclusive.
> - **Data files:** `megno_*.json`, `lt_summary_*.json`, `lt_more.json`.
> - **Novelty re-check, 25 Nov 2026:** Exa agent and about 15 direct searches found no prior report.
> - **2025 LP check, 25 Nov 2026:** 2025 LP is an Atira (DECam; a = 0.7437, Q = 0.864) just outside the screen
>   window. It is not co-orbital:
>   - ±3 kyr: 100/100 clones circulate (φ drifts −23.9°/yr).
>   - ±50 kyr: 8/8 clones circulate (1-yr sampling; an earlier 10-yr-sampled run aliased).
>   - Unlike LO4, it becomes Earth-crossing within 50 kyr (Q_max 1.03–1.06).
>   - VM files: `c2_2025LP*.npz`.
> - **Horizons cross-check, 27 Nov 2026** (`hz_check.py`, `hz_LO4.npz`). This is an independent integrator and
>   force model: JPL Horizons osculating heliocentric ecliptic elements of LO4 and Venus, 1600–2500 at 1-yr steps
>   (DE441, SB441-N16 perturbers, GR).
>   - Horizons φ matches our REBOUND nominal to ≤ 0.056°, and a to ≤ 7.7e-5 au.
>   - a = 0.7210–0.7257 au.
>   - Smoothed turning points: −317 yr (+18.0°), −150 (+23.2°), +16 (+18.3°), +182 (+23.7°), +347 (+18.6°).
>   - Libration period ≈ 330 yr.

## Object
2026 LO4 is an Atira near-Earth object.
- **Discovery:** DECam (W84) on 2026-06-07. Follow-up came from Magellan, LCO, CTIO and Faulkes South. The
  observations first appeared in MPEC 2026-U62, a Daily Orbit Update of 21 Oct 2026.
- **Orbit (JPL solution 1):** 30 observations, 112-day arc, condition code 4.
  - a = 0.7218 au, e = 0.194, i = 25.1°.
  - q = 0.581 au, Q = 0.862 au.
  - H = 18.98 ± 0.29.
- **MOIDs:** Venus 0.0285 au, Earth 0.254 au.

## Claims (revised)
- **C1. Co-orbital with Venus in a compound horseshoe–quasi-satellite (HS–QS, "H-RS") orbit.**
  - Semi-analytic check (numerically averaged R(σ), Gallardo-style), using the epoch elements:
    - Minima of R: −62° (L5), −1° (QS) and +62.5° (L4).
    - Maxima of R: −18.25°, +21.0° (the highest; the barrier) and 179.5° (L3).
  - The numerical trajectory, smoothed over 5 yr, turns at about 17–18° and about 21–23°, i.e. on both sides of
    the +21° barrier. It passes over the lower −18° peak and through the QS well.
  - This is the Namouni (1999) compound HS–QS topology, as for 3753 Cruithne (Earth) and 2001 CK32 (Venus). It is
    not a pure horseshoe, so a "first Venus horseshoe" claim cannot be made.
  - The label is the same in the ecliptic and Venus-plane frames (max |Δφ| = 0.72°), with the MPC orbit, and with
    IAS15 (max |Δφ| vs MERCURIUS = 0.014° over ±1 kyr).
- **C2. Robust to orbit uncertainty.**
  - 100/100 JPL-covariance clones are HQS over ±3 kyr, at both dt = 0.002 and dt = 0.005.
  - Stress tests at 10× and 30× the covariance: pending.
- **C3. First known Venus co-orbital whose orbit lies entirely inside Earth's (Q < 0.983 au; an Atira).**
  - There are 21 previously known Venus co-orbitals, including 2025 TV10 (the 21st, Carruba et al. 2026). All have
    e ≥ 0.362 and Q ≥ 0.988 au; the minimum is 2020 SB (e = 0.362, Q = 0.988). LO4's e = 0.194 is about half that.
  - Carruba et al. 2025 argued that a hidden low-e population exists, and LO4 is the first member found well below
    their e < 0.38 boundary. 2020 SB, at e = 0.362, already sat just below it.
  - Pokorný & Kuchner 2019 proposed stable co-orbitals with e < 0.1 and low i. LO4 is intermediate (e = 0.19,
    i = 25°), not that population.
- **C4.** H = 18.98 ± 0.29 is comparable to the brightest known Venus co-orbital, 2001 CK32 (H = 19.23). No
    "largest" claim is made.
- **C5. Earth-decoupled and highly predictable.**
  - Geometry: over ±50 kyr no clone reaches Q > 0.954 au (max 0.879 au over ±3 kyr). The nominal orbit never comes
    within 0.25 au of Earth in 800 yr.
  - Predictability: all 48 clones end the current HQS episode at +17.5 to +18.3 kyr.
  - The clone-divergence "e-folding" numbers were dropped because they are linear Keplerian shear (reviewer).
    MEGNO/Lyapunov results from variational equations are pending.
- **C6. Current episode and lifetime.**
  - Nominal timeline: co-orbital at −24.5 to −14 kyr (HQS); circulating at −13 to −10 kyr; HQS/HS at −10 to
    −7 kyr; circulating at −6.5 to −3.5 kyr; HQS from −2.75 kyr to +18.25 kyr; circulating afterwards.
  - The current episode is therefore about 21 kyr, within the 12 ± 6 kyr typical "co-orbital cycle" range or
    slightly longer.
  - 1-Myr runs with GR (32 clones forward, 32 backward) and Yarkovsky bracketing (±4e-4 au/Myr) are pending.

## Classifier recovery of the known Venus co-orbitals
- Nominal screen, all 20 that lie in the zone:
  - 14/20 are labelled resonant (QS/HS/HQS/L4/CP) in the window centred on t = 0.
  - 18/20 are labelled resonant somewhere within ±3 kyr.
- The two misses, 2014 JU15 and 2019 HH3, have only short future H-RS episodes in the literature.
