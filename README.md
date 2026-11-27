# 2026 LO4: a Venus co-orbital asteroid inside Earth's orbit

This repository holds the code and summary outputs behind our analysis of asteroid **2026 LO4**. 2026 LO4 is an Atira asteroid (aphelion 0.862 au) discovered with DECam on 2026 June 7. For the current orbit solution (JPL SBDB solution 1, 112-day arc), it is in a 1:1 mean-motion resonance with Venus, in a compound horseshoe–quasi-satellite orbit.

Status: **provisional.** The orbit rests on a single observing season, and recovery in Dec 2026 – Mar 2027 is the decisive test.

## What is here

All code is in `coorb/`.

| Script | Purpose |
|---|---|
| `coorb_screen_v2.py`, `coorb_scan.py` | Screen near-Earth objects in the co-orbital zones of the inner planets |
| `coorb_clones2.py` | Covariance clones from JPL SBDB, integrated with REBOUND/MERCURIUS. Records φ = λ − λ_planet, a, e, i |
| `coorb_state.py`, `timeline.py` | Classify the co-orbital state (tadpole, horseshoe, quasi-satellite, compound, circulating) in sliding windows |
| `lo4_altchecks.py`, `clones_mpc.py` | Alternative checks: IAS15, MPC orbit, Venus-plane frame |
| `hz_check.py` | Independent cross-check: φ from JPL Horizons osculating elements, 1600–2500 |
| `lo4_semianalytic.py` | Semi-analytic averaged 1:1 disturbing function R(σ) and energy levels H(a, σ), after Gallardo (2020) |
| `coorb_megno.py`, `megno_clones.py` | MEGNO chaos indicator (IAS15 variational equations) |
| `coorb_lt_inner.py`, `lt_analyze.py`, `lt_more.py`, `fig7.py` | ±1 Myr integrations with GR (REBOUNDx) and Yarkovsky-like drift; duty cycle and Earth-crossing times |
| `coorb_secular.py`, `sec_an.py` | Secular angles (ω, Ω, ϖ) over ±250 kyr |
| `make_lo4_figs.py`, `build_lo4_pdf.py` | Figures and the executive-summary PDF |

The JSON/NPZ files are summary outputs used in the report. `lo4_findings.md` holds the working notes. Full raw trajectories (about 1.2 GB) are not included.

## Requirements

Python 3 with `rebound` 4.4.10, `reboundx` 4.4.1, `numpy` and `matplotlib` (plus `reportlab` and `pypdf` for the PDF). Orbits and planetary states are downloaded from the JPL SBDB and Horizons APIs at run time.

Several scripts still contain absolute paths from the machine they were run on (`/home/.../coorb`). Change these to your local path before running them.

## Authors

Rithin Nagaraj, Yeshodhara Baskaran and Paras Chopra (Lossfunk). The code was written with extensive help from an AI assistant (Claude, Anthropic).
