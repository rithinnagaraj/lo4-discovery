# 2026 LO4: precovery search and pre-registered predictions (reproduction kit)

This kit reproduces the archival-image search for the asteroid 2026 LO4 (an Atira co-orbital of Venus), our independent detection of 2026 LO4 in a DECam frame of 3 September 2015, and the dated predictions in the executive summary of 2 December 2026. It contains all code and the data it needs. The dynamical analysis (co-orbital state, Myr integrations) is in `../coorb/`, released on 27 November 2026.

Status of the result: the 3 September 2015 detection is LO4. It was first reported on the Minor Planet Mailing List on 28 November 2026 by Hirosh, with frames from 2015 May 18, and measured with 2022 frames by Gioele (8 positions, fit rms 0.08″): https://groups.io/g/mpml/topic/2026_lo4_candidate_2015/122484050. Our search found it independently; our position (tied to Legacy Survey DR10) agrees with Gioele's to 0.02″. Our search missed the 2015 May 18 frames and wrongly reported LO4 off the detectors in the 2022 frames (step `network/decam_cutouts.py`; bug not yet traced).

## Quick start (offline, about 1–2 minutes)

```bash
python -m venv .venv && source .venv/bin/activate        # optional
pip install -r requirements.txt
bash run_offline.sh
```

Everything is written to `outputs/`; console logs go to `outputs/logs/`. Compare them with `expected_logs/` (identical apart from rounding in the last digit).

## What each step does and what it should show

| Step | Script | Result to expect |
|---|---|---|
| 10 | `lo4/s10_clones_2015.py` | 400 orbits from JPL's covariance, propagated to the three 2015 exposures from Cerro Tololo. On 2015-09-03 23:48:12 UTC the possible positions form a line: 1σ along it 48.6″, across 0.22″, max width 0.67″ |
| 11 | `lo4/s11_line_search.py` | Two sources within 3″ of that line: a round i = 19.51 star at +16.4″, and the candidate at −54.4″ (−1.12σ), 0.37″ off the line, RA 205.274019 Dec −9.692412. Expected unrelated sources within ±0.4″ of the line: 0.19 |
| 12 | `lo4/s12_injection.py` | Fake trailed LO4s planted along the line on 3 Sep: 85–92% recovered at i = 20.0–21.0, 11% at 21.5 |
| 13 | `lo4/s13_trail_test.py` | Fit with the frame's own star shape: the candidate prefers a trail along LO4's predicted motion over a point source by Δχ² = 18.9, and over the perpendicular trail by 40.2. Free fit: 2.47″ at the predicted angle (prediction 2.46″). Trailed-model magnitude i = 20.65. 49% of fakes and 1/62 field sources pass the 15/30 thresholds |
| 14 | `lo4/s14_crosschecks.py` | Deep counterpart: only a galaxy of i = 23.67 at 0.93″ (Legacy Survey DR10); control star matches at 0.17″, i = 19.60. If it is LO4, it fell 7″ off the detector on 2 Sep and 210″ off the camera on 4 Sep. Writes a **draft** ADES record |
| 15 | `lo4/s15_condition_power.py` | If confirmed: future 3σ errors shrink ~3× (3.4″ to 0.9″ on 2026-12-15). Recovery should shrink the 2015 along-track 1σ from 48.6″ to 7–13″; an unrelated object would pass the ±20″ test 18% of the time |
| 16 | `lo4/s16_ztf_stack.py` | ZTF stacks for 12 nights and `ztf_stacks.png`. The best stacks reach r ≈ 20.35 (5σ) against a predicted r ≈ 20.2. The "best S/N in region" column searches a circle; its high values are field stars inside the circle but outside the narrow (≈0.5″ wide) 3σ ellipse drawn in the figure, which is empty |
| 20 | `lo4/s20_predictions.py` | `lo4_recovery_ephemeris_2026-12_2027-05.csv` (every 5 days), `lo4_next_window_ephemeris_2028.csv`, `lo4_preregistered_predictions.csv` |
| 21 | `lo4/s21_figures.py` | `fig_2015_search_line.png`, `fig_precovery_candidate.png`, `fig_observability.png` |
| 22 | `lo4/s22_graphic.py` | `lo4_precovery_and_predictions.html` (+ `.png`, `.pdf` if Playwright and Chrome/Chromium are installed) |

