#!/usr/bin/env bash
# Re-runs the archive searches that produced data/ (needs internet; the DECam query takes several hours).
# Works in ./work so the shipped data/ is not overwritten. Stop any step with Ctrl+C; reruns resume where possible.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work && cp network/*.py lo4/orbit.py work/ && cd work
python s00_make_ephemeris.py          # LO4 every 6 h, 2012-09 to 2026-06 (geocentric, JPL solution 1)
python s00_nights.py                  # twilight nights when LO4 was observable from CTIO and Palomar
python lo4_precovery_search.py --decam            # NOIRLab archive, one query per night  -> decam_candidates.csv
python lo4_precovery_search.py --ztf              # IRSA MOST                              -> ztf_most_results.csv
python lo4_precovery_search.py --ztf-cutouts      # rank ZTF frames, fetch cutouts          -> ztf_cutouts/
python decam_cutouts.py decam_candidates.csv      # download DECam exposures, cut around LO4 -> decam_cutouts/
echo "Compare work/*.csv with ../data/. To analyse fresh downloads, copy work/decam_cutouts and work/ztf_cutouts into ../data/ and run ../run_offline.sh"
