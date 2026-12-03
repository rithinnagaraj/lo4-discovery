# 2026 LO4: an independent confirmation of its Venus co-orbital state, a 2015 detection, and dated predictions

**Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra.** Analysis carried out with an AI research agent (Claude, Anthropic) doing most of the computation.

2026 LO4 is an asteroid about half a kilometre across whose whole orbit lies inside Earth's (an Atira) and which currently shares Venus's orbit (a Venus co-orbital). It was discovered with DECam on 7 June 2026 by Sheppard and colleagues.

> **Update, 3 December 2026.** We published our analysis on [27 November 2026](https://github.com/Lossfunk/lo4-discovery/commit/352f64e7c00f2f17e16df9d40bf6fa8df3324795) and marked it provisional, because we didn't know whether LO4's co-orbital state had already been reported. On 30 November the discovery team posted [a preprint](https://arxiv.org/abs/2612.00135) reporting the same result (Sheppard et al., arXiv:2612.00135). When we contacted them, they told us the paper had been accepted by The Astrophysical Journal after months in review, and that they had recognised LO4 as a Venus co-orbital within days of discovering it in June. We therefore count our finding as confirmed but not novel. Separately, the 2015 and 2022 precoveries were first reported on the Minor Planet Mailing List by Hirosh and Gioele on 28 November.

**Who did what.** Sheppard and colleagues discovered LO4 with DECam on 7 June 2026, recognised its co-orbital state within days, and describe it in their accepted paper (Sheppard et al., *Discovery of an Atira Class Venus Co-orbital Asteroid: 2026 LO4*, arXiv:2612.00135). Our analysis reached the same result independently from public data. Where the two overlap they agree: the current horseshoe–quasi-satellite state began a few thousand years ago and lasts about 17–18 thousand more.

## What this repository adds

1. **An independent detection of the 2015 precovery.** Our image search found LO4 in an archival DECam frame from 3 September 2015 (NOIRLab archive): a faint trailed source 0.37″ from the line where the orbit says it must be, with the predicted trail and nothing that bright in deep Legacy Survey images. **Others reported this precovery first:** on 28 November 2026, Hirosh posted it to the Minor Planet Mailing List with four more frames from 2015 May 18, and Gioele measured those and three 2022 frames (8 positions; fit rms 0.08″ with the 30 MPC observations): https://groups.io/g/mpml/topic/2026_lo4_candidate_2015/122484050. The credit for the precovery is theirs. We found their thread only after our own detection, and our position agrees with Gioele's to 0.02″. Our search missed the May 2015 frames and wrongly reported LO4 off the detectors in the 2022 frames; both are documented.
2. **Dated predictions** (registered 2 December 2026): where LO4 will be during its recovery window (morning twilight, December 2026 to mid-April 2027), and a test of the 2015 detection that the mailing-list measurements have since settled.
3. **A claim-by-claim audit.** A map of every claim in our report, the results and assumptions it rests on, and which of those are still open. It includes the places where our first draft overreached.
4. **Smaller findings.** Two of them:
   - The 2015 brightness and our empty ZTF stacks both suggest LO4 is 0.2–0.4 mag fainter than H = 19.0.
   - A chaos indicator (MEGNO) shows LO4 is regular over the current episode, while five Earth-approaching Venus co-orbitals we tested are chaotic.

## Contents

| Path | What it is |
|---|---|
| `docs/executive_summary_LO4_2026-12-02.pdf` | The full analysis. Page 1 compares it with Sheppard et al. |
| `docs/lo4_2015_precovery_candidate.pdf` | Three-page note on our independent detection of the 2015 precovery: the exposure, the measurement, the tests, and how it compares with the mailing-list measurements |
| `docs/lo4_precovery_and_predictions.png` (`.pdf`) | One-page summary of the 2015 detection, the predictions and next steps |
| `docs/lo4_claim_graph.html` | Interactive map of claims and what they rest on (open in a browser) |
| `predictions/` | Recovery ephemeris every 5 days (Dec 2026 – May 2027), the 2028 window, and the pre-registered predictions with failure conditions |
| `coorb/` | Dynamics code and summary outputs from our 27 Nov 2026 release: co-orbital screen, state classification, clone integrations, MEGNO, ±1 Myr runs (see below) |
| `lo4_reproduce/` | Code and data that reproduce the precovery search, the image tests, the predictions and the figures |
| `docs/build_summary/` | Rebuilds the summary PDF and the 2015 note |
| `PROVENANCE.md` | Timeline, with the GitHub record of our 27 Nov 2026 public release (it shows our work was independent, not that it came first) |

## Reproduce

```bash
cd lo4_reproduce
pip install -r requirements.txt
bash run_offline.sh          # about 30 seconds; compares against expected_logs/
```

`lo4_reproduce/README.md` lists what each step should print. `run_archive_search.sh` re-runs the archive queries (needs internet; several hours). The dynamics code is in `coorb/` (next section).

## Dynamics code (`coorb/`)

Released with our first analysis on 27 November 2026 (commit `352f64e`). It produced the co-orbital claims and figures 1–3 and 7–9 of the executive summary.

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

Requirements: Python 3 with `rebound` 4.4.10, `reboundx` 4.4.1, `numpy` and `matplotlib` (plus `reportlab` and `pypdf` for the PDF). Orbits and planetary states are downloaded from the JPL SBDB and Horizons APIs at run time.

Several scripts still contain absolute paths from the machine they were run on (`/home/.../coorb`). Change these to your local path before running them.

## Status

The co-orbital state is confirmed by the discovery team's accepted paper. JPL's orbit rests on a 4-month arc (June–September 2026); the archival positions measured on the Minor Planet Mailing List extend it to 11.4 years once they are reported. Recovery between December 2026 and mid-April 2027 is the next test.

## Credits

Discovery of 2026 LO4: Sheppard et al. (2026). Precovery of 2026 LO4 in 2015 and 2022 DECam images: first reported by Hirosh and Gioele on the Minor Planet Mailing List (28 Nov 2026). Data: NSF NOIRLab Astro Data Archive (DECam), the Zwicky Transient Facility via NASA/IPAC IRSA, Legacy Surveys DR10, JPL Small-Body Database and Horizons, and IMCCE SkyBoT. Software: REBOUND, astropy, photutils, jplephem/DE421. If you reuse the data, please follow each archive's acknowledgement policy. To cite this repository, see `CITATION.cff`.

Licence: not yet chosen.