Checks against JPL Horizons are in `data/horizons_check_2026-12-02.txt`: the 2026–27 predictions agree to about 0.1″ and the 3σ ellipses to 0.05″. In 2015 the kit's nominal position sits 1.7″ from Horizons along the uncertainty line (0.04σ; the kit's propagation has no relativity term) and 0.1″ across it.

## Data (in `data/`)

| File | What it is | Source |
|---|---|---|
| `sbdb_2026LO4_soln1.json` | Orbit solution JPL 1 (2026-10-21): elements and the 6×6 covariance | JPL Small-Body Database API |
| `decam_cutouts/*.fits.fz` | Cutouts of the three 2015 DECam exposures (instcal, i band; CCDs N8, N20, N24) | NSF NOIRLab Astro Data Archive, proposal 2015B-0314 |
| `decam_candidates.csv`, `decam_failed_nights.txt` | Output of the DECam archive search (9 exposures; 13 nights whose queries failed) | `network/lo4_precovery_search.py` |
| `ztf_most_results.csv`, `ztf_ranked.csv`, `ztf_cutouts/` | ZTF frames that covered LO4's predicted path, and 120″ cutouts | IRSA (MOST, IBE) |
| `legacy_dr10_field.csv` | 35 Legacy Survey DR10 catalogue sources around the candidate | Legacy Surveys viewer API (`ls-dr10/cat.json`, box RA 205.2665–205.2750, Dec −9.6935 to −9.6725) |
| `lo4_ephemeris_2012-2026_6h.csv`, `nights_ctio.csv`, `nights_palomar.csv` | Ephemeris and observable nights used to plan the searches | `network/s00_*.py` |
| `horizons_check_2026-12-02.txt` | JPL Horizons rows used to check the ephemeris | JPL Horizons API |

The SkyBoT check (no known asteroid near the candidate; nearest known object 67.7″ away) was a single web query: `https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2457269.49181&-ra=205.2740&-dec=-9.6924&-rd=0.05&-mime=text&-output=all&-observer=807&-loc=807`.

## Re-running the archive searches (needs internet)

```bash
bash run_archive_search.sh
```

This regenerates the ephemeris and night lists, queries the NOIRLab archive night by night (1,898 nights; several hours), queries IRSA for ZTF, and downloads the DECam exposures to cut around LO4. It works in `work/` and leaves `data/` untouched.

## Before contacting the Minor Planet Center

`outputs/lo4_2015-09-03_DRAFT_ades.psv` is a **draft**. The MPC normally rejects single positions, and archival data go through its Singletons and Archival Observations Committee (SARC). Re-reduce the astrometry against Gaia DR3 and set `astCat` before any submission, and contact SARC first (see the MPC documentation page for SARC).

## Method notes and caveats

- Clones are drawn from the JPL covariance (seed 42) and integrated with REBOUND IAS15 against DE421 (Sun, 8 planets, Moon), with light-time and the observer's position on Earth.
- Several image tests (trail thresholds, the 15/30 cut) were chosen after the candidate was seen. The calibration against field sources and planted fakes is meant to limit, not remove, that bias.
- The ZTF "inconclusive" verdict and the 2015 candidate both point to LO4 being 0.2–0.4 mag fainter than JPL's H = 18.98.
- Pre-registered predictions (2 Dec 2026) and their failure conditions are in `outputs/lo4_preregistered_predictions.csv`.

## Acknowledgements for reuse

If you use these data, follow the acknowledgement policies of the NSF NOIRLab Astro Data Archive (DECam data), the Zwicky Transient Facility and NASA/IPAC IRSA, the Legacy Surveys, JPL Solar System Dynamics (SBDB, Horizons) and IMCCE (SkyBoT). Software: REBOUND (Rein & Liu 2012), astropy, photutils, jplephem/DE421.

Licence: add one before publishing the code (MIT is a common choice).
